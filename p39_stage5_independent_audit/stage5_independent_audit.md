# P39 Stage 5 â€” Independent Correlation Audit

**Overall verdict: CONDITIONAL PASS.** The Stage 5 script was not run. This audit wrote only the two requested files.

| Audit area | Status | Independent result | Expected | Difference | Severity | Correction necessary |
|---|---|---|---|---|---|---|
| 1. Input/output manifest | PASS | {"files_checked": 27, "mismatches": []} | "15 inputs and 12 outputs match manifest size and SHA-256" | null | Info | No |
| 2â€“4. Five pooled relationships | PASS | {"recalculated_rows": 14, "mismatches": [], "n": {}} | "Pearson/Spearman, p-values, n, Fisher intervals independently reproduce" | null | Info | No |
| 5. All state-level correlations | PASS | {"expected_rows": 350, "output_rows": 350, "mismatches": [], "independently_recomputed_coefficients_p_values_sample_sizes_and_fisher_intervals": true} | "350 state-method rows independently reproduce" | null | Info | No |
| 5. Exact interval keys and missing/unmatched observations | PASS | {"matched": 16218, "unmatched_retained_upstream": 117, "duplicate_matched_keys": 0, "positivity_missing_after_join": 10828} | "Exact state/start/end; no duplicate joins; missing and unmatched retained" | null | High | No |
| 6. Vaccination lag direction and 7-day outcome | PASS | {"reconstructed_pairs": 6975, "output_pairs": 6975, "differences": [], "outcome_start_not_after_vax_end": 0, "negative_revision_pairs": 52} | "Vaccine interval ends before seven following dates; full 7 daily values; no future leakage" | null | Info | No |
| 7. Lag-1 autocorrelation | PASS | {"series_state_rows": 71, "mismatches": [], "median_by_series": {"daily_new_confirmed": 0.9678330782905198, "testing_avg_daily_samples": 0.9120851584365771}} | "Autocorrelation recalculated from sorted observations" | null | Medium | No |
| 8â€“10. Interpretation, wave boundaries, causal claims | PASS | {"autocorrelation_caveat": true, "aggregate_limitation": true, "correlation_not_causation": true, "wave_boundary_caveat": true, "causal_claims_absent": true} | "State limitations; no waves invented; no causal claims" | null | Medium | No |
| 9. P-values and Fisher CIs caveat | PASS | {"report_cautions_naive_p_and_ci": true, "fisher_ci_rows": 14, "minimum_float_floor_rows": 11} | "Nominal inferential metrics clearly cautioned; numerical floor disclosed" | null | Medium | No |
| 11. Automated quality checks | PARTIAL | Counts and metadata are computed, but correlation coefficients, p-values, Fisher intervals, and lag values are not independently asserted in the quality-check file. | Checks validate actual statistical outputs, not only metadata | Validation coverage gap | Medium | Yes |

## Interpretation

- Independently recalculated **14 pooled rows** and **350 state-level rows**; pooled mismatches: 0, state mismatches: 0.
- Matched exact test intervals: 16218; unmatched intervals retained upstream: 117.
- Recreated vaccination lag rows: 6975; future-leakage violations: 0; lag mismatches: [].
- Median lag-1 autocorrelation: {"daily_new_confirmed": 0.9678330782905198, "testing_avg_daily_samples": 0.9120851584365771}.

## Issues

- Automated quality checks record useful counts, but do not independently recompute and assert the correlation coefficients, p-values, Fisher intervals, or the lag calculations. This is a validation-coverage gap; independent audit calculations match the outputs.
- The implementation floors underflowed nominal p-values at the smallest representable float; a floor indicator is included. Those values are not exact p-values. Temporal autocorrelation caveats are documented, so nominal significance should not be interpreted as reliable inference.
- Correlation outputs and report appropriately describe associations, not causal effects; no wave boundaries are invented.

No Stage 1â€“5 project files were modified.
