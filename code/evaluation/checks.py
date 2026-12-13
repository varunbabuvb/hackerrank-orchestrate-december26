"""Deterministic per-case evaluation checks covering Evidence, Reasoning, and Decision."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from metrics import aggregate_ab_tests, compute_ad_scope_metrics
from verifier import verify_plan


def _load_trace_summary(trace_path: Path) -> dict[str, Any]:
    if not trace_path.exists():
        return {"exists": False, "tools": 0, "llm_calls": 0, "status": "missing_trace"}
    tools = 0
    llm_calls = 0
    status = "unknown"
    for line in trace_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        etype = ev.get("event")
        if etype == "tool_call":
            tools += 1
        elif etype == "llm_call":
            llm_calls += 1
        elif etype == "case_end":
            status = ev.get("status", "unknown")
    return {"exists": True, "tools": tools, "llm_calls": llm_calls, "status": status}


def _parse_list(val: Any) -> list[dict[str, Any]]:
    if isinstance(val, list):
        return [x for x in val if isinstance(x, dict)]
    if isinstance(val, str):
        try:
            parsed = json.loads(val)
            return [x for x in parsed if isinstance(x, dict)] if isinstance(parsed, list) else []
        except json.JSONDecodeError:
            return []
    return []


def evaluate_case_deterministic(
    plan: dict[str, Any],
    bundle: dict[str, Any],
    trace_path: Path,
) -> dict[str, Any]:
    """Return structured Evidence / Reasoning / Decision verdict for one case."""
    req = bundle["request"]
    case_id = req["case_id"]
    errors = verify_plan(plan, bundle)
    trace = _load_trace_summary(trace_path)

    metrics_entries = compute_ad_scope_metrics(bundle)
    ab_summary = aggregate_ab_tests(bundle, metrics_entries)
    expected_comp_ids = {c["comparison_id"] for c in ab_summary}
    has_pending_sec = any(e["secondary"]["status"] == "pending" for e in metrics_entries)

    comps = _parse_list(plan.get("comparisons_json"))
    crecs = _parse_list(plan.get("creative_recommendations_json"))
    erefs = _parse_list(plan.get("evidence_refs_json"))
    rationale = str(plan.get("rationale") or "").strip()

    # Pillar 1: Evidence
    ev_issues: list[str] = []
    ev_warnings: list[str] = []
    if any("source_id" in e or "post-cutoff" in e or "as_of" in e for e in errors):
        ev_issues.append("invalid or post-cutoff citation")
    if not erefs:
        ev_warnings.append("no evidence_refs_json citations")
    if not trace["exists"]:
        ev_warnings.append("missing runtime trace")
    evidence_grade = "FAIL" if ev_issues else ("WARN" if ev_warnings else "PASS")

    # Pillar 2: Reasoning
    re_issues: list[str] = []
    re_warnings: list[str] = []
    if any("comparisons_json" in e or "creative_recommendations_json" in e for e in errors):
        re_issues.append("comparison/creative schema violation")
    analyzed_ids = {c.get("comparison_id") for c in comps if c.get("status") == "analyzed"}
    missing_ab = expected_comp_ids - analyzed_ids
    if missing_ab:
        re_warnings.append(f"missing completed A/B: {','.join(sorted(missing_ab))}")
    if trace["status"] == "fallback_draft":
        re_warnings.append("used solver-draft fallback (LLM repair/escalation failed)")
    if not crecs and "test" in req.get("question", "").lower():
        re_warnings.append("question mentions testing but creative_recommendations_json is empty")
    if len(rationale) < 25:
        re_warnings.append("very short rationale")
    reasoning_grade = "FAIL" if re_issues else ("WARN" if re_warnings else "PASS")

    # Pillar 3: Decision
    de_issues: list[str] = []
    de_warnings: list[str] = []
    hard_dec_errs = [
        e for e in errors
        if any(tok in e for tok in ("budget reconciliation", "scope cap", "ad limit", "NOT eligible", "fails secondary", "unallocated_budget_usd", "allocations_json"))
    ]
    if hard_dec_errs:
        de_issues.extend(hard_dec_errs[:2])
    if any("decision_metrics_json" in e or "pending secondary" in e for e in errors):
        de_issues.append("decision metric status/pending mismatch")
    decision_grade = "FAIL" if de_issues else ("WARN" if de_warnings else "PASS")

    grades = {evidence_grade, reasoning_grade, decision_grade}
    overall = "FAIL" if "FAIL" in grades else ("WARN" if "WARN" in grades else "PASS")
    notes = ev_issues + re_issues + de_issues + ev_warnings + re_warnings + de_warnings

    return {
        "case_id": case_id,
        "evidence": evidence_grade,
        "reasoning": reasoning_grade,
        "decision": decision_grade,
        "overall": overall,
        "trace_status": trace["status"],
        "trace_tools": trace["tools"],
        "trace_llm_calls": trace["llm_calls"],
        "has_completed_ab": bool(expected_comp_ids),
        "has_pending_secondary": has_pending_sec,
        "errors": errors,
        "note": "; ".join(notes) if notes else "All deterministic checks passed.",
    }
