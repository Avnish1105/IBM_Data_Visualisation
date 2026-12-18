# P39 Stage 6 — Final data visualisation

Created 40 charts across seven catalogue categories. All charts are 300-DPI PNGs. Charts use Stage 1–5 outputs; no earlier analysis was recreated. The catalogue records data sources, variables, observations, units, filters and limitations.

## Groups and interpretation

- **Overall trends:** daily one-day case, death and recovery changes use comparable state/UT rows. The national confirmed-case seven-day average is calculated after summing eligible state/UT daily counts by date; a value is shown only when all seven consecutive daily totals are valid. Special and historically ambiguous labels are excluded from comparable totals.
- **State comparisons:** top-ten cumulative case/death totals and CFR use the latest common date (11 Aug 2021). The testing intensity and interval positivity rankings use the shared interval-end window 06 May 2020–08 Aug 2020 and 34 eligible state/UTs. All 34 eligible state/UTs are plotted. The ambiguous DNH/DD label and 1 state without valid positivity (Lakshadweep) are excluded from those rankings. Counts are not population-adjusted.
- **Testing:** cumulative total samples are snapshots summed across states; average daily testing rates use changes divided by elapsed days. Positivity is change Positive / change TotalSamples per interval, not daily positivity. The 0–100% histogram excludes 8 out-of-range observations from that view only; the full-range chart and source retain them.
- **Vaccination:** the India aggregate remains separate from state/UT rows. The state comparison uses the latest common date (09 Aug 2021); values are doses, not population coverage. Negative revisions remain shown. The following-seven-day association is exploratory and not causal.
- **Distributions:** case histograms and boxplots show 17,540 comparable state/UT observations per measure; 521 special/ambiguous observations are omitted from these comparable charts and remain in Stage 2 source data. Statistical extremes and negative revisions are retained.
- **Correlation:** testing/case scatter charts use the exact Stage 5 eligible state and interval rows. Titles show Stage 5 coefficients and the same sample size as the plotted points. The heatmap reports pairwise sample sizes. Temporal dependence limits nominal inference; correlation does not establish causation.
- **Early growth:** 35 exploratory models are shown; 26 have R² below 0.5 and 9 have nonpositive estimated growth. These are not wave definitions.

## Wave limitation

No previous stage documents defensible wave boundaries. Charts do not label periods as official waves. Peaks remain descriptive; no wave dates were invented.

## Validation and rerun

The rolling calculation now has 553 valid seven-day windows and zero mismatches against an independent aggregate-then-roll calculation. On 28 July 2021 it is 37,154.6 cases/day. The previous state-rollup method differed on 71 of those strict valid windows. Reproducing the old default-sum treatment gives 554 windows and 72 mismatches; the old chart also showed zero for 7 early all-missing windows. After correction, undefined windows are missing and zero invalid windows are plotted as zero.

Quality checks assert row counts and hashes, rolling calculations and missing windows, Stage 5 correlation sample sizes and coefficients, the common testing comparison period, state exclusions, comparable-distribution counts, catalogue counts, image integrity, and preservation of earlier files. This targeted run regenerated only the 13 affected charts; the other 27 charts were hash-checked and left unchanged. Running `stage6_visualisation.py --targeted` regenerates only those 13 charts but updates the catalogue, report, quality checks and manifest. A normal run overwrites all generated Stage 6 outputs. The manifest records hashes and sizes for inputs and outputs, and does not hash itself.
