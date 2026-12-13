# Evaluation Report — HackerRank Orchestrate (December 2026)

- **Generated:** 2026-12-13 07:40 UTC
- **Predictions file:** `output.csv`
- **Total evaluated cases:** 500
- **LLM-as-a-judge coverage:** 500/500 cases

## Summary Verdicts

| Overall | Count | Share |
| --- | --- | --- |
| PASS | 485 | 97.0% |
| WARN | 11 | 2.2% |
| FAIL | 4 | 0.8% |

## Agent Run Execution Statuses (from `code/traces/`)

| Status | Count |
| --- | --- |
| `pass` | 470 |
| `repaired` | 30 |

## Per-Case Verdicts

| case_id | Overall | Evidence | Reasoning | Decision | Trace | Note |
| --- | --- | --- | --- | --- | --- | --- |
| case_36 | FAIL | PASS | PASS | FAIL | pass | Judge: The rationale identifies ad_11 as superior but allocates the budget to ad_09, failing to follow the stated decision rule. |
| case_37 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly respects market spend caps and justifies the unallocated budget. |
| case_38 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is well-supported by performance data and adheres to the secondary guardrail. |
| case_41 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses A/B test results to justify the allocation and creative recommendation. |
| case_43 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-reasoned, meeting all constraints and performance objectives. |
| case_44 | FAIL | PASS | PASS | FAIL | pass | Judge: The rationale ignores the instruction to use signed contribution value, choosing the lower-value variant instead. |
| case_46 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, data-driven, and adheres to all constraints. |
| case_47 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly leverages A/B test findings to inform the allocation and creative strategy. |
| case_48 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-supported by A/B test data and adheres to all secondary guardrails. |
| case_49 | PASS | PASS | PASS | PASS | pass | Judge: The plan is sound, correctly identifying the most efficient scope and adhering to constraints. |
| case_50 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles scope constraints, secondary guardrails, and provides a clear rationale for the unallocated budget. |
| case_52 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively reconciles past performance with specific creative requirements and adheres to the budget. |
| case_54 | PASS | PASS | PASS | PASS | pass | Judge: The plan respects the block-based budget constraints and secondary return rate limits appropriately. |
| case_55 | PASS | PASS | PASS | PASS | pass | Judge: The plan logically handles the zero-outcome cohort by proposing a test and leaving the budget unallocated. |
| case_57 | PASS | PASS | PASS | PASS | pass | Judge: The plan uses the reference extract correctly and provides a clear decision rule for future testing. |
| case_58 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies that pending data prevents funding the variant and adheres to the decision deadline. |
| case_59 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes net value and adheres to the cancellation rate guardrail. |
| case_60 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly excludes the failing variant and allocates the full budget to the compliant option. |
| case_61 | PASS | PASS | PASS | PASS | pass | Judge: The plan aligns creative recommendations with placement requirements and provides a clear test path. |
| case_62 | PASS | PASS | PASS | PASS | pass | Judge: The plan respects scope caps and provides a clear rationale for the unallocated budget. |
| case_63 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly adheres to the single-block constraint and budget limits while meeting the secondary guardrail. |
| case_64 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively balances the placement requirements with the secondary failure rate guardrail. |
| case_65 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is well-justified by cost-per-outcome performance and adherence to the secondary failure rate. |
| case_67 | PASS | PASS | PASS | PASS | pass | Judge: The plan clearly justifies the allocation based on net value and return rate performance. |
| case_68 | PASS | PASS | PASS | PASS | pass | Judge: The plan provides a specific, actionable creative recommendation inspired by peer data. |
| case_70 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly validates the outcome threshold before allocating the remaining budget. |
| case_71 | PASS | PASS | PASS | PASS | pass | Judge: The plan uses A/B test findings to justify the allocation and proposes a specific, timestamped creative test. |
| case_72 | PASS | PASS | PASS | PASS | pass | Judge: The plan provides a clear, peer-inspired creative recommendation and justifies the allocation based on performance. |
| case_73 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided data and adheres to the secondary failure rate limit. |
| case_74 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly accounts for ad-specific spending caps and outcome thresholds to justify the allocation. |
| case_75 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly reconciles placement rules with the required creative elements and budget constraints. |
| case_76 | PASS | PASS | PASS | PASS | repaired | Judge: The plan adheres to the secondary metric threshold and provides a logical path for creative optimization. |
| case_77 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively leverages A/B test findings to justify the allocation and future testing strategy. |
| case_78 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in test results and maintains strict adherence to the secondary return rate guardrail. |
| case_80 | PASS | PASS | PASS | PASS | pass | Judge: The plan clearly links the creative edit to performance improvements and respects all constraints. |
| case_81 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes proven outcomes and adheres to the net value objective. |
| case_82 | PASS | PASS | PASS | PASS | pass | Judge: The plan accurately splits the budget based on signed clearance limits and provides a clear testing path. |
| case_83 | PASS | PASS | PASS | PASS | pass | Judge: The plan appropriately handles pending data by leaving budget unallocated until results settle. |
| case_85 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes verified data over pending results to ensure compliance with the decision deadline. |
| case_86 | PASS | PASS | PASS | PASS | pass | Judge: The plan uses A/B test results to justify the allocation and proposes a specific, actionable next test. |
| case_87 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly identified that the pending data prevents funding the unproven option, adhering to the 11-outcome rule. |
| case_88 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly identified that the test cannot meet the deadline and lacks sufficient budget. |
| case_89 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly prioritized the proven control variant because the test variant's secondary metric settles after the deadline. |
| case_90 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly allocated the budget to the only eligible scope meeting the secondary guardrail. |
| case_91 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly identified that the remaining balance was insufficient to meet the $24-per-arm test requirement. |
| case_93 | PASS | PASS | PASS | PASS | pass | Judge: The agent provided a clear, data-backed rationale for the allocation and a specific, actionable test proposal. |
| case_94 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly identified the most efficient scope and adhered to the secondary guardrail. |
| case_99 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly selected the superior variant based on both primary and secondary metrics. |
| case_100 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly excluded the non-compliant variant and allocated the budget to the compliant scopes. |
| case_101 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly prioritized the compliant ad variant and provided a clear path for future creative refreshes. |
| case_102 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly applies the 11-outcome threshold and secondary guardrails to justify the full allocation. |
| case_103 | PASS | PASS | PASS | PASS | repaired | Judge: The plan adheres to strict ad-limit constraints and correctly identifies the required CTA for the specific scope. |
| case_106 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses peer creative data to inform future testing while respecting secondary return rate limits. |
| case_107 | PASS | PASS | PASS | PASS | pass | Judge: The plan provides a clear, data-backed rationale for scaling the winning variant from the A/B test. |
| case_109 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the zero-outcome cohort by proposing a specific creative revision test. |
| case_111 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly excludes the underperforming variant based on the secondary failure rate guardrail. |
| case_112 | PASS | PASS | PASS | PASS | pass | Judge: The plan clearly links the A/B test findings to the recommended creative changes and allocation. |
| case_113 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly segments regional performance and identifies that the remaining budget is insufficient for a valid test. |
| case_114 | PASS | PASS | PASS | PASS | pass | Judge: The plan meets the outcome threshold and secondary guardrails while providing a clear rationale for the chosen variant. |
| case_115 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively maximizes outcomes while staying within the secondary fulfillment rate limit. |
| case_116 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided data and adheres to all constraints. |
| case_117 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale and adherence to scope eligibility and secondary guardrails. |
| case_118 | PASS | PASS | PASS | PASS | pass | Judge: Correctly handles the unproven option constraint by keeping budget unallocated. |
| case_119 | PASS | PASS | PASS | PASS | pass | Judge: Properly triggers a creative test based on the zero-outcome condition. |
| case_121 | PASS | PASS | PASS | PASS | pass | Judge: Appropriately excludes the failing variant and reserves budget for testing. |
| case_122 | PASS | PASS | PASS | PASS | pass | Judge: Well-structured test design and adherence to secondary guardrails. |
| case_123 | PASS | PASS | PASS | PASS | pass | Judge: Clear analysis of A/B test results and logical allocation of budget. |
| case_124 | PASS | PASS | PASS | PASS | pass | Judge: Correctly identifies the need for a creative revision due to zero outcomes. |
| case_126 | PASS | PASS | PASS | PASS | pass | Judge: Solid analysis of video segments and clear path for future testing. |
| case_127 | PASS | PASS | PASS | PASS | pass | Judge: Excellent reconciliation of test results and clear decision rule for the next test. |
| case_128 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies that the variant's secondary data settles after the decision deadline and avoids premature allocation. |
| case_129 | PASS | PASS | PASS | PASS | pass | Judge: The plan adheres to the outcome threshold and correctly handles the pending status of the second ad variant. |
| case_131 | PASS | PASS | PASS | PASS | pass | Judge: The recommendation is specific, citing a peer ad and providing a clear, actionable creative improvement. |
| case_132 | PASS | PASS | PASS | PASS | pass | Judge: The plan logically proposes updating the eligible ad with successful messaging from an ineligible variant. |
| case_133 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided metrics and clearly defines the decision rule for future testing. |
| case_134 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses A/B test results to justify the allocation and specific creative recommendations. |
| case_135 | PASS | PASS | PASS | PASS | pass | Judge: The rationale clearly explains the discrepancy between scheduled and final results using the secondary failure rate. |
| case_138 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies eligible scopes and maintains guardrails while explaining the unallocated budget. |
| case_139 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly enforces the outcome threshold and handles the pending status of the second variant. |
| case_140 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-structured, evidence-based, and adheres to all constraints provided in the brief. |
| case_141 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly filters by the secondary metric and allocates the full budget to the compliant variant. |
| case_142 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-reasoned, uses the specified reference extract, and clearly defines the A/B test parameters. |
| case_143 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the shared cap and provides a clear, actionable A/B test proposal. |
| case_145 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes net value and adheres to the secondary return rate guardrail. |
| case_147 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly excludes the non-compliant variant and allocates the full budget to the compliant one. |
| case_148 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies capacity constraints and justifies the unallocated budget. |
| case_149 | PASS | PASS | PASS | PASS | pass | Judge: The plan respects the outcome threshold and secondary metric constraints while justifying the allocation. |
| case_150 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly respects scope-level spend caps and explains the unallocated budget. |
| case_151 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly filters by the secondary metric and provides a clear rationale for the allocation. |
| case_152 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided data and clearly defines the decision rule for future testing. |
| case_153 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly applies secondary guardrails and allocates budget to eligible scopes while proposing a valid A/B test. |
| case_155 | PASS | PASS | PASS | PASS | pass | Judge: The rationale clearly explains the net value calculation and the exclusion of returns. |
| case_156 | WARN | PASS | WARN | PASS | pass | Judge: The plan lacks a proposed A/B test comparison, which is a missed opportunity given the objective. |
| case_157 | PASS | PASS | PASS | PASS | repaired | Judge: The plan adheres to placement review guidelines and proposes a logical test for intent. |
| case_158 | WARN | PASS | WARN | PASS | pass | Judge: The rationale for product selection is slightly confusing regarding the contribution values, though the final allocation is logical. |
| case_160 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses peer creative as inspiration for a testable hypothesis. |
| case_161 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the failed secondary metric and proposes a constructive follow-up test. |
| case_162 | PASS | PASS | PASS | PASS | pass | Judge: The plan respects the specific creative and destination requirements for the Renault campaign. |
| case_164 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes the dashboard data and adheres to the secondary rejection rate limit. |
| case_165 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively manages the shared budget cap and proposes a clear creative test. |
| case_166 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the A/B test results and correctly applies the secondary metric guardrail. |
| case_168 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies the need for a follow-up test based on the zero-outcome status of the control. |
| case_169 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is logical and the creative recommendation is specific to the successful ad variant. |
| case_170 | PASS | PASS | PASS | PASS | pass | Judge: The plan provides a clear, actionable creative recommendation inspired by peer content while respecting all constraints. |
| case_171 | PASS | PASS | PASS | PASS | pass | Judge: The plan addresses the placement requirement and provides a clear path for creative optimization. |
| case_172 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the underperforming ad by proposing a specific revision test while allocating budget to the high-performer. |
| case_173 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is efficient and the creative recommendation is well-supported by the delivery data. |
| case_175 | PASS | PASS | PASS | PASS | pass | Judge: The plan is data-driven and adheres to the secondary metric guardrails. |
| case_176 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses peer creative as a benchmark for future testing and justifies the current allocation. |
| case_177 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly applies the outcome threshold requirement and justifies the allocation based on net value. |
| case_178 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded, respects the budget constraints, and provides a clear, logical rationale. |
| case_179 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is data-driven and adheres to the secondary guardrail requirements. |
| case_180 | PASS | PASS | PASS | PASS | pass | Judge: The rationale clearly justifies the choice based on net value and guardrail compliance. |
| case_182 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the rollout caps and reserves budget for the requested A/B test. |
| case_183 | PASS | PASS | PASS | PASS | repaired | Judge: The plan is logical and correctly identifies the need for future testing given the lack of prior A/B data. |
| case_184 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses A/B test findings to justify the allocation and creative recommendations. |
| case_188 | PASS | PASS | PASS | PASS | pass | Judge: The plan respects the design constraints and provides a clear rationale for the split allocation. |
| case_189 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the pending audit status by deferring ineligible variants. |
| case_190 | PASS | PASS | PASS | PASS | repaired | Judge: The creative recommendation is specific and well-linked to peer creative inspiration. |
| case_191 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies capacity constraints and leaves budget unallocated when no eligible options remain. |
| case_192 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided data, correctly identifies the winner, and proposes a logical follow-up test. |
| case_193 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses peer benchmarks and provides a clear, data-backed rationale for the allocation. |
| case_195 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the unallocated budget and provides a clear rationale for why the pending test does not impact current spend. |
| case_196 | PASS | PASS | PASS | PASS | pass | Judge: The plan is concise, evidence-based, and correctly identifies the winning variant from the A/B test. |
| case_197 | PASS | PASS | PASS | PASS | pass | Judge: The plan adheres to the constraints of the booking windows and provides a logical allocation strategy. |
| case_198 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-supported by the reference extract and clearly justifies the allocation to the top-performing variant. |
| case_199 | PASS | PASS | PASS | PASS | pass | Judge: The plan is coherent and correctly prioritizes the variant with the higher net contribution while respecting guardrails. |
| case_200 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies that the pending secondary report prevents the use of the better-performing variant. |
| case_201 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical and correctly identifies that budget cannot be allocated beyond the available scope caps. |
| case_202 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-reasoned and clearly justifies the allocation based on confirmed outcome volume. |
| case_205 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly excludes the ineligible ad and provides a clear, grounded rationale for the current allocation. |
| case_207 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively manages the budget across scopes and proposes a logical, well-defined creative test. |
| case_208 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is well-justified by efficiency and secondary guardrails, with a clear recommendation for future testing. |
| case_209 | PASS | PASS | PASS | PASS | pass | Judge: The decision to exclude the underperforming ad based on the secondary audit threshold is sound and well-explained. |
| case_210 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the pending outcome report by leaving budget unallocated and proposing a conditional test. |
| case_211 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is data-driven, respects guardrails, and provides specific creative recommendations. |
| case_212 | PASS | PASS | PASS | PASS | pass | Judge: The plan appropriately manages budget across multiple scopes and explains the unallocated funds clearly. |
| case_213 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is efficient and well-supported by the provided performance metrics and guardrails. |
| case_214 | PASS | PASS | PASS | PASS | repaired | Judge: The plan is well-grounded in performance data and provides a clear, actionable test proposal. |
| case_215 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, respects all constraints, and provides a clear rationale for the chosen allocation. |
| case_216 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded, uses data to justify the allocation, and correctly identifies the next testing step. |
| case_217 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for selecting the winning variant based on primary and secondary metrics. |
| case_218 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, adheres to constraints, and provides a clear path for budget deployment. |
| case_219 | PASS | PASS | PASS | PASS | repaired | Judge: Correctly identifies confounding variables in the previous test and proposes a valid, isolated follow-up. |
| case_221 | PASS | PASS | PASS | PASS | pass | Judge: The plan respects spend caps and provides a clear, actionable test proposal. |
| case_222 | PASS | PASS | PASS | PASS | pass | Judge: Appropriately handles pending data by prioritizing the confirmed safe variant while suggesting a creative transfer. |
| case_224 | WARN | PASS | WARN | PASS | pass | question mentions testing but creative_recommendations_json is empty / Judge: The plan is sound, correctly excluding the failing variant and managing the budget within constraints. |
| case_225 | PASS | PASS | PASS | PASS | pass | Judge: Correctly holds back budget for unproven options until outcome thresholds are met. |
| case_226 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-reasoned, correctly excluding the variant that breached the secondary guardrail. |
| case_227 | PASS | PASS | PASS | PASS | pass | Judge: The plan is conservative and compliant, correctly withholding budget for unproven options. |
| case_228 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided data, respects the secondary guardrail, and provides a clear, actionable test. |
| case_229 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses peer creative benchmarks to set future engagement targets while maintaining compliance. |
| case_231 | PASS | PASS | PASS | PASS | pass | Judge: The allocation logic is sound, correctly excluding non-compliant creatives based on the secondary guardrail. |
| case_232 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles pending data by leaving budget unallocated until the outcome settles. |
| case_233 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes rollout caps and identifies that the remaining budget is insufficient for a valid test. |
| case_234 | PASS | PASS | PASS | PASS | repaired | Judge: The plan is logically sound, correctly identifying the most efficient scope and creative while respecting guardrails. |
| case_235 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly interprets the pending outcome status and follows the account note for testing. |
| case_236 | PASS | PASS | PASS | PASS | pass | Judge: The plan uses specific video segment data to justify the creative recommendation and adheres to placement constraints. |
| case_237 | PASS | PASS | PASS | PASS | repaired | Judge: The plan correctly prioritizes the production note requirements for sound-off placements while maintaining secondary compliance. |
| case_238 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly applies the minimum outcome threshold to justify the allocation and confirms compliance. |
| case_240 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided delivery data and correctly identifies the winning variant. |
| case_241 | PASS | PASS | PASS | PASS | pass | Judge: Clear analysis of A/B test results with a logical, actionable follow-up test proposal. |
| case_242 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly addresses the placement requirements and proposes a relevant test for intent. |
| case_243 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is justified by net value performance and adherence to the return rate guardrail. |
| case_244 | PASS | PASS | PASS | PASS | pass | Judge: Strong evidence-based rationale linking specific creative edits to improved performance metrics. |
| case_245 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses contribution terms to justify the allocation while respecting guardrails. |
| case_246 | PASS | PASS | PASS | PASS | pass | Judge: Excellent use of video segment metrics to inform both the current allocation and future testing. |
| case_247 | PASS | PASS | PASS | PASS | pass | Judge: Correctly handles the budget constraint and block-based allocation logic. |
| case_249 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-structured, citing specific metrics and proposing a logical follow-up test. |
| case_250 | PASS | PASS | PASS | PASS | pass | Judge: The rationale clearly links the creative changes to the observed performance improvement. |
| case_251 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-supported by the A/B test results and adheres to all constraints. |
| case_253 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly identified the proven variant and met the outcome threshold requirement. |
| case_254 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly handled the pending data by not allocating budget to the unproven variant. |
| case_255 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, data-driven, and respects the secondary guardrail. |
| case_256 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is sound and respects the scope-level spend caps. |
| case_257 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes the required creative element and meets all performance criteria. |
| case_258 | PASS | PASS | PASS | PASS | pass | Judge: The rationale is clear and the allocation respects the market-specific spend caps. |
| case_260 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly identified that the pending settlement prevents immediate action on the underperforming variant. |
| case_261 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-reasoned and respects the scope-level spend caps. |
| case_263 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly deferred action on the pending variant until settlement. |
| case_264 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded, respects budget constraints, and provides a clear, actionable test. |
| case_265 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation based on performance, with a clear rationale for unallocated funds. |
| case_266 | PASS | PASS | PASS | PASS | pass | Judge: Sound reasoning for allocations and guardrail compliance. |
| case_267 | PASS | PASS | PASS | PASS | pass | Judge: Correctly prioritized the mandatory creative requirement for placement approval. |
| case_268 | PASS | PASS | PASS | PASS | pass | Judge: Strong analysis of A/B test results and clear path for future optimization. |
| case_270 | PASS | PASS | PASS | PASS | pass | Judge: Efficient allocation with a clear, logical decision rule for future testing. |
| case_272 | PASS | PASS | PASS | PASS | pass | Judge: Data-driven allocation based on outcome volume and guardrail adherence. |
| case_273 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for selecting the top-performing variant while respecting guardrails. |
| case_274 | PASS | PASS | PASS | PASS | pass | Judge: Solid, evidence-based plan that adheres to all constraints. |
| case_275 | PASS | PASS | PASS | PASS | pass | Judge: Excellent creative recommendation and strategic use of unallocated budget for testing. |
| case_276 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded, addresses the placement review criteria, and provides a clear rationale for the allocation. |
| case_277 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses the reference extract and justifies the exclusion of the less efficient ad variant. |
| case_281 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the zero-outcome condition and provides a logical path for the proposed creative test. |
| case_282 | PASS | PASS | PASS | PASS | repaired | Judge: The rationale clearly explains the net value comparison and justifies the full allocation to the superior ad. |
| case_283 | PASS | PASS | PASS | PASS | pass | Judge: The plan successfully integrates peer creative insights into a concrete test proposal while meeting all guardrails. |
| case_285 | PASS | PASS | PASS | PASS | pass | Judge: The plan is evidence-based and provides a clear, actionable recommendation for future creative testing. |
| case_287 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies the most efficient scope and provides a clear decision rule for future regional testing. |
| case_288 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-structured, meeting all secondary guardrails and providing a clear rationale for the chosen allocation. |
| case_289 | PASS | PASS | PASS | PASS | pass | Judge: The plan provides a strong, data-backed rationale for the allocation and a clear path for CTA optimization. |
| case_290 | PASS | PASS | PASS | PASS | repaired | Judge: The plan correctly identifies capacity constraints and justifies the unallocated budget based on stock restrictions. |
| case_291 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies the superior variant and adheres to the secondary substitution rate constraint. |
| case_293 | PASS | PASS | PASS | PASS | pass | Judge: The allocation effectively balances the budget across two markets while respecting the uninstall rate guardrail. |
| case_294 | PASS | PASS | PASS | PASS | pass | Judge: The plan clearly links the A/B test results to the recommended creative changes and allocation. |
| case_295 | PASS | PASS | PASS | PASS | pass | Judge: The rationale is sound, correctly prioritizing the most efficient variant while staying within eligibility constraints. |
| case_296 | PASS | PASS | PASS | PASS | pass | Judge: The plan follows the provided contribution terms and secondary constraints accurately. |
| case_297 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-reasoned, correctly identifying the most efficient variant and justifying the allocation. |
| case_298 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the pending data by leaving budget unallocated until the outcome report settles. |
| case_299 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is logically supported by the cost-per-outcome data and secondary constraint compliance. |
| case_300 | PASS | PASS | PASS | PASS | pass | Judge: The plan provides a clear, actionable creative recommendation inspired by peer data while maintaining strict guardrails. |
| case_302 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies that the pending secondary data prevents scaling the new variant, opting for the proven control. |
| case_303 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly adheres to placement rules and utilizes the full gallery as requested. |
| case_304 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively balances placement requirements with a clear, testable creative recommendation. |
| case_305 | PASS | PASS | PASS | PASS | pass | Judge: The plan uses historical A/B test data to justify the allocation and proposes a logical next step. |
| case_306 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in performance data and adheres to the secondary guardrail. |
| case_307 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles indivisible block constraints and explains the unallocated budget. |
| case_308 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies that the remaining budget cannot fund the alternative block due to constraints. |
| case_309 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly excludes the underperforming variant based on the secondary guardrail. |
| case_311 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly holds back budget for pending data, adhering to the decision deadline and rules. |
| case_312 | PASS | PASS | PASS | PASS | pass | Judge: The plan is data-driven and clearly justifies the allocation based on performance metrics. |
| case_313 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly splits budget across markets while excluding the variant that failed the secondary guardrail. |
| case_314 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided reference data and adheres to all constraints. |
| case_315 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for allocation based on performance metrics and secondary guardrails. |
| case_316 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively justifies the allocation based on efficiency and compliance with guardrails. |
| case_317 | PASS | PASS | PASS | PASS | pass | Judge: Excellent use of A/B test findings to justify creative recommendations and future testing. |
| case_318 | PASS | PASS | PASS | PASS | pass | Judge: Strong evidence-based reasoning linking creative edits to performance improvements. |
| case_319 | PASS | PASS | PASS | PASS | pass | Judge: Correctly excludes non-compliant variants and handles pending tests appropriately. |
| case_320 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation with clear explanation for unallocated budget and pending tests. |
| case_322 | PASS | PASS | PASS | PASS | pass | Judge: The plan is concise, compliant, and well-supported by the provided metrics. |
| case_323 | PASS | PASS | PASS | PASS | pass | Judge: Solid justification for the allocation based on performance and secondary guardrail compliance. |
| case_325 | PASS | PASS | PASS | PASS | pass | Judge: Well-structured plan with clear decision rules for future testing. |
| case_326 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies the placement requirements and adheres to all constraints. |
| case_327 | PASS | PASS | PASS | PASS | pass | Judge: Properly handles pending data by leaving budget unallocated until the outcome threshold is met. |
| case_328 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for excluding failing variants and maintaining current spend while awaiting test approval. |
| case_329 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation based on cost efficiency and secondary guardrail compliance. |
| case_330 | PASS | PASS | PASS | PASS | pass | Judge: Correctly respects scope spend caps while maximizing performance in eligible markets. |
| case_331 | PASS | PASS | PASS | PASS | pass | Judge: Well-reasoned creative recommendation inspired by peer data. |
| case_332 | WARN | WARN | PASS | PASS | pass | Judge: The plan ignores the lower $105 shared cap effective 2026-08-18, potentially overspending. |
| case_333 | WARN | WARN | PASS | PASS | pass | Judge: The plan ignores the lower $135 shared cap effective 2026-05-18, potentially overspending. |
| case_334 | PASS | PASS | PASS | PASS | pass | Judge: Solid justification for funding the superior variant within scope constraints. |
| case_335 | PASS | PASS | PASS | PASS | pass | Judge: Correctly identifies capacity limits and leaves budget unallocated when no further eligible spend is possible. |
| case_336 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded, uses the specified reference extract, and correctly excludes ineligible scopes. |
| case_337 | PASS | PASS | PASS | PASS | pass | Judge: Clear A/B test analysis with specific creative recommendations and sound rationale for the allocation. |
| case_339 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively addresses the client's net value objective and provides a clear decision rule for future spend. |
| case_340 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, addresses the verification guardrail, and provides a clear rationale for the chosen ad variant. |
| case_342 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-structured, correctly identifies the most efficient scope, and adheres to the secondary guardrail. |
| case_343 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly calculates net value and justifies the selection of ad_82 over the control variant. |
| case_346 | PASS | PASS | PASS | PASS | pass | Judge: The plan is sound, correctly reconciling contribution margins and return rates to justify the allocation. |
| case_347 | PASS | PASS | PASS | PASS | pass | Judge: Excellent use of A/B test data to justify specific creative changes and budget allocation. |
| case_348 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly validates the 11-outcome threshold and justifies the allocation based on performance metrics. |
| case_349 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly filters variants based on the secondary audience audit threshold and provides a clear rationale. |
| case_350 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies the best performer while acknowledging the lack of data for the reference extract. |
| case_351 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for allocation based on efficiency and secondary metric compliance. |
| case_352 | PASS | PASS | PASS | PASS | pass | Judge: Properly handles rollout caps and reserves budget for testing while excluding non-compliant variants. |
| case_353 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation based on capacity and performance, with a clear rationale for unallocated funds. |
| case_354 | PASS | PASS | PASS | PASS | pass | Judge: Well-grounded plan that respects secondary guardrails and provides specific creative recommendations. |
| case_355 | PASS | PASS | PASS | PASS | pass | Judge: Excellent reconstruction of the A/B test results and clear justification for the winning variant. |
| case_358 | PASS | PASS | PASS | PASS | pass | Judge: Correctly disqualifies the underperforming variant based on the mandatory secondary quality floor. |
| case_359 | PASS | PASS | PASS | PASS | pass | Judge: Creative recommendation is specific and well-linked to the peer ad inspiration. |
| case_360 | PASS | PASS | PASS | PASS | pass | Judge: Correctly prioritizes the compliant variant over the more efficient but non-compliant one. |
| case_361 | PASS | PASS | PASS | PASS | pass | Judge: Solid plan that adheres to all constraints and provides a clear decision rule for future tests. |
| case_362 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided data and adheres to all constraints. |
| case_364 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for allocation based on performance and secondary guardrails. |
| case_365 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation strategy that respects budget caps and secondary performance metrics. |
| case_366 | PASS | PASS | PASS | PASS | pass | Judge: Correctly identifies pending status and provides a sound conditional test plan. |
| case_367 | PASS | PASS | PASS | PASS | pass | Judge: Appropriate handling of budget constraints and local capacity limitations. |
| case_370 | PASS | PASS | PASS | PASS | pass | Judge: Well-reasoned allocation and test proposal based on inventory and performance constraints. |
| case_371 | PASS | PASS | PASS | PASS | pass | Judge: Strong creative recommendation derived from peer performance and clear decision rules. |
| case_372 | PASS | PASS | PASS | PASS | pass | Judge: Solid plan with specific creative recommendations and a clear A/B test framework. |
| case_374 | PASS | PASS | PASS | PASS | pass | Judge: Correctly excludes underperforming variants and proposes a relevant test for the remaining budget. |
| case_375 | PASS | PASS | PASS | PASS | pass | Judge: Accurate budget management and clear, actionable test criteria provided. |
| case_376 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded, uses specific timestamps, and clearly defines the decision rule for the follow-up test. |
| case_377 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses peer creative as inspiration and maintains strict adherence to the secondary guardrail. |
| case_378 | PASS | PASS | PASS | PASS | pass | Judge: The analysis of the A/B test is balanced and the rationale for the allocation is clearly supported by the data. |
| case_379 | PASS | PASS | PASS | PASS | pass | Judge: The plan is data-driven, referencing specific segment metrics to justify the proposed creative change. |
| case_380 | PASS | PASS | PASS | PASS | repaired | Judge: The decision to exclude the failing variant based on the secondary guardrail is correct and well-explained. |
| case_382 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes the secondary guardrail over lower costs, demonstrating strong adherence to constraints. |
| case_383 | PASS | PASS | PASS | PASS | pass | Judge: The allocation respects the shared cap and provides a clear, actionable path for future creative testing. |
| case_384 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-structured, referencing specific peer creative and maintaining compliance with the return rate guardrail. |
| case_385 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies and explains the unallocated budget due to capacity constraints. |
| case_386 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is logical, respects the shared cap, and provides a clear decision rule for the proposed test. |
| case_387 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided constraints and effectively justifies the allocation based on performance and guardrails. |
| case_388 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies the winning variant and proposes a logical, specific follow-up test. |
| case_389 | PASS | PASS | PASS | PASS | pass | Judge: The rationale clearly explains the exclusion of the lower-cost ad due to the secondary guardrail violation. |
| case_390 | PASS | PASS | PASS | PASS | pass | Judge: The plan appropriately handles the unallocated budget by requiring a minimum outcome threshold before further investment. |
| case_391 | PASS | PASS | PASS | PASS | pass | Judge: The plan provides a clear, data-backed recommendation and a well-defined decision rule for future testing. |
| case_392 | PASS | PASS | PASS | PASS | pass | Judge: The plan respects the shared cap constraints and provides a clear path for testing the new creative variant. |
| case_393 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses A/B test results to justify the allocation and suggests a logical next step for optimization. |
| case_394 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-structured, citing specific metrics and providing a clear decision rule for the proposed test. |
| case_395 | PASS | PASS | PASS | PASS | pass | Judge: The rationale correctly prioritizes the secondary guardrail compliance over raw cost efficiency. |
| case_396 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly manages budget caps and explains the unallocated portion based on regional spending limits. |
| case_397 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies the winning variant and adheres to all guardrails and constraints. |
| case_398 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is well-justified based on performance metrics and secondary guardrail compliance. |
| case_399 | PASS | PASS | PASS | PASS | pass | Judge: Correctly handles the pending secondary report by prioritizing the compliant control ad. |
| case_400 | PASS | PASS | PASS | PASS | pass | Judge: The plan is grounded in performance data and respects the budget constraints. |
| case_401 | PASS | PASS | PASS | PASS | pass | Judge: The allocation correctly reflects the updated shared spend cap and proposes a logical test. |
| case_402 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly excludes the non-compliant variant and handles the unallocated budget appropriately. |
| case_404 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-structured, compliant with guardrails, and addresses the creative question. |
| case_406 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles pending settlement dates by leaving budget unallocated. |
| case_407 | PASS | PASS | PASS | PASS | pass | Judge: The plan adheres to placement guidelines and proposes a relevant test for late shoppers. |
| case_408 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly disqualifies the non-compliant variant and allocates the full budget to the winner. |
| case_409 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided A/B test data and adheres to all constraints. |
| case_411 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale and effective use of A/B test results to justify the creative recommendation. |
| case_412 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies the winning variant and justifies the allocation based on performance metrics. |
| case_413 | PASS | PASS | PASS | PASS | repaired | Judge: Solid plan that respects the secondary rule and provides a clear path for future testing. |
| case_414 | PASS | PASS | PASS | PASS | pass | Judge: Properly handles rollout caps and reserves budget for testing as requested. |
| case_415 | PASS | PASS | PASS | PASS | pass | Judge: The plan is data-driven and fully compliant with the secondary guardrail. |
| case_416 | PASS | PASS | PASS | PASS | pass | Judge: Correctly manages the budget across two scopes while adhering to the secondary misrouting limit. |
| case_417 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is logical and the rationale clearly explains the choice of ad_24. |
| case_418 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively balances the budget across two scopes while meeting all performance and outcome thresholds. |
| case_419 | WARN | PASS | WARN | PASS | pass | Judge: The plan is sound, but the comparisons_json array is empty despite the prompt asking for a comparison. |
| case_421 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes the proven variant while adhering to all secondary guardrails and budget constraints. |
| case_422 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is well-justified by performance data and strictly follows the secondary guardrail requirements. |
| case_423 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies and respects the hard spending caps, resulting in a logical unallocated budget. |
| case_424 | PASS | PASS | PASS | PASS | pass | Judge: The analysis of the A/B test is sound, and the recommendation for scaling the winning variant is well-supported. |
| case_425 | PASS | PASS | PASS | PASS | pass | Judge: The rationale clearly links performance metrics to the allocation decision while respecting the secondary guardrail. |
| case_426 | PASS | PASS | PASS | PASS | pass | Judge: The plan appropriately handles regional constraints and proposes a logical test for the creative timing. |
| case_427 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively leverages A/B test results to justify the full allocation to the high-performing variant. |
| case_429 | PASS | PASS | PASS | PASS | pass | Judge: The decision to withhold budget is correct given that neither variant met the mandatory secondary guardrail. |
| case_430 | PASS | PASS | PASS | PASS | pass | Judge: The allocation strategy is well-reasoned, balancing performance with regional capacity and secondary guardrails. |
| case_431 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly excludes the underperforming variant based on the secondary audience share guardrail. |
| case_432 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies that pending data prevents immediate changes and proposes a logical contingent test. |
| case_433 | PASS | PASS | PASS | PASS | pass | Judge: The plan adheres to the budget and secondary guardrails while proposing a clear, actionable test. |
| case_434 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is data-driven, prioritizing the most efficient scope while respecting eligibility constraints. |
| case_435 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses A/B test findings to justify the allocation and proposes a specific, timestamp-based creative optimization. |
| case_436 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies capacity limits and proposes a logical creative test based on performance benchmarks. |
| case_437 | WARN | WARN | PASS | WARN | pass | Judge: Proceeding with a creative edit before the secondary metric settles is risky, even if primary performance is strong. |
| case_438 | PASS | PASS | PASS | PASS | pass | Judge: The plan clearly links the creative changes to the observed performance improvement in the A/B test. |
| case_440 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles fixed booking blocks and adheres to the secondary guardrail. |
| case_441 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is well-justified by performance data, and the unallocated budget is handled appropriately. |
| case_442 | FAIL | FAIL | WARN | FAIL | pass | Judge: The plan ignores the secondary guardrail (10% uninstall rate) for ad_13, which is explicitly stated to have a 15% rate. |
| case_443 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in performance data and adheres to all constraints. |
| case_444 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation based on performance and secondary guardrails. |
| case_446 | PASS | PASS | PASS | PASS | pass | Judge: Correctly balances rollout funding with a specific, testable hypothesis. |
| case_447 | PASS | PASS | PASS | PASS | repaired | Judge: Clear rationale for prioritizing the most efficient creative. |
| case_448 | PASS | PASS | PASS | PASS | repaired | Judge: Sound decision-making based on performance metrics and guardrails. |
| case_449 | PASS | PASS | PASS | PASS | pass | Judge: Effectively uses completed test results to inform current and future strategy. |
| case_450 | PASS | PASS | PASS | PASS | repaired | Judge: Strong alignment between creative recommendations and performance data. |
| case_451 | PASS | PASS | PASS | PASS | pass | Judge: Appropriate focus on meeting specific creative requirements and delivery constraints. |
| case_452 | PASS | PASS | PASS | PASS | pass | Judge: Well-reasoned approach to addressing location-specific errors through creative updates. |
| case_453 | PASS | PASS | PASS | PASS | pass | Judge: Correctly excludes non-compliant creatives based on the secondary guardrail. |
| case_454 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided A/B test data and adheres to all constraints. |
| case_455 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for language strategy and adherence to secondary guardrails. |
| case_456 | PASS | PASS | PASS | PASS | pass | Judge: Strong use of performance data to justify allocation and future testing. |
| case_457 | PASS | PASS | PASS | PASS | pass | Judge: Correctly identifies the need for creative cropping to meet compliance requirements. |
| case_458 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation based on net value performance and secondary guardrail compliance. |
| case_459 | PASS | PASS | PASS | PASS | pass | Judge: Correctly identifies that the proposed test is not feasible within the given timeline. |
| case_460 | PASS | PASS | PASS | PASS | pass | Judge: Sound allocation strategy based on available capacity and secondary metric compliance. |
| case_461 | PASS | PASS | PASS | PASS | pass | Judge: Prioritizes long-term sustainability by selecting the variant with a safer uninstall rate. |
| case_462 | PASS | PASS | PASS | PASS | pass | Judge: Appropriate handling of unallocated budget due to capacity constraints. |
| case_463 | PASS | PASS | PASS | PASS | pass | Judge: Effective multi-scope allocation based on regional performance and capacity. |
| case_464 | PASS | PASS | PASS | PASS | repaired | Judge: The plan is well-grounded in the provided data and adheres to all constraints. |
| case_465 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly excludes the failing variant and proposes a logical test to address the high invalid rate. |
| case_466 | PASS | PASS | PASS | PASS | pass | Judge: The allocation is strictly limited to the only eligible variant meeting the secondary guardrail. |
| case_467 | PASS | PASS | PASS | PASS | pass | Judge: The plan balances the budget across eligible scopes and provides a clear, actionable test. |
| case_468 | PASS | PASS | PASS | PASS | pass | Judge: The rationale clearly explains the prioritization of the highest-performing scope within budget constraints. |
| case_469 | PASS | PASS | PASS | PASS | repaired | Judge: The plan effectively uses the reference report to justify the allocation and future testing strategy. |
| case_470 | PASS | PASS | PASS | PASS | repaired | Judge: The decision to leave the budget unallocated is correct given the negative ROI projections. |
| case_471 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies that the proposed edit is already implemented and validated by the A/B test. |
| case_472 | PASS | PASS | PASS | PASS | repaired | Judge: The plan appropriately handles the budget limits of the scopes and justifies the focus on the holiday theme. |
| case_473 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies capacity constraints and allocates the remaining budget to a relevant optimization test. |
| case_474 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the A/B test results and correctly adheres to the secondary guardrail. |
| case_477 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the indivisible block constraint and justifies the unallocated budget. |
| case_479 | PASS | PASS | PASS | PASS | pass | Judge: The plan is data-driven, respects the secondary metric, and provides a clear rationale for the allocation. |
| case_480 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively balances budget across scopes while respecting the individual ad spend caps. |
| case_481 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes the primary objective while acknowledging the secondary metric constraint. |
| case_482 | PASS | PASS | PASS | PASS | pass | Judge: The plan appropriately handles the zero-outcome variant and justifies the unallocated budget. |
| case_483 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, uses the provided reference data, and adheres to the secondary guardrail. |
| case_484 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-structured and clearly defines the next steps for creative testing. |
| case_485 | PASS | PASS | PASS | PASS | pass | Judge: The plan is sound, utilizing the reference extract to justify the allocation and future testing. |
| case_486 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly interprets the A/B test findings and applies them to the allocation. |
| case_487 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the outcome threshold and pending data constraints. |
| case_488 | PASS | PASS | PASS | PASS | pass | Judge: Clear allocation based on capacity and performance metrics. |
| case_490 | PASS | PASS | PASS | PASS | pass | Judge: Logical exclusion of non-compliant ads and transparent handling of budget constraints for testing. |
| case_491 | PASS | PASS | PASS | PASS | pass | Judge: Well-justified allocation based on efficiency and secondary guardrails. |
| case_492 | PASS | PASS | PASS | PASS | pass | Judge: Correctly identifies capacity limits and adheres to return rate guardrails. |
| case_494 | PASS | PASS | PASS | PASS | pass | Judge: Strong use of peer benchmarks to inform creative testing strategy. |
| case_495 | PASS | PASS | PASS | PASS | pass | Judge: Adheres to scope caps and provides a clear path for future testing. |
| case_497 | PASS | PASS | PASS | PASS | pass | Judge: Prioritizes cost-efficiency while maintaining strict verification failure limits. |
| case_498 | PASS | PASS | PASS | PASS | pass | Judge: Correctly holds back budget for unproven options pending outcome verification. |
| case_499 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation based on performance and secondary metric compliance. |
| case_500 | PASS | PASS | PASS | PASS | pass | Judge: Plan correctly identifies budget constraints and proposes a logical test for future cycles. |
| case_501 | PASS | PASS | PASS | PASS | pass | Judge: Clear attribution of performance improvement to specific creative edits with valid A/B test data. |
| case_502 | PASS | PASS | PASS | PASS | repaired | Judge: Rationale is sound, though the comparison proposal is slightly generic; it remains actionable. |
| case_503 | PASS | PASS | PASS | PASS | pass | Judge: Strong use of A/B test findings to justify allocation and future testing strategy. |
| case_505 | PASS | PASS | PASS | PASS | pass | Judge: Correctly handles capacity constraints and provides a specific, actionable creative recommendation. |
| case_507 | PASS | PASS | PASS | PASS | pass | Judge: Well-reasoned allocation based on performance metrics and secondary guardrails. |
| case_510 | PASS | PASS | PASS | PASS | repaired | Judge: Logical selection of the only eligible creative meeting the secondary failure rate threshold. |
| case_512 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for unallocated budget due to capacity limits and strong performance justification. |
| case_513 | PASS | PASS | PASS | PASS | repaired | Judge: Correctly excludes non-compliant creative and focuses budget on the only eligible variant. |
| case_514 | PASS | PASS | PASS | PASS | pass | Judge: Transparent handling of capacity constraints and clear rationale for unallocated funds. |
| case_515 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly respects the new $150 shared cap and provides a clear, actionable A/B test proposal. |
| case_516 | PASS | PASS | PASS | PASS | pass | Judge: The plan adheres to placement requirements and provides a logical rationale for the creative recommendation. |
| case_517 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in performance data and provides a clear decision rule for future budget shifts. |
| case_518 | PASS | PASS | PASS | PASS | repaired | Judge: The plan correctly identifies the higher net value option and provides a specific, time-stamped creative recommendation. |
| case_519 | PASS | PASS | PASS | PASS | pass | Judge: The plan is data-driven and provides a clear, logical path for future testing of industry-specific messaging. |
| case_520 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly handles the indivisible block constraint and explains the unallocated budget logically. |
| case_521 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively balances cost efficiency with the secondary guardrail and proposes a clear CTA test. |
| case_522 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly applies the 8-outcome threshold rule and maintains a conservative, evidence-based allocation. |
| case_523 | FAIL | FAIL | WARN | FAIL | pass | Judge: The plan ignores the updated $105 shared cap effective 2026-11-16, allocating $120 instead. |
| case_525 | PASS | PASS | PASS | PASS | pass | Judge: The plan follows the specific instruction regarding ad_107's zero-outcome status and provides a clear path for testing. |
| case_526 | WARN | PASS | WARN | PASS | pass | question mentions testing but creative_recommendations_json is empty / Judge: The plan is well-grounded, respects constraints, and provides a clear rationale for the allocation and unallocated budget. |
| case_528 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively uses A/B test results to justify the allocation and provides specific creative recommendations. |
| case_529 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, adheres to the secondary rule, and provides a clear path for future testing. |
| case_531 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-supported by test data and provides a clear, actionable recommendation for future creative. |
| case_532 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly prioritizes net value and provides a specific, evidence-based creative recommendation. |
| case_533 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-reasoned, respects the secondary guardrail, and provides specific creative feedback. |
| case_534 | PASS | PASS | PASS | PASS | pass | Judge: The plan is grounded in performance data and provides a clear rationale for the allocation. |
| case_535 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-supported by performance metrics and adheres to the outcome threshold requirement. |
| case_536 | PASS | PASS | PASS | PASS | pass | Judge: The plan uses specific video segment data to justify creative recommendations and follows a clear decision rule. |
| case_537 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, respects the secondary guardrail, and provides a clear rationale for the allocation. |
| case_538 | PASS | PASS | PASS | PASS | repaired | Judge: The plan is well-grounded in the provided data and adheres to all constraints. |
| case_539 | PASS | PASS | PASS | PASS | pass | Judge: Clear attribution of performance improvement to a specific creative edit. |
| case_541 | PASS | PASS | PASS | PASS | pass | Judge: The experiment reconstruction and proposed test logic are sound and well-defined. |
| case_542 | PASS | PASS | PASS | PASS | repaired | Judge: Correctly identified the only eligible creative that satisfies the strict secondary guardrail. |
| case_543 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation based on efficiency and secondary metric compliance. |
| case_544 | PASS | PASS | PASS | PASS | pass | Judge: The plan is coherent and respects the return rate guardrail. |
| case_545 | PASS | PASS | PASS | PASS | pass | Judge: Properly handled the client's requirement for a minimum outcome threshold before funding. |
| case_546 | PASS | PASS | PASS | PASS | pass | Judge: Appropriate allocation strategy given the performance data and delivery constraints. |
| case_547 | PASS | PASS | PASS | PASS | pass | Judge: Strong rationale linking net value performance to the allocation strategy. |
| case_548 | PASS | PASS | PASS | PASS | pass | Judge: The proposed test clearly addresses the discrepancy between project creation and verification. |
| case_550 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the A/B test results and correctly identifies the optimal variant for the objective. |
| case_551 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly identified the only eligible creative and proposed a logical test for future optimization. |
| case_552 | PASS | PASS | PASS | PASS | pass | Judge: The allocation logic is sound, and the unallocated budget is justified by capacity constraints. |
| case_553 | PASS | PASS | PASS | PASS | pass | Judge: The rationale clearly links performance metrics to the allocation decision while respecting guardrails. |
| case_554 | PASS | PASS | PASS | PASS | pass | Judge: The plan is data-driven and provides a specific, actionable creative recommendation. |
| case_555 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly applied the 10-outcome threshold rule to prevent funding unproven creative. |
| case_556 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively balances budget across scopes while acknowledging capacity limits. |
| case_557 | PASS | PASS | PASS | PASS | pass | Judge: The rationale clearly explains why budget remains unallocated due to operational stock constraints. |
| case_559 | PASS | PASS | PASS | PASS | repaired | Judge: The agent correctly adhered to the outcome threshold and delivery limits. |
| case_561 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly prioritized the confirmed secondary metric over the unverified performance of the new variant. |
| case_562 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded, uses specific creative references, and adheres to the secondary guardrail. |
| case_565 | PASS | PASS | PASS | PASS | pass | Judge: Clear reconstruction of A/B test results and logical allocation based on performance metrics. |
| case_567 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical and respects the secondary guardrail while providing a clear decision rule. |
| case_568 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively balances outcome maximization with the secondary fulfillment guardrail. |
| case_569 | PASS | PASS | PASS | PASS | pass | Judge: Rationale correctly prioritizes the secondary guardrail over higher potential contribution to ensure compliance. |
| case_570 | PASS | PASS | PASS | PASS | repaired | Judge: Creative recommendation is specific and grounded in existing performance data. |
| case_571 | PASS | PASS | PASS | PASS | pass | Judge: Appropriate handling of unallocated budget for testing and clear rationale for excluding non-performing assets. |
| case_572 | PASS | PASS | PASS | PASS | pass | Judge: The plan directly addresses the placement review requirements with specific creative changes. |
| case_573 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-structured and uses the provided reference extract effectively. |
| case_574 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, uses specific creative references, and adheres to the secondary guardrail. |
| case_575 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in performance data and respects all constraints. |
| case_576 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for allocation and handling of unallocated budget based on capacity. |
| case_577 | PASS | PASS | PASS | PASS | pass | Judge: Correctly filtered out the non-compliant creative and allocated the full budget. |
| case_578 | PASS | PASS | PASS | PASS | pass | Judge: Appropriate use of unallocated budget as a testing reserve for the underperforming creative. |
| case_579 | PASS | PASS | PASS | PASS | pass | Judge: Thorough analysis of the completed test and clear proposal for the next iteration. |
| case_580 | PASS | PASS | PASS | PASS | pass | Judge: Strict adherence to the secondary metric guardrail when selecting the creative. |
| case_581 | PASS | PASS | PASS | PASS | pass | Judge: Specific creative recommendation aligned with the campaign's shop-ability objective. |
| case_582 | WARN | PASS | WARN | PASS | pass | Judge: Creative recommendations are missing despite the prompt asking for them. |
| case_584 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation strategy based on market capacity and performance. |
| case_585 | PASS | PASS | PASS | PASS | pass | Judge: Well-structured plan with clear performance-based rationale. |
| case_586 | WARN | PASS | WARN | PASS | pass | question mentions testing but creative_recommendations_json is empty / Judge: The agent correctly identified the indivisible block constraint and prioritized the eligible variant within the budget. |
| case_587 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided report and follows the objective of cost-per-outcome optimization. |
| case_588 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly analyzed the completed test and respected the budget constraints for the proposed follow-up. |
| case_589 | PASS | PASS | PASS | PASS | pass | Judge: The rationale is coherent and the creative recommendation is specific and actionable. |
| case_590 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly prioritized efficiency while adhering to the secondary failure rate guardrail. |
| case_591 | PASS | PASS | PASS | PASS | pass | Judge: The allocation logic is sound, and the agent correctly identified the performance leader across multiple scopes. |
| case_592 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly handled the no-show rate guardrail and allocated the remaining budget to a valid A/B test. |
| case_593 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, well-justified, and adheres to all constraints provided in the brief. |
| case_595 | PASS | PASS | PASS | PASS | pass | Judge: The agent identified the specific creative mismatch and proposed a logical test to address the invalid code rate. |
| case_596 | PASS | PASS | PASS | PASS | pass | Judge: The agent correctly interpreted the A/B test results and proposed a relevant, budget-conscious follow-up test. |
| case_597 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly adheres to the 10-outcome threshold and handles the pending data constraint appropriately. |
| case_598 | PASS | PASS | PASS | PASS | pass | Judge: The plan effectively balances rollout allocations with a well-defined A/B test within budget constraints. |
| case_599 | PASS | PASS | PASS | PASS | pass | Judge: The recommendation is specific and directly addresses the placement approval requirements. |
| case_600 | WARN | PASS | WARN | PASS | pass | question mentions testing but creative_recommendations_json is empty / Judge: The plan correctly identifies eligible scopes and allocates the remaining budget to a valid test. |
| case_601 | PASS | PASS | PASS | PASS | pass | Judge: The creative recommendation is well-cited and the allocation logic is sound. |
| case_602 | PASS | PASS | PASS | PASS | pass | Judge: The plan is grounded in the provided delivery report and follows the secondary rule strictly. |
| case_603 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical and the proposed test clearly defines the variable and decision rule. |
| case_604 | PASS | PASS | PASS | PASS | pass | Judge: The rationale clearly explains the performance discrepancy and justifies the allocation. |
| case_605 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly maximizes budget in eligible markets while proposing a relevant creative test. |
| case_606 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-supported by the reference extract and adheres to the secondary guardrail. |
| case_607 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in the provided reference data and clearly justifies the allocation based on efficiency. |
| case_608 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation based on performance metrics with a clear, actionable creative recommendation. |
| case_609 | PASS | PASS | PASS | PASS | pass | Judge: Properly handles pending data by withholding budget until the outcome threshold is met. |
| case_610 | PASS | PASS | PASS | PASS | pass | Judge: The plan adheres to the placement constraints and provides a logical test for the requested copy change. |
| case_611 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for the allocation and a well-defined path for future testing. |
| case_612 | PASS | PASS | PASS | PASS | pass | Judge: Excellent use of historical A/B test findings to inform the current allocation and future test design. |
| case_613 | PASS | PASS | PASS | PASS | pass | Judge: Strong evidence-based rationale leveraging past test results to justify the current strategy. |
| case_614 | PASS | PASS | PASS | PASS | repaired | Judge: Logical split of budget across variants while maintaining adherence to secondary guardrails. |
| case_617 | PASS | PASS | PASS | PASS | pass | Judge: The plan is sound, focusing on the most efficient variant while proposing a relevant copy test. |
| case_618 | PASS | PASS | PASS | PASS | pass | Judge: Balanced allocation across markets with a clear explanation of why the proposed test is currently separate from spend. |
| case_619 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly identifies that pending data prevents further allocation and respects the outcome threshold. |
| case_620 | PASS | PASS | PASS | PASS | pass | Judge: Clear rationale for allocation based on performance and adherence to secondary guardrails. |
| case_621 | PASS | PASS | PASS | PASS | pass | Judge: Well-reasoned allocation based on performance thresholds and clear decision rules for future testing. |
| case_622 | PASS | PASS | PASS | PASS | pass | Judge: The plan is grounded in performance data and provides a logical path for future optimization. |
| case_624 | PASS | PASS | PASS | PASS | pass | Judge: Strong evidence-based allocation with a clear focus on the secondary return rate guardrail. |
| case_625 | PASS | PASS | PASS | PASS | repaired | Judge: Correctly identifies compliance requirements and handles the budget cap appropriately. |
| case_626 | PASS | PASS | PASS | PASS | pass | Judge: Solid justification for net value optimization while respecting substitution rate limits. |
| case_627 | PASS | PASS | PASS | PASS | pass | Judge: Excellent use of A/B test findings to justify current allocation and future creative edits. |
| case_628 | PASS | PASS | PASS | PASS | pass | Judge: Logical allocation strategy that correctly excludes non-compliant variants and proposes a relevant test. |
| case_629 | PASS | PASS | PASS | PASS | pass | Judge: Appropriate handling of capacity constraints and clear rationale for the proposed CTA test. |
| case_631 | PASS | PASS | PASS | PASS | pass | Judge: The plan correctly excludes the non-compliant variant and handles the pending test appropriately. |
| case_632 | PASS | PASS | PASS | PASS | pass | Judge: Clear attribution of performance gains to the specific creative edit and sound allocation. |
| case_634 | PASS | PASS | PASS | PASS | pass | Judge: The plan is well-grounded in performance data and adheres to the secondary metric guardrail. |
| case_635 | PASS | PASS | PASS | PASS | pass | Judge: Correctly identifies delivery constraints and justifies the unallocated budget based on performance criteria. |
| case_638 | PASS | PASS | PASS | PASS | pass | Judge: Addresses the location accuracy requirement with a specific, actionable creative fix. |
| case_639 | PASS | PASS | PASS | PASS | pass | Judge: Correctly conditions the rollout on fixing the location error in the creative asset. |
| case_640 | PASS | PASS | PASS | PASS | pass | Judge: Strong evidence-based recommendation supported by clear A/B test results. |
| case_641 | PASS | PASS | PASS | PASS | pass | Judge: The plan is logical, data-driven, and respects all constraints. |
| case_642 | PASS | PASS | PASS | PASS | pass | Judge: Correctly calculates the worst-case misrouting rate to ensure compliance with the secondary rule. |
| case_643 | PASS | PASS | PASS | PASS | pass | Judge: Appropriately prioritizes the compliant variant while awaiting audit results for the Spanish variant. |
