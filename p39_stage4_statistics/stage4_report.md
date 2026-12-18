# P39 Stage 4 — Statistical analysis

## Scope and period decision

Inspection of the Stage 1–3 dictionaries and reports found no documented COVID-19 wave dates. No wave periods were invented; no wave comparison or period hypothesis test was performed. Exploratory growth fits use an explicit 14-consecutive-positive-day rule and do not define waves. Correlation and regression are deferred as requested.

## Methods and results

Descriptive statistics are reported overall, by comparable state/UT, and by month. Variables retain their meaning as daily counts, rolling means, interval changes, cumulative counts, interval positivity, cumulative CFR, or vaccination totals. Missingness and negative revisions were not imputed or removed.

Sampling draws 1,000 replicates each at n=30 and n=300, simple random without replacement and proportional state-stratified sampling, from valid one-day new-confirmed state-day observations. The sampling units are observations, not patients. State-day observations overlap in time and are dependent; sampling distributions describe finite-population resampling variability, not patient-level uncertainty. Seed: 42039.

Confidence intervals use 1,000 percentile bootstrap resamples over state-level clusters. Estimates describe the mean of jurisdiction summaries (positivity uses each jurisdiction's median); they do not quantify uncertainty for individuals or a temporal process.

No formal hypothesis tests were run because no defensible period grouping exists, and repeated daily observations violate naive independence assumptions. No p-values or significance claims are reported.

Early growth is exploratory: for each state, the first 14 consecutive calendar days with positive, nonmissing one-day new cases are fit with a log-linear model. Model dates, slope, doubling time and R-squared are in `stage4_growth_analysis.csv`; these fits are not evidence of a pandemic wave.

## Limitations

Data are aggregate state-day observations, not individual records. Temporal autocorrelation, reporting changes, revisions, uneven state coverage, missingness and ecological confounding limit inference. Project documentation does not define waves. Regression/correlation and formal wave comparisons are not performed. See outputs for actual sample sizes, intervals and coverage.
