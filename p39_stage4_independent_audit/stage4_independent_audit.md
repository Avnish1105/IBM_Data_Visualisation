# P39 Stage 4 â€” Independent Statistical Audit

**Overall verdict: CONDITIONAL PASS**

Audit was read-only for project inputs and Stage 4. The Stage 4 implementation script was not run. The two requested audit files were created in this new folder.

| Check | Result | Independent result | Expected | Severity | Correction necessary |
|---|---|---|---|---|---|
| Manifest hashes and byte sizes | PASS | {"verified": 18, "mismatches": []} | "All manifest inputs/outputs match hashes and byte sizes" | Info | No |
| Core Stage 1 row counts | PASS | {"cases": 18110, "testing": 16335, "vaccination": 7845} | {"cases": 18110, "testing": 16335, "vaccination": 7845} | High | No |
| All descriptive-statistic rows | PASS | {"rows": 901, "independently_recalculated": 901, "mismatches": []} | "901 rows; every reported measure agrees" | Info | No |
| Sampling experiments | PASS | {"rows": 4000, "replicates": "{('proportional_stratified_by_state', 30): 1000, ('proportional_stratified_by_state', 300): 1000, ('simple_random_without_replacement', 30): 1000, ('simple_random_without_replacement', 300): 1000}", "population_n": 17540, "population_mean": 1824.6943557582667, "exact_recalculation_mismatches": 0, "examples": []} | "4 designs Ã— 1,000 replicates; sample sizes 30/300; exact seeded draws reproduce" | Info | No |
| Four cluster-bootstrap confidence intervals | PASS | {"expected_recomputed": [["daily_confirmed", 1754.9898942979457, 1047.273704390254, 2629.1171870208973, 35], ["daily_deaths", 23.121531155918987, 11.365118089652842, 38.51087908258939, 35], ["daily_recoveries", 1710.909652485995, 1037.1032023656273, 2535.948101389594, 35], ["interval_positivity", 4.154256556482719, 3.0044043462559618, 5.454209806287654, 34]], "mismatches": []} | "Identical state cluster estimands, 1,000 resamples, seed 42040" | Info | No |
| Early-growth models | PARTIAL | {"models": 35, "model_mismatches": [], "low_r2_below_0.5": ["Andaman and Nicobar Islands", "Arunachal Pradesh", "Chandigarh", "Delhi", "Goa", "Haryana", "Himachal Pradesh", "Jammu and Kashmir", "Jharkhand", "Karnataka", "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Puducherry", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh"], "nonpositive_growth": ["Andaman and Nicobar Islands", "Goa", "Jammu and Kashmir", "Madhya Pradesh", "Nagaland", "Puducherry", "Punjab", "Tamil Nadu", "Tripura"]} | "First 14 consecutive positive one-day values; NumPy log-linear fit matches" | Info | No |
| Wave periods | PASS | {"period_comparison_file_exists": false, "report_explicitly_says_periods_not_defined": true, "project_reports_document_boundaries": false} | "No invented periods; no wave comparison without documented boundaries" | Info | No |
| Correlation/regression deferral | PASS | {"script_uses_no_corr_call": true, "report_defers": true} | "Correlation/regression deferred" | Info | No |
| Revisions, special labels, missingness and outliers | PASS | {"negative_case_rows": 51, "negative_testing_rows": 52, "india_aggregate_rows": 212, "outlier_removal": 0, "specials": ["Cases being reassigned to states", "Unassigned"]} | "Negative revisions retained; India separate; special/ambiguous categories excluded from state inference; no automatic outlier deletion" | Info | No |
| Automated quality checks | PARTIAL | {"keys": ["input_rows", "input_sha256", "sampling", "confidence_intervals", "wave_periods", "hypothesis_tests", "growth", "outliers_removed", "missing_values_imputed", "zero_division", "regression"], "has_input_hashes": true, "does_not_recompute_CI_or_sample_draws": true, "does_not_check_output_hashes": true} | "Checks should assert actual generated calculations and outputs, not only record counts/limits" | Medium | Yes |
| Audit write boundary | PASS | {"audit outputs requested only": true, "stage files read only": true} | "Only the two requested audit files are written under audit directory" | Info | No |

## Key independent results

- Independently recomputed **901** descriptive-statistic rows; mismatches: **0**.
- Recreated sampling draws for **4,000** records with fixed seed **42039**; sample-mean mismatches: **0**.
- Recreated the four state-cluster bootstrap intervals with **1,000** resamples and seed **42040**; mismatches: **0**.
- Recomputed all **35** early-growth periods and fits; mismatches: **0**. Models with RÂ² < 0.5: Andaman and Nicobar Islands, Arunachal Pradesh, Chandigarh, Delhi, Goa, Haryana, Himachal Pradesh, Jammu and Kashmir, Jharkhand, Karnataka, Kerala, Ladakh, Lakshadweep, Madhya Pradesh, Maharashtra, Meghalaya, Mizoram, Nagaland, Odisha, Puducherry, Rajasthan, Sikkim, Tamil Nadu, Telangana, Tripura, Uttar Pradesh.
- Current Stage 4 output/inputs manifest verification mismatches: **0**.

## Issues and limitations

- `stage4_quality_checks.json` records useful counts and metadata but does not independently recompute every descriptive statistic, sample draw, CI, growth fit, or output hash; this audit recalculated those separately.
- Hypothesis tests were not performed because wave boundaries are undocumented and repeated state-day records are not independent. This is transparent, but means there are no inferential p-values/effect sizes for the central wave-comparison question.
- Confidence intervals estimate the mean of jurisdiction-level summaries, not patient-level uncertainty or time-series process uncertainty.
- Growth fits are exploratory and use a project-defined 14-day selection rule; they do not establish epidemic waves or causal explanations.

## Required corrections

No output calculation mismatch was found in the independently reproduced descriptive statistics, sampling draws, confidence intervals, or growth fits. However, 26 growth fits have R-squared below 0.5 and 9 estimated nonpositive growth, so those fits should not be interpreted as persuasive exponential growth evidence. Improve automated quality checks to recompute and assert those outputs if Stage 4 is to be rerunnable with self-validating checks. No edits were made.

The audit did not alter Stage 1â€“4 files; manifest hashes were checked at audit time.
