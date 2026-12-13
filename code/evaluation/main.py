"""Full evaluator runner -> generates evaluation/evaluation.md and evaluation/usage_report.md."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

EVAL_DIR = Path(__file__).resolve().parent
CODE_DIR = EVAL_DIR.parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from config import Config, load_config  # noqa: E402
from data import open_store  # noqa: E402
from evaluation.checks import evaluate_case_deterministic  # noqa: E402
from evaluation.judge import build_judge_item, run_batched_judge  # noqa: E402

# Reference published USD pricing per 1M tokens (used solely for reference estimate;
# free-tier actual spend is $0.00).
_REF_PRICES_PER_1M: dict[str, tuple[float, float]] = {
    "gemini-3.5-flash-lite": (0.10, 0.40),
    "gemini-2.5-flash-lite": (0.10, 0.40),
    "gemini-3.5-flash": (0.30, 2.50),
    "gemini-2.5-flash": (0.30, 2.50),
    "gemini-2.5-pro": (1.25, 10.00),
}


def _combine_grade(det: str, judge: str | None) -> str:
    if not judge or judge not in {"PASS", "WARN", "FAIL"}:
        return det
    rank = {"PASS": 0, "WARN": 1, "FAIL": 2}
    return det if rank[det] >= rank[judge] else judge


def _write_evaluation_md(
    out_path: Path,
    results: list[dict[str, Any]],
    judge_verdicts: dict[str, dict[str, Any]],
    predictions_path: Path,
) -> None:
    overall_counts = Counter()
    trace_counts = Counter()
    rows: list[str] = []

    for r in results:
        cid = r["case_id"]
        j = judge_verdicts.get(cid, {})
        ev = _combine_grade(r["evidence"], j.get("evidence"))
        re_ = _combine_grade(r["reasoning"], j.get("reasoning"))
        de = _combine_grade(r["decision"], j.get("decision"))
        ov = "FAIL" if "FAIL" in (ev, re_, de) else ("WARN" if "WARN" in (ev, re_, de) else "PASS")
        overall_counts[ov] += 1
        trace_counts[r["trace_status"]] += 1

        note = r["note"]
        if j.get("note"):
            note = f"{note} | Judge: {j['note']}" if note != "All deterministic checks passed." else f"Judge: {j['note']}"
        note_clean = note.replace("|", "/").replace("\n", " ")
        rows.append(
            f"| {cid} | {ov} | {ev} | {re_} | {de} | {r['trace_status']} | {note_clean} |"
        )

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Evaluation Report — HackerRank Orchestrate (December 2026)",
        "",
        f"- **Generated:** {ts}",
        f"- **Predictions file:** `{predictions_path.name}`",
        f"- **Total evaluated cases:** {len(results)}",
        f"- **LLM-as-a-judge coverage:** {len(judge_verdicts)}/{len(results)} cases",
        "",
        "## Summary Verdicts",
        "",
        "| Overall | Count | Share |",
        "| --- | --- | --- |",
    ]
    for g in ("PASS", "WARN", "FAIL"):
        c = overall_counts.get(g, 0)
        pct = (c / len(results) * 100.0) if results else 0.0
        lines.append(f"| {g} | {c} | {pct:.1f}% |")

    lines.extend([
        "",
        "## Agent Run Execution Statuses (from `code/traces/`)",
        "",
        "| Status | Count |",
        "| --- | --- |",
    ])
    for st, cnt in sorted(trace_counts.items()):
        lines.append(f"| `{st}` | {cnt} |")

    fallbacks = [r["case_id"] for r in results if r["trace_status"] == "fallback_draft"]
    if fallbacks:
        lines.extend([
            "",
            f"> **Fallback Drafts Flagged ({len(fallbacks)}):** {', '.join(fallbacks)}",
        ])

    lines.extend([
        "",
        "## Per-Case Verdicts",
        "",
        "| case_id | Overall | Evidence | Reasoning | Decision | Trace | Note |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ])
    lines.extend(rows)
    lines.append("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def _write_usage_report_md(
    out_path: Path,
    ledger_path: Path,
    num_requests: int,
) -> None:
    records: list[dict[str, Any]] = []
    if ledger_path.exists():
        for line in ledger_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    by_model: dict[str, dict[str, int]] = defaultdict(lambda: {"calls": 0, "in_tok": 0, "out_tok": 0})
    by_stage: dict[str, dict[str, int]] = defaultdict(lambda: {"calls": 0, "in_tok": 0, "out_tok": 0})
    for r in records:
        m = r.get("model", "unknown")
        st = r.get("stage", "unknown")
        in_t = int(r.get("input_tokens", 0) or 0)
        out_t = int(r.get("output_tokens", 0) or 0)
        by_model[m]["calls"] += 1
        by_model[m]["in_tok"] += in_t
        by_model[m]["out_tok"] += out_t
        by_stage[st]["calls"] += 1
        by_stage[st]["in_tok"] += in_t
        by_stage[st]["out_tok"] += out_t

    total_calls = sum(v["calls"] for v in by_model.values())
    total_in = sum(v["in_tok"] for v in by_model.values())
    total_out = sum(v["out_tok"] for v in by_model.values())
    total_tok = total_in + total_out
    denom = max(1, num_requests)

    total_ref_cost = 0.0
    model_rows = []
    for m, v in sorted(by_model.items()):
        p_in, p_out = _REF_PRICES_PER_1M.get(m, (0.10, 0.40))
        ref_cost = (v["in_tok"] * p_in + v["out_tok"] * p_out) / 1_000_000.0
        total_ref_cost += ref_cost
        model_rows.append(
            f"| Google | `{m}` | {v['calls']} | {v['in_tok']:,} | {v['out_tok']:,} | "
            f"{v['in_tok'] + v['out_tok']:,} | ${ref_cost:.4f} |"
        )

    stage_rows = [
        f"| `{st}` | {v['calls']} | {v['in_tok']:,} | {v['out_tok']:,} | {v['in_tok'] + v['out_tok']:,} |"
        for st, v in sorted(by_stage.items())
    ]

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Token Usage and Cost Report",
        "",
        f"- **Generated:** {ts}",
        f"- **Scored requests in run:** {num_requests}",
        f"- **Billing tier used:** Google Gemini API Free Tier (**actual spend: $0.00**)",
        f"- **Reference API-equivalent total cost:** ${total_ref_cost:.4f} (${total_ref_cost / denom:.6f} / request)",
        "",
        "## Overall Totals",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Total model calls | {total_calls:,} |",
        f"| Total input tokens | {total_in:,} |",
        f"| Total output tokens | {total_out:,} |",
        f"| Total tokens | {total_tok:,} |",
        f"| Average tokens / request | {total_tok / denom:,.1f} |",
        f"| Actual cost (free tier) | $0.00 ($0.00 / request) |",
        f"| Reference estimated total cost | ${total_ref_cost:.4f} |",
        f"| Reference estimated cost / request | ${total_ref_cost / denom:.6f} |",
        "",
        "## Breakdown by Model",
        "",
        "| Provider | Model | Calls | Input Tokens | Output Tokens | Total Tokens | Ref. Est. Cost (USD) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
        *(model_rows if model_rows else ["| Google | none | 0 | 0 | 0 | 0 | $0.0000 |"]),
        "",
        "## Breakdown by Stage",
        "",
        "| Stage | Calls | Input Tokens | Output Tokens | Total Tokens |",
        "| --- | --- | --- | --- | --- |",
        *(stage_rows if stage_rows else ["| none | 0 | 0 | 0 | 0 |"]),
        "",
        "> Reference prices per 1M tokens are approximate published USD list rates used only for transparent comparison; actual execution used the free tier ($0.00).",
        "",
    ]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def run_evaluation(
    cfg: Config,
    input_path: Path,
    predictions_path: Path,
    with_judge: bool = True,
    batch_size: int = 10,
    judge_limit: int | None = None,
) -> int:
    store = open_store(cfg)
    try:
        requests = store.load_requests(input_path)
        with predictions_path.open("r", encoding="utf-8", newline="") as fh:
            preds_by_id = {r["case_id"]: r for r in csv.DictReader(fh)}

        results: list[dict[str, Any]] = []
        judge_items: list[dict[str, Any]] = []

        for req in requests:
            cid = req["case_id"]
            plan = preds_by_id.get(cid, {"case_id": cid})
            bundle, _ = store.get_case_evidence(req)
            det = evaluate_case_deterministic(plan, bundle, cfg.traces_dir / f"{cid}.jsonl")
            results.append(det)
            if with_judge:
                judge_items.append(build_judge_item(req, plan, det))

        judge_verdicts: dict[str, dict[str, Any]] = {}
        if with_judge and judge_items:
            if judge_limit is not None:
                judge_items = judge_items[:judge_limit]
            print(f"Running batched LLM judge on {len(judge_items)} cases (batch_size={batch_size})...")
            judge_verdicts = run_batched_judge(cfg, judge_items, batch_size=batch_size)

        eval_md = cfg.evaluation_dir / "evaluation.md"
        usage_md = cfg.evaluation_dir / "usage_report.md"
        _write_evaluation_md(eval_md, results, judge_verdicts, predictions_path)
        _write_usage_report_md(usage_md, cfg.usage_ledger_path, num_requests=len(requests))

        counts = Counter(r["overall"] for r in results)
        print(f"Wrote {eval_md} ({len(results)} verdicts; deterministic={dict(counts)})")
        print(f"Wrote {usage_md}")
        return 0
    finally:
        store.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate agent output CSV and generate reports")
    parser.add_argument("--input", default="", help="Requests CSV (default: dataset/marketing_requests.csv)")
    parser.add_argument("--predictions", default="", help="Predictions CSV (default: output.csv)")
    parser.add_argument("--no-judge", action="store_true", help="Skip batched LLM-as-a-judge")
    parser.add_argument("--batch-size", type=int, default=10, help="Cases per judge call")
    parser.add_argument("--judge-limit", type=int, default=None, help="Optional max cases sent to LLM judge")
    args = parser.parse_args(argv)

    cfg = load_config()
    inp = Path(args.input) if args.input else cfg.dataset_dir / "marketing_requests.csv"
    if not inp.is_absolute():
        inp = cfg.repo_root / inp
    pred = Path(args.predictions) if args.predictions else cfg.output_csv
    if not pred.is_absolute():
        pred = cfg.repo_root / pred

    return run_evaluation(
        cfg=cfg,
        input_path=inp,
        predictions_path=pred,
        with_judge=not args.no_judge,
        batch_size=args.batch_size,
        judge_limit=args.judge_limit,
    )


if __name__ == "__main__":
    raise SystemExit(main())
