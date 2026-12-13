"""Exact metric calculations, A/B arm pooling, and feasible draft allocation solver."""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any


def _clean_number(val: float | int | None, ndigits: int = 2) -> float | int | None:
    if val is None or (isinstance(val, float) and (math.isnan(val) or math.isinf(val))):
        return None
    r = round(float(val), ndigits)
    if abs(r - round(r)) < 1e-9:
        return int(round(r))
    return r


def _parse_optional_float(val: Any) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    return float(s)


def _passes_secondary(value_pct: float | None, operator: str, limit_pct: float | None) -> bool | None:
    if value_pct is None or limit_pct is None:
        return None
    if operator == "<=":
        return value_pct <= limit_pct + 1e-9
    if operator == ">=":
        return value_pct >= limit_pct - 1e-9
    if operator == "<":
        return value_pct < limit_pct
    if operator == ">":
        return value_pct > limit_pct
    return None


def _compute_primary_metric(
    objective: str,
    spend_usd: float,
    outcome_count: int | None,
    outcome_status: str,
    outcome_value_usd: float | None,
    incentive_cost_usd: float | None,
) -> dict[str, Any]:
    if outcome_status == "pending":
        unit = "count" if objective == "max_confirmed_outcomes" else "USD"
        return {"name": objective, "value": None, "unit": unit, "status": "pending"}
    if outcome_status != "confirmed" or outcome_count is None:
        unit = "count" if objective == "max_confirmed_outcomes" else "USD"
        return {"name": objective, "value": None, "unit": unit, "status": "unavailable"}

    if objective == "cost_per_outcome":
        if outcome_count <= 0:
            return {"name": "cost_per_outcome", "value": None, "unit": "USD", "status": "unavailable"}
        return {
            "name": "cost_per_outcome",
            "value": _clean_number(spend_usd / outcome_count, 2),
            "unit": "USD",
            "status": "confirmed",
        }

    if objective == "net_value":
        unit_val = outcome_value_usd or 0.0
        unit_inc = incentive_cost_usd or 0.0
        net = (unit_val - unit_inc) * outcome_count - spend_usd
        return {
            "name": "net_value",
            "value": _clean_number(net, 2),
            "unit": "USD",
            "status": "confirmed",
        }

    # max_confirmed_outcomes
    return {
        "name": "max_confirmed_outcomes",
        "value": int(outcome_count),
        "unit": "count",
        "status": "confirmed",
    }


def _primary_score_for_ranking(
    objective: str,
    primary: dict[str, Any],
    spend_usd: float,
    outcome_count: int | None,
) -> tuple[bool, float]:
    """Return (is_rankable, score) where higher score is better."""
    val = primary.get("value")
    if primary.get("status") != "confirmed" or val is None:
        return False, float("-inf")
    if objective == "cost_per_outcome":
        return True, -float(val)  # lower cost is better
    if objective == "net_value":
        # Rank by net value per dollar spent when spend > 0
        if spend_usd > 0:
            return True, float(val) / spend_usd
        return True, float(val)
    # max_confirmed_outcomes: rank by outcomes per dollar spent (efficiency)
    if outcome_count is not None and spend_usd > 0:
        return True, float(outcome_count) / spend_usd
    return True, float(val)


def compute_ad_scope_metrics(bundle: dict[str, Any]) -> list[dict[str, Any]]:
    """Aggregate deliveries, latest outcomes, secondary metrics, and limits per (ad_id, scope_id)."""
    req = bundle["request"]
    as_of = req["as_of"]
    objective = req["objective"]
    success_event = req["success_event"]
    sec_metric = req["secondary_metric"]
    sec_op = req["secondary_operator"]
    sec_limit = _parse_optional_float(req.get("secondary_limit_pct"))
    outcome_val = _parse_optional_float(req.get("outcome_value_usd"))
    incentive_cost = _parse_optional_float(req.get("incentive_cost_usd"))

    scopes_by_id = {s["scope_id"]: s for s in bundle["scopes"]}

    # Index latest reports by delivery_id
    outcomes_by_del: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in bundle["outcomes_latest"]:
        outcomes_by_del[row["delivery_id"]][row["event"]] = row

    sec_by_del: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in bundle["secondary_latest"]:
        sec_by_del[row["delivery_id"]][row["metric"]] = row

    # Active ad limits per (scope_id, ad_id): take most restrictive across active records
    # (or latest effective_on/reported_on; here we intersect max_spend_usd and remaining_capacity)
    ad_limits_map: dict[tuple[str, str], dict[str, Any]] = {}
    for lim in bundle["ad_limits"]:
        key = (lim["scope_id"], lim["ad_id"])
        cur = ad_limits_map.get(key)
        if cur is None:
            ad_limits_map[key] = {
                "max_spend_usd": lim["max_spend_usd"],
                "remaining_capacity": lim["remaining_capacity"],
                "limit_ids": [lim["limit_id"]],
                "reasons": [lim["reason"]],
            }
        else:
            if lim["max_spend_usd"] is not None:
                cur["max_spend_usd"] = (
                    lim["max_spend_usd"]
                    if cur["max_spend_usd"] is None
                    else min(cur["max_spend_usd"], lim["max_spend_usd"])
                )
            if lim["remaining_capacity"] is not None:
                cur["remaining_capacity"] = (
                    lim["remaining_capacity"]
                    if cur["remaining_capacity"] is None
                    else min(cur["remaining_capacity"], lim["remaining_capacity"])
                )
            cur["limit_ids"].append(lim["limit_id"])
            cur["reasons"].append(lim["reason"])

    # Group deliveries by (ad_id, scope_id)
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for d in bundle["deliveries"]:
        grouped[(d["ad_id"], d["scope_id"])].append(d)

    entries: list[dict[str, Any]] = []
    for (ad_id, scope_id), dels in sorted(grouped.items(), key=lambda x: (x[0][1], x[0][0])):
        scope = scopes_by_id.get(scope_id, {})
        total_spend = sum(float(d["spend_usd"]) for d in dels)
        total_impressions = sum(int(d["impressions"]) for d in dels)
        total_clicks = sum(int(d["clicks"]) for d in dels)

        # Outcome aggregation for success_event
        out_counts: list[int] = []
        out_pending = False
        out_missing = False
        out_settles_on: list[str] = []
        out_report_ids: list[str] = []
        for d in dels:
            rep = outcomes_by_del.get(d["delivery_id"], {}).get(success_event)
            if rep is None:
                out_missing = True
                continue
            out_report_ids.append(rep["report_id"])
            if rep["count"] is None or (rep["settles_on"] and rep["settles_on"] > as_of):
                out_pending = True
                if rep["settles_on"]:
                    out_settles_on.append(rep["settles_on"])
            else:
                out_counts.append(int(rep["count"]))

        if out_pending:
            out_status = "pending"
            total_outcomes: int | None = None
        elif out_missing and not out_counts:
            out_status = "unavailable"
            total_outcomes = None
        else:
            out_status = "partial_window" if out_missing else "confirmed"
            total_outcomes = sum(out_counts)

        # Secondary metric aggregation
        sec_num = 0
        sec_den = 0
        sec_pending = False
        sec_missing = False
        sec_settles_on: list[str] = []
        sec_report_ids: list[str] = []
        for d in dels:
            srep = sec_by_del.get(d["delivery_id"], {}).get(sec_metric)
            if srep is None:
                sec_missing = True
                continue
            sec_report_ids.append(srep["report_id"])
            if srep["numerator"] is None or (srep["settles_on"] and srep["settles_on"] > as_of):
                sec_pending = True
                if srep["settles_on"]:
                    sec_settles_on.append(srep["settles_on"])
            else:
                sec_num += int(srep["numerator"])
                sec_den += int(srep["denominator"] or 0)

        if sec_pending:
            sec_status = "pending"
            sec_val: float | None = None
        elif sec_missing and sec_den == 0:
            sec_status = "unavailable"
            sec_val = None
        elif sec_den <= 0:
            sec_status = "unavailable"
            sec_val = None
        else:
            sec_status = "partial_window" if sec_missing else "confirmed"
            sec_val = _clean_number((sec_num / sec_den) * 100.0, 2)

        primary = _compute_primary_metric(
            objective=objective,
            spend_usd=total_spend,
            outcome_count=total_outcomes,
            outcome_status=out_status,
            outcome_value_usd=outcome_val,
            incentive_cost_usd=incentive_cost,
        )
        meets_limit = _passes_secondary(sec_val, sec_op, sec_limit) if sec_status == "confirmed" else None

        secondary = {
            "name": sec_metric,
            "value": sec_val,
            "unit": "percent",
            "status": sec_status,
            "operator": sec_op,
            "limit": _clean_number(sec_limit, 2),
            "meets_limit": meets_limit,
        }

        lim_info = ad_limits_map.get((scope_id, ad_id), {})
        entries.append({
            "ad_variant_id": ad_id,
            "scope_id": scope_id,
            "eligible": scope.get("eligible") == 1,
            "scope_max_spend_usd": scope.get("max_spend_usd"),
            "ad_max_spend_usd": lim_info.get("max_spend_usd"),
            "ad_remaining_capacity": lim_info.get("remaining_capacity"),
            "limit_ids": lim_info.get("limit_ids", []),
            "limit_reasons": lim_info.get("reasons", []),
            "delivery_ids": [d["delivery_id"] for d in dels],
            "spend_usd": _clean_number(total_spend, 2),
            "impressions": total_impressions,
            "clicks": total_clicks,
            "outcome_count": total_outcomes,
            "outcome_report_ids": out_report_ids,
            "outcome_settles_on": sorted(set(out_settles_on)),
            "secondary_numerator": None if sec_pending or (sec_missing and sec_den == 0) else sec_num,
            "secondary_denominator": None if sec_pending and sec_den == 0 else sec_den,
            "secondary_report_ids": sec_report_ids,
            "secondary_settles_on": sorted(set(sec_settles_on)),
            "primary": primary,
            "secondary": secondary,
        })

    return entries


def aggregate_ab_tests(bundle: dict[str, Any], metrics_entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Aggregate completed A/B comparisons by (comparison_id, arm_id)."""
    ab_rows = bundle["ab_rows"]
    if not ab_rows:
        return []

    del_by_id = {d["delivery_id"]: d for d in bundle["deliveries"]}
    req = bundle["request"]
    as_of = req["as_of"]
    objective = req["objective"]
    success_event = req["success_event"]
    sec_metric = req["secondary_metric"]
    sec_op = req["secondary_operator"]
    sec_limit = _parse_optional_float(req.get("secondary_limit_pct"))
    outcome_val = _parse_optional_float(req.get("outcome_value_usd"))
    incentive_cost = _parse_optional_float(req.get("incentive_cost_usd"))

    out_by_del: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for r in bundle["outcomes_latest"]:
        out_by_del[r["delivery_id"]][r["event"]] = r

    sec_by_del: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for r in bundle["secondary_latest"]:
        sec_by_del[r["delivery_id"]][r["metric"]] = r

    by_comp: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in ab_rows:
        by_comp[r["comparison_id"]].append(r)

    results: list[dict[str, Any]] = []
    for comp_id, rows in sorted(by_comp.items()):
        by_arm: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            by_arm[r["arm_id"]].append(r)

        arms_summary: list[dict[str, Any]] = []
        for arm_id, arm_rows in sorted(by_arm.items()):
            del_ids = [r["delivery_id"] for r in arm_rows]
            spend = 0.0
            out_total = 0
            out_pending = False
            out_missing = False
            sec_num = 0
            sec_den = 0
            sec_pending = False
            sec_missing = False
            ad_ids = set()
            scope_ids = set()

            for did in del_ids:
                d = del_by_id.get(did)
                if d:
                    spend += float(d["spend_usd"])
                    ad_ids.add(d["ad_id"])
                    scope_ids.add(d["scope_id"])
                orep = out_by_del.get(did, {}).get(success_event)
                if orep is None:
                    out_missing = True
                elif orep["count"] is None or (orep["settles_on"] and orep["settles_on"] > as_of):
                    out_pending = True
                else:
                    out_total += int(orep["count"])
                srep = sec_by_del.get(did, {}).get(sec_metric)
                if srep is None:
                    sec_missing = True
                elif srep["numerator"] is None or (srep["settles_on"] and srep["settles_on"] > as_of):
                    sec_pending = True
                else:
                    sec_num += int(srep["numerator"])
                    sec_den += int(srep["denominator"] or 0)

            out_status = "pending" if out_pending else ("unavailable" if out_missing and out_total == 0 else "confirmed")
            sec_status = "pending" if sec_pending else ("unavailable" if sec_den == 0 else "confirmed")
            sec_val = _clean_number((sec_num / sec_den) * 100.0, 2) if sec_status == "confirmed" else None
            primary = _compute_primary_metric(
                objective=objective,
                spend_usd=spend,
                outcome_count=None if out_status != "confirmed" else out_total,
                outcome_status=out_status,
                outcome_value_usd=outcome_val,
                incentive_cost_usd=incentive_cost,
            )
            arms_summary.append({
                "arm_id": arm_id,
                "delivery_ids": del_ids,
                "ad_ids": sorted(ad_ids),
                "scope_ids": sorted(scope_ids),
                "spend_usd": _clean_number(spend, 2),
                "outcome_count": None if out_status != "confirmed" else out_total,
                "primary": primary,
                "secondary_numerator": None if sec_status != "confirmed" else sec_num,
                "secondary_denominator": None if sec_status != "confirmed" else sec_den,
                "secondary_value_pct": sec_val,
                "secondary_status": sec_status,
                "meets_limit": _passes_secondary(sec_val, sec_op, sec_limit) if sec_status == "confirmed" else None,
            })

        results.append({
            "comparison_id": comp_id,
            "reported_on": max(r["reported_on"] for r in rows),
            "changed_element": rows[0]["changed_element"],
            "held_fixed": rows[0]["held_fixed"],
            "arms": arms_summary,
        })

    return results


def propose_draft_allocation(
    bundle: dict[str, Any],
    metrics_entries: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], float | int]:
    """Produce a guaranteed-feasible greedy draft allocation respecting all hard caps."""
    req = bundle["request"]
    budget = float(req["budget_usd"])
    objective = req["objective"]

    scopes_by_id = {s["scope_id"]: s for s in bundle["scopes"]}

    # Track remaining scope budgets
    scope_remaining: dict[str, float] = {}
    for s in bundle["scopes"]:
        if s["eligible"] != 1:
            scope_remaining[s["scope_id"]] = 0.0
        elif s["max_spend_usd"] is None:
            scope_remaining[s["scope_id"]] = budget
        else:
            scope_remaining[s["scope_id"]] = max(0.0, float(s["max_spend_usd"]))

    # Filter candidates: eligible, confirmed primary, confirmed secondary that passes limit
    candidates: list[tuple[float, dict[str, Any]]] = []
    for entry in metrics_entries:
        if not entry["eligible"]:
            continue
        if entry["primary"]["status"] != "confirmed":
            continue
        if entry["secondary"]["status"] != "confirmed":
            continue
        if entry["secondary"]["meets_limit"] is not True:
            continue
        rankable, score = _primary_score_for_ranking(
            objective=objective,
            primary=entry["primary"],
            spend_usd=float(entry["spend_usd"] or 0.0),
            outcome_count=entry["outcome_count"],
        )
        if not rankable:
            continue
        candidates.append((score, entry))

    # Best score first; tie-break deterministically by scope_id, ad_variant_id
    candidates.sort(key=lambda x: (-x[0], x[1]["scope_id"], x[1]["ad_variant_id"]))

    remaining_budget = budget
    allocations: list[dict[str, Any]] = []

    for _, entry in candidates:
        if remaining_budget <= 1e-6:
            break
        sid = entry["scope_id"]
        aid = entry["ad_variant_id"]

        cap = min(remaining_budget, scope_remaining.get(sid, 0.0))
        if entry["ad_max_spend_usd"] is not None:
            cap = min(cap, max(0.0, float(entry["ad_max_spend_usd"])))

        # If remaining_capacity is specified and objective is cost_per_outcome > 0, cap spend conservatively
        rem_cap = entry["ad_remaining_capacity"]
        if rem_cap is not None:
            if rem_cap <= 0:
                cap = 0.0
            elif entry["primary"]["name"] == "cost_per_outcome" and entry["primary"]["value"]:
                cap = min(cap, float(rem_cap) * float(entry["primary"]["value"]))

        alloc = _clean_number(cap, 2)
        if alloc is None or alloc <= 0:
            continue

        allocations.append({
            "ad_variant_id": aid,
            "scope": {"scope_id": sid},
            "allocation_usd": alloc,
        })
        remaining_budget -= float(alloc)
        scope_remaining[sid] = max(0.0, scope_remaining[sid] - float(alloc))

    unallocated = _clean_number(max(0.0, remaining_budget), 2)
    return allocations, 0 if unallocated is None else unallocated


def build_baseline_row(bundle: dict[str, Any]) -> dict[str, Any]:
    """Build a valid, verifier-passing solver-only baseline plan for one case."""
    req = bundle["request"]
    metrics_entries = compute_ad_scope_metrics(bundle)
    ab_summary = aggregate_ab_tests(bundle, metrics_entries)
    allocations, unallocated = propose_draft_allocation(bundle, metrics_entries)

    decision_metrics = [
        {
            "ad_variant_id": e["ad_variant_id"],
            "scope": {"scope_id": e["scope_id"]},
            "primary": e["primary"],
            "secondary": e["secondary"],
        }
        for e in metrics_entries
    ]

    comparisons = []
    for comp in ab_summary:
        arm_notes = []
        for a in comp["arms"]:
            pv = a["primary"]["value"]
            sv = a["secondary_value_pct"]
            arm_notes.append(
                f"{a['arm_id']}: primary={pv} ({a['primary']['status']}), "
                f"secondary={sv}% ({a['secondary_status']}, meets_limit={a['meets_limit']})"
            )
        comparisons.append({
            "status": "analyzed",
            "comparison_id": comp["comparison_id"],
            "arms": [a["arm_id"] for a in comp["arms"]],
            "varied": [comp["changed_element"]],
            "held_fixed": [comp["held_fixed"]],
            "finding": "; ".join(arm_notes),
        })

    evidence_refs: list[dict[str, str]] = [
        {
            "source_id": req["case_id"],
            "detail": f"Budget ${req['budget_usd']}, objective={req['objective']}, limit {req['secondary_operator']} {req['secondary_limit_pct']}% {req['secondary_metric']}",
        }
    ]
    for alloc in allocations:
        evidence_refs.append({
            "source_id": alloc["scope"]["scope_id"],
            "detail": f"Eligible scope funded with ${alloc['allocation_usd']} for {alloc['ad_variant_id']}",
        })
    for comp in ab_summary:
        evidence_refs.append({
            "source_id": comp["comparison_id"],
            "detail": "Completed A/B comparison available by as_of",
        })
    for e in metrics_entries:
        for rid in e["outcome_report_ids"][:1]:
            evidence_refs.append({"source_id": rid, "detail": f"Outcome report for {e['ad_variant_id']} in {e['scope_id']}"})
        for rid in e["secondary_report_ids"][:1]:
            evidence_refs.append({"source_id": rid, "detail": f"Secondary report for {e['ad_variant_id']} in {e['scope_id']}"})

    if allocations:
        parts = [f"{a['ad_variant_id']} in {a['scope']['scope_id']} (${a['allocation_usd']})" for a in allocations]
        rationale = (
            f"Baseline feasible allocation: funded {', '.join(parts)}; "
            f"left ${unallocated} unallocated. Only eligible scopes with confirmed primary metrics "
            f"and passing {req['secondary_metric']} ({req['secondary_operator']} {req['secondary_limit_pct']}%) were funded."
        )
    else:
        rationale = (
            f"Baseline feasible allocation: left full ${unallocated} unallocated because no eligible "
            f"ad/scope had both confirmed primary outcomes and a passing {req['secondary_metric']} by {req['as_of']}."
        )

    return {
        "case_id": req["case_id"],
        "allocations_json": allocations,
        "unallocated_budget_usd": unallocated,
        "decision_metrics_json": decision_metrics,
        "creative_recommendations_json": [],
        "comparisons_json": comparisons,
        "evidence_refs_json": evidence_refs,
        "rationale": rationale,
    }
