# Token Usage and Cost Report

- **Generated:** 2026-12-13 07:40 UTC
- **Scored requests in run:** 500
- **Billing tier used:** Google Gemini API Free Tier (**actual spend: $0.00**)
- **Reference API-equivalent total cost:** $0.5605 ($0.001121 / request)

## Overall Totals

| Metric | Value |
| --- | --- |
| Total model calls | 713 |
| Total input tokens | 3,005,106 |
| Total output tokens | 649,939 |
| Total tokens | 3,655,045 |
| Average tokens / request | 7,310.1 |
| Actual cost (free tier) | $0.00 ($0.00 / request) |
| Reference estimated total cost | $0.5605 |
| Reference estimated cost / request | $0.001121 |

## Breakdown by Model

| Provider | Model | Calls | Input Tokens | Output Tokens | Total Tokens | Ref. Est. Cost (USD) |
| --- | --- | --- | --- | --- | --- | --- |
| Google | `gemini-3.1-flash-lite` | 250 | 1,120,649 | 212,061 | 1,332,710 | $0.1969 |
| Google | `gemini-3.5-flash-lite` | 463 | 1,884,457 | 437,878 | 2,322,335 | $0.3636 |

## Breakdown by Stage

| Stage | Calls | Input Tokens | Output Tokens | Total Tokens |
| --- | --- | --- | --- | --- |
| `agent_decide` | 538 | 2,352,904 | 548,357 | 2,901,261 |
| `agent_repair` | 37 | 193,479 | 34,667 | 228,146 |
| `eval_judge` | 50 | 296,359 | 38,059 | 334,418 |
| `media_index` | 88 | 162,364 | 28,856 | 191,220 |

> Reference prices per 1M tokens are approximate published USD list rates used only for transparent comparison; actual execution used the free tier ($0.00).
