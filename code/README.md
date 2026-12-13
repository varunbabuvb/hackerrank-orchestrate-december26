# Campaign Budget Allocation Agent — Solution README

> HackerRank Orchestrate · December 2026 — *Are the Campaigns Working?*

## Overview

This solution implements a hybrid multimodal agent and full evaluator across 30 client campaigns and 500 scored requests:

```mermaid
flowchart LR
    A["marketing_requests.csv"] --> R["Retrieve (data.py)<br/>8 SQLite DBs + 30 briefs<br/>strict as_of cutoff"]
    M["dataset/media/<br/>60 .jpg + 28 .mp4"] --> MI["One-Time VLM Indexer (media.py)<br/>cache/media_index.json"]
    MI --> D
    R --> P["Propose (metrics.py)<br/>exact metrics, A/B pooling,<br/>feasible draft solver"]
    P --> D["Decide (agent.py)<br/>Gemini LLM call + hash cache"]
    D --> V["Verify (verifier.py)<br/>schema, caps, budget, as_of, IDs"]
    V -- "fail (max 1 repair;<br/>1 HARD escalation)" --> D
    V -- "pass (or flagged fallback)" --> W["output.csv + code/traces/<br/>+ usage ledger"]
    W --> E["Evaluator (evaluation/main.py)<br/>checks.py + batched judge.py"]
    E --> O["evaluation/evaluation.md<br/>evaluation/usage_report.md"]
```

1. **Retrieve (`code/data.py`):** Loads all 8 SQLite databases and 30 campaign briefs read-only with strict `as_of` temporal filtering (`reported_on <= as_of`, latest snapshot per delivery/event or delivery/metric). Every read is logged as a structured tool call in `code/traces/<case_id>.jsonl`.
2. **Pre-index Media (`code/media.py`):** One-time Gemini VLM pass over all 88 creative assets (60 `.jpg` images + 28 `.mp4` videos) cached in `code/cache/media_index.json` with timestamped video segments, on-screen text, opening hooks, and CTA details.
3. **Propose (`code/metrics.py`):** Exact calculation of all 3 objectives (`cost_per_outcome`, `net_value`, `max_confirmed_outcomes`), secondary guardrail checks (`<=` / `>=`), pooled A/B arm statistics, and a greedy cap-respecting draft allocation solver.
4. **Decide (`code/agent.py`):** One structured Gemini call per case reviews the compact evidence dossier, media observations, A/B stats, and solver draft to produce the final allocation, creative recommendations, completed/proposed A/B comparisons, citations, and rationale.
5. **Verify & Repair (`code/verifier.py`):** Hard checks on schema, JSON types, `as_of` isolation, valid IDs, eligibility, scope/ad caps, remaining capacity, secondary limits, and budget reconciliation. Failures trigger 1 repair call, then 1 escalation call on `GEMINI_MODEL_HARD`, and finally a flagged solver-draft fallback if all retries fail.
6. **Evaluate (`code/evaluation/main.py`):** Deterministic Evidence/Reasoning/Decision checks on all 500 cases (`checks.py`) plus a batched Gemini LLM-as-a-judge (10 cases/call, `judge.py`), outputting `evaluation/evaluation.md` (500 verdicts) and `evaluation/usage_report.md`.

## Setup

```bash
pip install -r code/requirements.txt
cp code/.env.example code/.env
```

Fill in `code/.env` (never commit `.env` or include it in `code.zip`):
- `GEMINI_API_KEY_VLM` — used for `index-media` (separate Google Cloud project recommended for independent free-tier quota)
- `GEMINI_API_KEY_LLM` — used for `run` and batched judge (optional `GEMINI_API_KEY_JUDGE` overrides judge key)
- `GEMINI_MODEL_VLM`, `GEMINI_MODEL`, `GEMINI_MODEL_HARD` — defaults to `gemini-3.5-flash-lite` / `gemini-3.5-flash`

Verify environment and callable models:

```bash
python code/main.py check
```

## Reproduce `output.csv` and Evaluator Reports

```bash
# 1. (Already cached in cache/media_index.json; regenerate from dataset/media/ if needed)
python code/main.py index-media

# 2. Generate output.csv at the repository root (500 scored requests, checkpointed & cached)
python code/main.py run

# 3. Run full evaluator (deterministic checks + batched LLM judge)
python code/evaluation/main.py
```

Optional baseline-only command (no LLM calls, valid feasible CSV):

```bash
python code/main.py baseline
```

## How Comparisons & Multimodal Evidence Are Used

- **Completed A/B comparisons:** Deliveries belonging to the same `(comparison_id, arm_id)` visible by `as_of` are aggregated in `metrics.py`. The agent reports both arms' primary and secondary metrics, limit pass/fail, and pending states, crediting an isolated creative element only when audience, placement, and offer are held fixed.
- **Proposed tests:** When more evidence would change the decision, the agent proposes a follow-up test with `arms`, `varied`, `held_fixed`, `decision_rule`, and—when priced or dated—`estimated_cost_usd`, `available_for_test_usd`, `fits_budget`, and `fits_deadline`. Proposed test costs are never subtracted from `unallocated_budget_usd`.
- **Media & peer ads:** Video segment observations (`MM:SS–MM:SS`) are paired with `video_segment_metrics` retention/CTA counts. Peer ads (`ad_source = 'peer'`) are used as creative inspiration or benchmark only when comparable.

## Cost & Nondeterminism Notes

- Built and executed on the **Google Gemini API Free Tier** (`$0.00` actual spend). See `evaluation/usage_report.md` for exact model calls, token counts, per-request averages, and reference list-price estimates.
- Temperature is set low (`0.1` for agent/VLM, `0.0` for judge) and responses are cached by `sha256(model, system_prompt, user_prompt)` for repeatability. Minor phrasing differences can occur if re-run from scratch with `--no-cache`.
- Runtime traces live in `code/traces/<case_id>.jsonl` (included in `code.zip`).
