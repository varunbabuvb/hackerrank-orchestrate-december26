"""Batched Gemini qualitative LLM-as-a-judge evaluator (10 cases/call)."""

from __future__ import annotations

import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import Config
from media import append_usage_record

_JSON_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def _strip_fences(text: str) -> str:
    return _JSON_FENCE_RE.sub("", text.strip()).strip()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _extract_tokens(response: Any) -> tuple[int, int]:
    usage = getattr(response, "usage_metadata", None)
    if usage is None:
        return 0, 0
    return (
        int(getattr(usage, "prompt_token_count", 0) or 0),
        int(getattr(usage, "candidates_token_count", 0) or 0),
    )


def _parse_json_field(val: Any) -> Any:
    if isinstance(val, str):
        try:
            return json.loads(val)
        except json.JSONDecodeError:
            return []
    return val if val is not None else []


def run_batched_judge(
    cfg: Config,
    items: list[dict[str, Any]],
    batch_size: int = 10,
) -> dict[str, dict[str, Any]]:
    """Run batched LLM-as-a-judge over items and return map case_id -> verdict dict."""
    api_key = cfg.gemini_api_key_judge or cfg.gemini_api_key_llm
    if not api_key:
        print("[WARN] No GEMINI_API_KEY_JUDGE / GEMINI_API_KEY_LLM configured; skipping LLM judge.")
        return {}

    from google import genai  # type: ignore
    from google.genai import types  # type: ignore

    system_prompt = (cfg.prompts_dir / "judge.md").read_text(encoding="utf-8")
    client = genai.Client(api_key=api_key)
    cache_dir = cfg.llm_cache_dir / "judge"
    cache_dir.mkdir(parents=True, exist_ok=True)

    verdicts: dict[str, dict[str, Any]] = {}
    last_ts = 0.0
    total_batches = (len(items) + batch_size - 1) // batch_size

    for b_idx in range(total_batches):
        batch = items[b_idx * batch_size : (b_idx + 1) * batch_size]
        payload = json.dumps(batch, separators=(",", ":"), ensure_ascii=False)
        h = hashlib.sha256((cfg.gemini_model + "\x00" + system_prompt + "\x00" + payload).encode("utf-8")).hexdigest()
        cache_file = cache_dir / f"{h}.json"

        parsed: list[dict[str, Any]] | None = None
        if cache_file.exists():
            try:
                parsed = json.loads(cache_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                parsed = None

        if parsed is None:
            for attempt in range(1, cfg.max_retries + 1):
                min_gap = 60.0 / max(1, cfg.llm_rpm_limit)
                elapsed = time.monotonic() - last_ts
                if last_ts > 0 and elapsed < min_gap:
                    time.sleep(min_gap - elapsed)
                last_ts = time.monotonic()
                t0 = time.monotonic()
                try:
                    resp = client.models.generate_content(
                        model=cfg.gemini_model,
                        contents=f"Evaluate these {len(batch)} campaign plans:\n{payload}",
                        config=types.GenerateContentConfig(
                            system_instruction=system_prompt,
                            temperature=0.0,
                            response_mime_type="application/json",
                        ),
                    )
                    lat = round(time.monotonic() - t0, 2)
                    in_tok, out_tok = _extract_tokens(resp)
                    raw = getattr(resp, "text", "") or ""
                    obj = json.loads(_strip_fences(raw))
                    if not isinstance(obj, list):
                        raise ValueError("Judge did not return a JSON list")
                    parsed = obj
                    cache_file.write_text(json.dumps(parsed, ensure_ascii=False), encoding="utf-8")
                    append_usage_record(cfg.usage_ledger_path, {
                        "ts": _utc_now(),
                        "stage": "eval_judge",
                        "key_role": "judge",
                        "model": cfg.gemini_model,
                        "ref": f"batch_{b_idx + 1}",
                        "input_tokens": in_tok,
                        "output_tokens": out_tok,
                        "latency_s": lat,
                    })
                    print(f"  [Judge {b_idx + 1}/{total_batches}] {len(batch)} cases | in={in_tok} out={out_tok} tok | {lat}s", flush=True)
                    break
                except Exception as exc:
                    if attempt < cfg.max_retries:
                        wait_s = min(60.0, 2.0 ** attempt * 2.0)
                        print(f"  [Judge retry {attempt}/{cfg.max_retries}] {type(exc).__name__}: {exc} (sleep {wait_s:.0f}s)")
                        time.sleep(wait_s)
                    else:
                        print(f"  [Judge FAIL batch {b_idx + 1}] {type(exc).__name__}: {exc}")
                        break

        if parsed:
            for row in parsed:
                if isinstance(row, dict) and row.get("case_id"):
                    verdicts[row["case_id"]] = row

    return verdicts


def build_judge_item(req: dict[str, str], plan: dict[str, Any], det: dict[str, Any]) -> dict[str, Any]:
    return {
        "case_id": req["case_id"],
        "question": req["question"][:400],
        "as_of": req["as_of"],
        "decision_deadline": req["decision_deadline"],
        "budget_usd": req["budget_usd"],
        "objective": req["objective"],
        "secondary_rule": f"{req['secondary_metric']} {req['secondary_operator']} {req['secondary_limit_pct']}%",
        "context": {
            "has_completed_ab_tests": det["has_completed_ab"],
            "has_pending_secondary": det["has_pending_secondary"],
            "deterministic_status": det["overall"],
        },
        "plan": {
            "allocations_json": _parse_json_field(plan.get("allocations_json")),
            "unallocated_budget_usd": plan.get("unallocated_budget_usd"),
            "creative_recommendations_json": _parse_json_field(plan.get("creative_recommendations_json")),
            "comparisons_json": _parse_json_field(plan.get("comparisons_json")),
            "rationale": plan.get("rationale"),
        },
    }
