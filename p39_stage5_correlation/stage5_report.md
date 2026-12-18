# P39 Stage 5 — Correlation analysis

## Methods

Testing intervals are compared with cases only when Stage 2 exact state/start/end matching succeeded. The x testing-volume measure is average daily sample change; positivity is interval change Positive / change TotalSamples, not average daily positive tests. Case comparison uses the exact same interval. For daily cases, deaths and recoveries, only exact one-day observations are paired. Pearson and Spearman coefficients are reported with pair count, naive iid p-values, Fisher intervals, and Benjamini–Hochberg adjusted values. These p-values/CIs are not reliable under serial autocorrelation; within-state demeaned pooled estimates and state-specific results are included as descriptive checks.

Vaccination lag is exploratory: average daily dose change for an interval is paired with the following 7 calendar days' mean one-day confirmed cases; no same-day or future vaccination information is used. There are 6975 eligible state-interval pairs. This is not causal evidence.

## Pooled results (descriptive)

```text
                                analysis   method  coefficient  p_value_naive_iid    p_value_bh     n
             testing_volume_vs_case_rate  pearson     0.572096      4.940656e-324 9.881313e-324 16066
             testing_volume_vs_case_rate spearman     0.785554      4.940656e-324 4.940656e-324 16066
        interval_positivity_vs_case_rate  pearson     0.072303       1.529524e-07  1.529524e-07  5259
        interval_positivity_vs_case_rate spearman     0.693569      4.940656e-324 4.940656e-324  5259
               daily_deaths_vs_confirmed  pearson     0.670163      4.940656e-324 9.881313e-324 17540
               daily_deaths_vs_confirmed spearman     0.895983      4.940656e-324 4.940656e-324 17540
           daily_recoveries_vs_confirmed  pearson     0.894749      4.940656e-324 9.881313e-324 17540
           daily_recoveries_vs_confirmed spearman     0.952620      4.940656e-324 4.940656e-324 17540
vaccination_doses_vs_subsequent_cases_7d  pearson     0.254851      7.764045e-104 9.705056e-104  6975
vaccination_doses_vs_subsequent_cases_7d spearman     0.591924      4.940656e-324 4.940656e-324  6975
```

P-values are naive iid calculations and should not be read as reliable evidence of significance under temporal autocorrelation. BH adjustment is applied within each analysis-method family; the descriptive cross-sectional tests do not correct serial dependence. Correlation is not causation. More testing may detect more cases without increasing infections.

## Time dependence and limitations

Lag-1 autocorrelation is reported per state in `stage5_temporal_autocorrelation.csv`. Daily counts and testing intervals are temporally dependent and ecologically aggregated. No wave definitions are documented, so results are not labeled by wave. Vaccination coverage and case timing are limited and confounded; lag findings are exploratory only. Special categories, starred labels and ambiguous historical labels are kept separate and excluded from comparable-state correlations. India vaccine aggregate is excluded.
