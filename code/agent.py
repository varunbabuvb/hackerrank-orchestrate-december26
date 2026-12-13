"""Hybrid single-call Gemini decision agent with response cache, rate limiting, repair, and tracing."""

from __future__ import annotations

import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import OUTPUT_COLUMNS, Config
from media import append_usage_record, lookup_media_for_ads
from metrics import aggregate_ab_tests, build_baseline_row, compute_ad_scope_metrics, propose_draft_allocation
from verifier import verify_plan

_JSON_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _strip_json_fences(text: str) -> str:
    return _JSON_FENCE_RE.sub("", text.strip()).strip()


def _cache_key(model: str, system_prompt: str, user_prompt: str) -> str:
    h = hashlib.sha256()
    h.update(model.encode("utf-8"))
    h.update(b"\x00")
    h.update(system_prompt.encode("utf-8"))
    h.update(b"\x00")
    h.update(user_prompt.encode("utf-8"))
    return h.hexdigest()


class DailyQuotaExhaustedError(RuntimeError):
    """Raised when the Gemini API reports a daily (per-day) quota limit."""


def _is_daily_quota_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "perday" in msg or "per day" in msg or "requests per day" in msg


def _is_retryable_error(exc: Exception) -> bool:
    if _is_daily_quota_error(exc):
        return False
    msg = str(exc).lower()
    return any(tok in msg for tok in ("429", "resource_exhausted", "quota", "503", "unavailable", "timeout", "deadline"))


def _extract_tokens(response: Any) -> tuple[int, int]:
    usage = getattr(response, "usage_metadata", None)
    if usage is None:
        return 0, 0
    return (
        int(getattr(usage, "prompt_token_count", 0) or 0),
        int(getattr(usage, "candidates_token_count", 0) or 0),
    )


def _compact_brief(brief_text: str, max_chars: int = 1200) -> str:
    text = " ".join(line.strip() for line in brief_text.splitlines() if line.strip())
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "..."


def _compact_video_segments(segments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for s in segments[:20]:
        start_s = round(int(s["segment_start_ms"]) / 1000.0, 2)
        end_s = round(int(s["segment_end_ms"]) / 1000.0, 2)
        out.append({
            "segment_report_id": s["segment_report_id"],
            "delivery_id": s["delivery_id"],
            "window_sec": f"{start_s}–{end_s}s",
            "playbacks_start": s["playbacks_at_start"],
            "playbacks_end": s["playbacks_at_end"],
            "cta_clicks": s["cta_clicks"],
            "reported_on": s["reported_on"],
        })
    return out


def build_dossier(
    bundle: dict[str, Any],
    media_index: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Assemble compact as_of-filtered evidence dossier + precomputed solver draft."""
    metrics_entries = compute_ad_scope_metrics(bundle)
    ab_summary = aggregate_ab_tests(bundle, metrics_entries)
    draft_alloc, draft_unalloc = propose_draft_allocation(bundle, metrics_entries)

    relevant_ad_ids = {e["ad_variant_id"] for e in metrics_entries}
    relevant_ads = [a for a in bundle["ads"] if a["ad_id"] in relevant_ad_ids or a["ad_source"] == "peer"]
    media_lookup = lookup_media_for_ads(relevant_ads, media_index)

    compact_ads = []
    for a in relevant_ads:
        item: dict[str, Any] = {
            "ad_id": a["ad_id"],
            "source": a["ad_source"],
            "brand": a["brand"],
            "cta": a.get("cta"),
            "ad_copy": (a.get("ad_copy") or "")[:360],
            "media_path": a.get("media_path") or "",
        }
        if a["ad_id"] in media_lookup:
            m = media_lookup[a["ad_id"]]
            item["media_summary"] = {
                k: m.get(k)
                for k in (
                    "media_type",
                    "summary",
                    "opening_hook",
                    "product_demo_timestamp",
                    "segments",
                    "on_screen_text",
                    "cta_visible",
                    "offer_or_hook",
                    "language",
                    "notable_details",
                )
                if m.get(k) is not None
            }
        compact_ads.append(item)

    compact_scopes = [
        {
            "scope_id": s["scope_id"],
            "country": s["country"],
            "region": s["region"],
            "audience": s["audience"],
            "platform": s["platform"],
            "channel": s["channel"],
            "device": s["device"],
            "os": s["os"],
            "language": s["language"],
            "age_band": s["age_band"],
            "eligible": s["eligible"] == 1,
            "max_spend_usd": s["max_spend_usd"],
        }
        for s in bundle["scopes"]
    ]

    dossier = {
        "request": bundle["request"],
        "campaign_brief_excerpt": _compact_brief(bundle["brief"]["text"]),
        "scopes": compact_scopes,
        "metrics_by_ad_scope": metrics_entries,
        "completed_ab_tests": ab_summary,
        "video_segment_metrics": _compact_video_segments(bundle["video_segments"]),
        "ads_and_media": compact_ads,
        "solver_draft": {
            "allocations_json": draft_alloc,
            "unallocated_budget_usd": draft_unalloc,
        },
        "valid_source_ids": bundle["valid_source_ids"],
    }
    return dossier, metrics_entries, ab_summary, draft_alloc


class GeminiLLMRunner:
    """Rate-limited, disk-cached Gemini JSON client with usage & trace logging."""

    def __init__(self, cfg: Config) -> None:
        self.cfg = cfg
        self.cfg.llm_cache_dir.mkdir(parents=True, exist_ok=True)
        self.cfg.traces_dir.mkdir(parents=True, exist_ok=True)
        self._last_ts = 0.0
        self._client: Any = None
        self.cache_hits = 0
        self.api_calls = 0

    def _get_client(self) -> Any:
        if self._client is None:
            from google import genai  # type: ignore

            self._client = genai.Client(api_key=self.cfg.gemini_api_key_llm)
        return self._client

    def _wait_rate_limit(self) -> None:
        min_gap = 60.0 / max(1, self.cfg.llm_rpm_limit)
        elapsed = time.monotonic() - self._last_ts
        if self._last_ts > 0 and elapsed < min_gap:
            time.sleep(min_gap - elapsed)
        self._last_ts = time.monotonic()

    def generate_json(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        stage: str,
        ref: str,
        use_cache: bool = True,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        """Return (parsed_json_obj, call_meta)."""
        key = _cache_key(model, system_prompt, user_prompt)
        cache_file = self.cfg.llm_cache_dir / f"{key}.json"
        if use_cache and cache_file.exists():
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            self.cache_hits += 1
            return cached, {"model": model, "cached": True, "stage": stage, "input_tokens": 0, "output_tokens": 0, "latency_s": 0.0}

        from google.genai import types  # type: ignore

        client = self._get_client()
        gen_cfg = types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.1,
            response_mime_type="application/json",
        )

        last_exc: Exception | None = None
        for attempt in range(1, self.cfg.max_retries + 1):
            self._wait_rate_limit()
            t0 = time.monotonic()
            try:
                resp = client.models.generate_content(
                    model=model,
                    contents=user_prompt,
                    config=gen_cfg,
                )
                elapsed = round(time.monotonic() - t0, 2)
                in_tok, out_tok = _extract_tokens(resp)
                raw = getattr(resp, "text", "") or ""
                parsed = json.loads(_strip_json_fences(raw))
                if not isinstance(parsed, dict):
                    raise ValueError("Model returned JSON that is not an object")

                cache_file.write_text(json.dumps(parsed, ensure_ascii=False), encoding="utf-8")
                self.api_calls += 1
                append_usage_record(self.cfg.usage_ledger_path, {
                    "ts": _utc_now(),
                    "stage": stage,
                    "key_role": "llm",
                    "model": model,
                    "ref": ref,
                    "input_tokens": in_tok,
                    "output_tokens": out_tok,
                    "latency_s": elapsed,
                })
                return parsed, {
                    "model": model,
                    "cached": False,
                    "stage": stage,
                    "input_tokens": in_tok,
                    "output_tokens": out_tok,
                    "latency_s": elapsed,
                }
            except Exception as exc:
                last_exc = exc
                if _is_daily_quota_error(exc):
                    raise DailyQuotaExhaustedError(str(exc)) from exc
                if attempt < self.cfg.max_retries and _is_retryable_error(exc):
                    wait_s = min(60.0, 2.0 ** attempt * 2.0)
                    time.sleep(wait_s)
                else:
                    raise
        assert last_exc is not None
        raise last_exc


def _normalize_plan(raw_obj: dict[str, Any], case_id: str) -> dict[str, Any]:
    plan: dict[str, Any] = {"case_id": case_id}
    for col in OUTPUT_COLUMNS:
        if col == "case_id":
            continue
        if col == "unallocated_budget_usd":
            plan[col] = raw_obj.get(col, 0)
        elif col == "rationale":
            plan[col] = raw_obj.get(col, "")
        else:
            plan[col] = raw_obj.get(col, [])
    return plan


def _write_trace(trace_path: Path, events: list[dict[str, Any]]) -> None:
    trace_path.parent.mkdir(parents=True, exist_ok=True)
    with trace_path.open("w", encoding="utf-8", newline="\n") as fh:
        for ev in events:
            fh.write(json.dumps(ev, separators=(",", ":"), ensure_ascii=False) + "\n")


def decide_case(
    cfg: Config,
    runner: GeminiLLMRunner,
    system_prompt: str,
    bundle: dict[str, Any],
    tool_log: list[dict[str, Any]],
    media_index: dict[str, Any],
    use_cache: bool = True,
) -> tuple[dict[str, Any], str]:
    """Run Decide -> Verify -> Repair (1) -> Hard escalation (1) -> Fallback for one case.

    Returns (final_plan, status_tag) where status_tag is one of:
    'pass', 'repaired', 'escalated', 'fallback_draft'.
    """
    case_id = bundle["request"]["case_id"]
    trace_events: list[dict[str, Any]] = [
        {"ts": _utc_now(), "event": "case_start", "case_id": case_id, "as_of": bundle["request"]["as_of"]},
    ]
    for t in tool_log:
        trace_events.append({"ts": _utc_now(), "event": "tool_call", **t})

    dossier, _, _, _ = build_dossier(bundle, media_index)
    trace_events.append({
        "ts": _utc_now(),
        "event": "tool_call",
        "tool": "propose_draft_allocation",
        "args": {"case_id": case_id},
        "result_summary": f"{len(dossier['solver_draft']['allocations_json'])} allocs, unalloc={dossier['solver_draft']['unallocated_budget_usd']}",
    })
    trace_events.append({
        "ts": _utc_now(),
        "event": "tool_call",
        "tool": "lookup_media_index",
        "args": {"ads_in_dossier": len(dossier["ads_and_media"])},
        "result_summary": f"{sum(1 for a in dossier['ads_and_media'] if 'media_summary' in a)} ads with cached VLM metadata",
    })

    user_prompt = (
        "Analyze the dossier below and return ONLY the JSON plan matching the required schema.\n\n"
        + json.dumps(dossier, ensure_ascii=False, separators=(",", ":"))
    )

    status_tag = "fallback_draft"
    final_plan: dict[str, Any] | None = None
    last_errors: list[str] = []

    try:
        # Step 1: Primary LLM call
        raw_obj, meta = runner.generate_json(
            model=cfg.gemini_model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            stage="agent_decide",
            ref=case_id,
            use_cache=use_cache,
        )
        plan = _normalize_plan(raw_obj, case_id)
        errors = verify_plan(plan, bundle)
        trace_events.append({"ts": _utc_now(), "event": "llm_call", **meta, "verifier_errors": errors})

        if not errors:
            final_plan = plan
            status_tag = "pass"
        else:
            last_errors = errors
            # Step 2: Max 1 repair call on primary model
            repair_prompt = (
                user_prompt
                + "\n\nPREVIOUS_ATTEMPT_ERRORS:\n- "
                + "\n- ".join(errors)
                + "\n\nFix ALL listed errors while keeping valid IDs, exact metrics, and all hard limits."
            )
            raw_obj2, meta2 = runner.generate_json(
                model=cfg.gemini_model,
                system_prompt=system_prompt,
                user_prompt=repair_prompt,
                stage="agent_repair",
                ref=case_id,
                use_cache=use_cache,
            )
            plan2 = _normalize_plan(raw_obj2, case_id)
            errors2 = verify_plan(plan2, bundle)
            trace_events.append({"ts": _utc_now(), "event": "llm_call", **meta2, "verifier_errors": errors2})

            if not errors2:
                final_plan = plan2
                status_tag = "repaired"
            else:
                last_errors = errors2
                # Step 3: 1 escalation retry on GEMINI_MODEL_HARD if configured
                if cfg.gemini_model_hard and cfg.gemini_model_hard != cfg.gemini_model:
                    esc_prompt = (
                        user_prompt
                        + "\n\nPREVIOUS_ATTEMPT_ERRORS:\n- "
                        + "\n- ".join(errors2)
                        + "\n\nCarefully resolve EVERY listed error and obey the schema exactly."
                    )
                    raw_obj3, meta3 = runner.generate_json(
                        model=cfg.gemini_model_hard,
                        system_prompt=system_prompt,
                        user_prompt=esc_prompt,
                        stage="agent_escalate",
                        ref=case_id,
                        use_cache=use_cache,
                    )
                    plan3 = _normalize_plan(raw_obj3, case_id)
                    errors3 = verify_plan(plan3, bundle)
                    trace_events.append({"ts": _utc_now(), "event": "llm_call", **meta3, "verifier_errors": errors3})
                    if not errors3:
                        final_plan = plan3
                        status_tag = "escalated"
                    else:
                        last_errors = errors3
    except DailyQuotaExhaustedError:
        raise
    except Exception as exc:
        last_errors = [f"exception: {type(exc).__name__}: {exc}"]
        trace_events.append({"ts": _utc_now(), "event": "llm_error", "error": last_errors[0]})

    if final_plan is None:
        final_plan = build_baseline_row(bundle)
        status_tag = "fallback_draft"
        trace_events.append({
            "ts": _utc_now(),
            "event": "fallback_draft",
            "reason": "; ".join(last_errors[:5]),
        })

    trace_events.append({"ts": _utc_now(), "event": "case_end", "case_id": case_id, "status": status_tag})
    _write_trace(cfg.traces_dir / f"{case_id}.jsonl", trace_events)
    return final_plan, status_tag
