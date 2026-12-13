"""Deterministic verifier for schema, budget, eligibility, caps, guardrails, as_of, and IDs."""

from __future__ import annotations

import json
from typing import Any

from config import OUTPUT_COLUMNS
from metrics import compute_ad_scope_metrics

JSON_COLUMNS = [
    "allocations_json",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
]

VALID_METRIC_STATUSES = {"confirmed", "pending", "unavailable", "partial_window", "projected"}


def _parse_json_cell(val: Any, col: str) -> tuple[list[Any] | None, str | None]:
    if isinstance(val, list):
        return val, None
    if isinstance(val, str):
        try:
            parsed = json.loads(val)
        except json.JSONDecodeError as exc:
            return None, f"{col} is invalid JSON: {exc}"
        if not isinstance(parsed, list):
            return None, f"{col} must be a JSON array"
        return parsed, None
    return None, f"{col} must be a JSON array or list"


def verify_plan(plan: dict[str, Any], bundle: dict[str, Any]) -> list[str]:
    """Return list of hard rule violations for a single case plan (empty = PASS)."""
    errors: list[str] = []
    req = bundle["request"]
    case_id = req["case_id"]
    budget = float(req["budget_usd"])

    # 1. Required columns
    for col in OUTPUT_COLUMNS:
        if col not in plan:
            errors.append(f"missing column: {col}")
    if plan.get("case_id") != case_id:
        errors.append(f"case_id mismatch: got {plan.get('case_id')!r}, expected {case_id!r}")

    parsed: dict[str, list[Any]] = {}
    for col in JSON_COLUMNS:
        arr, err = _parse_json_cell(plan.get(col), col)
        if err:
            errors.append(err)
        else:
            assert arr is not None
            for idx, item in enumerate(arr):
                if not isinstance(item, dict):
                    errors.append(f"{col}[{idx}] must be an object")
            parsed[col] = arr

    if errors:
        return errors

    allocs = parsed["allocations_json"]
    dmetrics = parsed["decision_metrics_json"]
    crecs = parsed["creative_recommendations_json"]
    comps = parsed["comparisons_json"]
    erefs = parsed["evidence_refs_json"]

    scopes_by_id = {s["scope_id"]: s for s in bundle["scopes"]}
    valid_ad_ids = set(bundle["ads_by_id"].keys())
    valid_source_ids = set(bundle["valid_source_ids"])
    metrics_map = {(e["ad_variant_id"], e["scope_id"]): e for e in compute_ad_scope_metrics(bundle)}

    # 2. Budget reconciliation + eligibility + scope/ad caps + secondary guardrail
    try:
        unalloc = float(plan["unallocated_budget_usd"])
    except (TypeError, ValueError):
        errors.append(f"unallocated_budget_usd must be numeric, got {plan.get('unallocated_budget_usd')!r}")
        unalloc = -1.0

    if unalloc < -1e-6:
        errors.append(f"unallocated_budget_usd cannot be negative ({unalloc})")

    total_alloc = 0.0
    spend_by_scope: dict[str, float] = {}
    spend_by_ad_scope: dict[tuple[str, str], float] = {}

    for idx, a in enumerate(allocs):
        aid = a.get("ad_variant_id")
        scope_obj = a.get("scope")
        sid = scope_obj.get("scope_id") if isinstance(scope_obj, dict) else None
        amt = a.get("allocation_usd")

        if aid not in valid_ad_ids:
            errors.append(f"allocations_json[{idx}]: unknown ad_variant_id {aid!r}")
        if sid not in scopes_by_id:
            errors.append(f"allocations_json[{idx}]: unknown scope_id {sid!r}")
        else:
            if scopes_by_id[sid]["eligible"] != 1:
                errors.append(f"allocations_json[{idx}]: scope {sid} is NOT eligible")
        if not isinstance(amt, (int, float)) or isinstance(amt, bool) or amt < 0:
            errors.append(f"allocations_json[{idx}]: invalid allocation_usd {amt!r}")
            continue

        total_alloc += float(amt)
        if sid:
            spend_by_scope[sid] = spend_by_scope.get(sid, 0.0) + float(amt)
        if aid and sid:
            spend_by_ad_scope[(aid, sid)] = spend_by_ad_scope.get((aid, sid), 0.0) + float(amt)

            # Check ad/scope secondary guardrail when funded > 0
            if float(amt) > 0:
                m = metrics_map.get((aid, sid))
                if m is not None:
                    if m["secondary"]["meets_limit"] is False:
                        errors.append(
                            f"allocations_json[{idx}]: funded {aid} in {sid} fails secondary limit "
                            f"({m['secondary']['value']}% not {m['secondary']['operator']} {m['secondary']['limit']}%)"
                        )

    if unalloc >= 0 and abs((total_alloc + unalloc) - budget) > 0.02:
        errors.append(
            f"budget reconciliation failed: allocated ({total_alloc:.2f}) + unallocated ({unalloc:.2f}) "
            f"!= budget ({budget:.2f})"
        )

    for sid, sp in spend_by_scope.items():
        cap = scopes_by_id[sid].get("max_spend_usd")
        if cap is not None and sp > float(cap) + 0.02:
            errors.append(f"scope cap exceeded for {sid}: {sp:.2f} > {float(cap):.2f}")

    for (aid, sid), sp in spend_by_ad_scope.items():
        m = metrics_map.get((aid, sid))
        if m and m.get("ad_max_spend_usd") is not None and sp > float(m["ad_max_spend_usd"]) + 0.02:
            errors.append(
                f"ad limit exceeded for ({aid}, {sid}): {sp:.2f} > {float(m['ad_max_spend_usd']):.2f}"
            )

    # 3. decision_metrics_json structure
    for idx, dm in enumerate(dmetrics):
        primary = dm.get("primary")
        secondary = dm.get("secondary")
        if not isinstance(primary, dict) or primary.get("status") not in VALID_METRIC_STATUSES:
            errors.append(f"decision_metrics_json[{idx}]: invalid primary status")
        if not isinstance(secondary, dict) or secondary.get("status") not in VALID_METRIC_STATUSES:
            errors.append(f"decision_metrics_json[{idx}]: invalid secondary status")
        elif secondary.get("status") == "pending" and secondary.get("value") is not None:
            errors.append(f"decision_metrics_json[{idx}]: pending secondary metric must have null value")

    # 4. creative_recommendations_json IDs
    for idx, cr in enumerate(crecs):
        aid = cr.get("ad_variant_id")
        if aid is not None and aid not in valid_ad_ids:
            errors.append(f"creative_recommendations_json[{idx}]: unknown ad_variant_id {aid!r}")

    # 5. comparisons_json structure & valid completed IDs
    valid_comp_ids = {r["comparison_id"] for r in bundle["ab_rows"]}
    for idx, cp in enumerate(comps):
        st = cp.get("status")
        if st not in {"analyzed", "proposed"}:
            errors.append(f"comparisons_json[{idx}]: status must be 'analyzed' or 'proposed'")
        for list_field in ("arms", "varied", "held_fixed"):
            if not isinstance(cp.get(list_field), list):
                errors.append(f"comparisons_json[{idx}]: {list_field} must be a list of strings")
        if st == "analyzed" and cp.get("comparison_id") not in valid_comp_ids:
            errors.append(
                f"comparisons_json[{idx}]: analyzed comparison_id {cp.get('comparison_id')!r} "
                f"not visible by as_of {req['as_of']}"
            )
        if st == "proposed" and cp.get("comparison_id") is not None:
            errors.append(f"comparisons_json[{idx}]: proposed comparison must have comparison_id=null")

    # 6. evidence_refs_json source_id existence (also catches future/invisible report IDs!)
    for idx, ref in enumerate(erefs):
        src = ref.get("source_id")
        if src not in valid_source_ids:
            errors.append(f"evidence_refs_json[{idx}]: unknown or post-cutoff source_id {src!r}")

    # 7. rationale non-empty
    if not str(plan.get("rationale", "")).strip():
        errors.append("rationale must be non-empty")

    return errors
