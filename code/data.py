"""Read-only SQLite + brief loader with strict as_of temporal isolation."""

from __future__ import annotations

import csv
import re
import sqlite3
from pathlib import Path
from typing import Any

from config import Config

_CAMPAIGN_ID_RE = re.compile(r"\*\*Campaign ID\*\*\s+`([^`]+)`")


def _connect_ro(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _rows(conn: sqlite3.Connection, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


class DatasetStore:
    """In-memory read-only access layer over all 8 SQLite DBs and 30 campaign briefs."""

    def __init__(self, dataset_dir: Path) -> None:
        self.dataset_dir = dataset_dir
        self._brief_paths: dict[str, Path] = {}
        self._brief_cache: dict[str, str] = {}
        self._index_briefs()

        self._ads_conn = _connect_ro(dataset_dir / "ads.sqlite")
        self._scopes_conn = _connect_ro(dataset_dir / "case_scopes.sqlite")
        self._delivery_conn = _connect_ro(dataset_dir / "delivery_report.sqlite")
        self._outcomes_conn = _connect_ro(dataset_dir / "outcome_reports.sqlite")
        self._secondary_conn = _connect_ro(dataset_dir / "secondary_reports.sqlite")
        self._limits_conn = _connect_ro(dataset_dir / "ad_limits.sqlite")
        self._ab_conn = _connect_ro(dataset_dir / "ab_tests.sqlite")
        self._video_conn = _connect_ro(dataset_dir / "video_segment_metrics.sqlite")

    def close(self) -> None:
        for attr in (
            "_ads_conn",
            "_scopes_conn",
            "_delivery_conn",
            "_outcomes_conn",
            "_secondary_conn",
            "_limits_conn",
            "_ab_conn",
            "_video_conn",
        ):
            conn = getattr(self, attr, None)
            if conn is not None:
                conn.close()

    def _index_briefs(self) -> None:
        briefs_dir = self.dataset_dir / "campaign_briefs"
        for md in sorted(briefs_dir.glob("*.md")):
            text = md.read_text(encoding="utf-8")
            m = _CAMPAIGN_ID_RE.search(text)
            if m:
                cid = m.group(1).strip()
                self._brief_paths[cid] = md
                self._brief_cache[cid] = text

    def load_requests(self, csv_path: Path) -> list[dict[str, str]]:
        with csv_path.open("r", encoding="utf-8", newline="") as fh:
            return list(csv.DictReader(fh))

    def get_brief(self, campaign_id: str) -> dict[str, Any]:
        text = self._brief_cache.get(campaign_id, "")
        path = self._brief_paths.get(campaign_id)
        return {
            "campaign_id": campaign_id,
            "path": str(path.relative_to(self.dataset_dir)) if path else None,
            "text": text,
        }

    def get_case_evidence(self, request: dict[str, str]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        """Retrieve all strictly as_of-filtered evidence for a single case_id.

        Returns (evidence_bundle, tool_call_log).
        """
        case_id = request["case_id"]
        campaign_id = request["campaign_id"]
        as_of = request["as_of"]
        tool_log: list[dict[str, Any]] = []

        # 1. Brief
        brief = self.get_brief(campaign_id)
        tool_log.append({
            "tool": "get_campaign_brief",
            "args": {"campaign_id": campaign_id},
            "result_summary": f"loaded {brief['path'] or 'missing'} ({len(brief['text'])} chars)",
        })

        # 2. Case scopes
        scopes = _rows(
            self._scopes_conn,
            "SELECT * FROM case_scopes WHERE case_id = ? ORDER BY scope_id",
            (case_id,),
        )
        scope_ids = [s["scope_id"] for s in scopes]
        tool_log.append({
            "tool": "query_case_scopes",
            "args": {"case_id": case_id},
            "result_summary": f"{len(scopes)} scopes ({sum(1 for s in scopes if s['eligible'] == 1)} eligible)",
        })

        # 3. Ads for this campaign (campaign + peer)
        campaign_ads = _rows(
            self._ads_conn,
            "SELECT * FROM ads WHERE campaign_id = ? ORDER BY ad_source, ad_id",
            (campaign_id,),
        )
        ads_by_id = {a["ad_id"]: a for a in campaign_ads}
        tool_log.append({
            "tool": "query_ads",
            "args": {"campaign_id": campaign_id},
            "result_summary": f"{len(campaign_ads)} ads ({sum(1 for a in campaign_ads if a['ad_source'] == 'peer')} peer)",
        })

        # 4. Deliveries in these scopes (strict delivery_date <= as_of)
        deliveries: list[dict[str, Any]] = []
        if scope_ids:
            ph = ",".join("?" for _ in scope_ids)
            deliveries = _rows(
                self._delivery_conn,
                f"SELECT * FROM delivery_report WHERE scope_id IN ({ph}) AND delivery_date <= ? ORDER BY delivery_id",
                tuple(scope_ids) + (as_of,),
            )
        delivery_ids = [d["delivery_id"] for d in deliveries]
        # Ensure we also include any ad metadata referenced by deliveries even if cross-campaign
        missing_ad_ids = sorted({d["ad_id"] for d in deliveries if d["ad_id"] not in ads_by_id})
        if missing_ad_ids:
            ph = ",".join("?" for _ in missing_ad_ids)
            for row in _rows(self._ads_conn, f"SELECT * FROM ads WHERE ad_id IN ({ph})", tuple(missing_ad_ids)):
                ads_by_id[row["ad_id"]] = row
        tool_log.append({
            "tool": "query_deliveries",
            "args": {"scope_ids": scope_ids, "as_of": as_of},
            "result_summary": f"{len(deliveries)} deliveries",
        })

        # 5. Outcome reports: latest snapshot per (delivery_id, event) with reported_on <= as_of
        outcomes_latest: list[dict[str, Any]] = []
        outcomes_all: list[dict[str, Any]] = []
        if delivery_ids:
            ph = ",".join("?" for _ in delivery_ids)
            outcomes_all = _rows(
                self._outcomes_conn,
                f"""
                SELECT * FROM outcome_reports
                WHERE delivery_id IN ({ph}) AND reported_on <= ?
                ORDER BY delivery_id, event, reported_on, report_id
                """,
                tuple(delivery_ids) + (as_of,),
            )
            latest_map: dict[tuple[str, str], dict[str, Any]] = {}
            for row in outcomes_all:
                latest_map[(row["delivery_id"], row["event"])] = row
            outcomes_latest = list(latest_map.values())
        tool_log.append({
            "tool": "query_outcome_reports",
            "args": {"delivery_count": len(delivery_ids), "as_of": as_of},
            "result_summary": f"{len(outcomes_latest)} latest snapshots ({len(outcomes_all)} visible rows)",
        })

        # 6. Secondary reports: latest snapshot per (delivery_id, metric) with reported_on <= as_of
        secondary_latest: list[dict[str, Any]] = []
        secondary_all: list[dict[str, Any]] = []
        if delivery_ids:
            ph = ",".join("?" for _ in delivery_ids)
            secondary_all = _rows(
                self._secondary_conn,
                f"""
                SELECT * FROM secondary_reports
                WHERE delivery_id IN ({ph}) AND reported_on <= ?
                ORDER BY delivery_id, metric, reported_on, report_id
                """,
                tuple(delivery_ids) + (as_of,),
            )
            latest_sec: dict[tuple[str, str], dict[str, Any]] = {}
            for row in secondary_all:
                latest_sec[(row["delivery_id"], row["metric"])] = row
            secondary_latest = list(latest_sec.values())
        tool_log.append({
            "tool": "query_secondary_reports",
            "args": {"delivery_count": len(delivery_ids), "as_of": as_of},
            "result_summary": f"{len(secondary_latest)} latest snapshots ({len(secondary_all)} visible rows)",
        })

        # 7. Ad limits: visible on or before as_of for these scopes
        ad_limits: list[dict[str, Any]] = []
        if scope_ids:
            ph = ",".join("?" for _ in scope_ids)
            all_limits = _rows(
                self._limits_conn,
                f"""
                SELECT * FROM ad_limits
                WHERE scope_id IN ({ph}) AND reported_on <= ? AND effective_on <= ?
                ORDER BY scope_id, ad_id, effective_on, reported_on, limit_id
                """,
                tuple(scope_ids) + (as_of, as_of),
            )
            ad_limits = all_limits
        tool_log.append({
            "tool": "query_ad_limits",
            "args": {"scope_ids": scope_ids, "as_of": as_of},
            "result_summary": f"{len(ad_limits)} active limits",
        })

        # 8. A/B tests involving these deliveries (reported_on <= as_of)
        ab_rows: list[dict[str, Any]] = []
        if delivery_ids:
            ph = ",".join("?" for _ in delivery_ids)
            comp_ids = [
                r["comparison_id"]
                for r in _rows(
                    self._ab_conn,
                    f"SELECT DISTINCT comparison_id FROM ab_tests WHERE delivery_id IN ({ph}) AND reported_on <= ?",
                    tuple(delivery_ids) + (as_of,),
                )
            ]
            if comp_ids:
                cph = ",".join("?" for _ in comp_ids)
                ab_rows = _rows(
                    self._ab_conn,
                    f"""
                    SELECT * FROM ab_tests
                    WHERE comparison_id IN ({cph}) AND reported_on <= ?
                    ORDER BY comparison_id, arm_id, delivery_id
                    """,
                    tuple(comp_ids) + (as_of,),
                )
        tool_log.append({
            "tool": "query_ab_tests",
            "args": {"delivery_count": len(delivery_ids), "as_of": as_of},
            "result_summary": f"{len({r['comparison_id'] for r in ab_rows})} comparisons ({len(ab_rows)} arm rows)",
        })

        # 9. Video segment metrics (reported_on <= as_of)
        video_segments: list[dict[str, Any]] = []
        if delivery_ids:
            ph = ",".join("?" for _ in delivery_ids)
            video_segments = _rows(
                self._video_conn,
                f"""
                SELECT * FROM video_segment_metrics
                WHERE delivery_id IN ({ph}) AND reported_on <= ?
                ORDER BY delivery_id, segment_start_ms, segment_report_id
                """,
                tuple(delivery_ids) + (as_of,),
            )
        tool_log.append({
            "tool": "query_video_segments",
            "args": {"delivery_count": len(delivery_ids), "as_of": as_of},
            "result_summary": f"{len(video_segments)} segment reports",
        })

        # Valid source_ids set for deterministic verification
        peer_ads = [a for a in ads_by_id.values() if a["ad_source"] == "peer"]
        valid_source_ids: set[str] = {case_id, campaign_id}
        valid_source_ids.update(scope_ids)
        valid_source_ids.update(ads_by_id.keys())
        valid_source_ids.update(delivery_ids)
        valid_source_ids.update(r["report_id"] for r in outcomes_all)
        valid_source_ids.update(r["report_id"] for r in secondary_all)
        valid_source_ids.update(r["limit_id"] for r in ad_limits)
        valid_source_ids.update(r["comparison_id"] for r in ab_rows)
        valid_source_ids.update(r["segment_report_id"] for r in video_segments)

        # Peer benchmark deliveries (case_id IS NULL scopes belonging to peer ads of same campaign)
        peer_ad_ids = [a["ad_id"] for a in peer_ads]
        peer_deliveries: list[dict[str, Any]] = []
        if peer_ad_ids:
            ph = ",".join("?" for _ in peer_ad_ids)
            peer_deliveries = _rows(
                self._delivery_conn,
                f"SELECT * FROM delivery_report WHERE ad_id IN ({ph}) AND delivery_date <= ? ORDER BY delivery_id",
                tuple(peer_ad_ids) + (as_of,),
            )
            valid_source_ids.update(d["delivery_id"] for d in peer_deliveries)
            valid_source_ids.update(d["scope_id"] for d in peer_deliveries)

        bundle: dict[str, Any] = {
            "request": request,
            "brief": brief,
            "scopes": scopes,
            "ads": list(ads_by_id.values()),
            "ads_by_id": ads_by_id,
            "peer_ads": peer_ads,
            "peer_deliveries": peer_deliveries,
            "deliveries": deliveries,
            "outcomes_latest": outcomes_latest,
            "outcomes_all": outcomes_all,
            "secondary_latest": secondary_latest,
            "secondary_all": secondary_all,
            "ad_limits": ad_limits,
            "ab_rows": ab_rows,
            "video_segments": video_segments,
            "valid_source_ids": sorted(valid_source_ids),
        }
        return bundle, tool_log


def open_store(cfg: Config) -> DatasetStore:
    return DatasetStore(cfg.dataset_dir)
