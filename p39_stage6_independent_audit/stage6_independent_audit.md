# P39 Stage 6 — Independent Visualisation Audit

**Project:** COVID-19 in India: Waves, States and Testing<br>
**Audit:** `p39_stage6_visualisation`<br>
**Method:** Read-only; `stage6_visualisation.py` was not run.

## Verdict: FAIL

The image files and manifest are intact, and several chart groups reproduce correctly. However, a required aggregate rolling-average chart is mathematically wrong, and correlation charts display Stage 5 coefficients/sample sizes against a different plotted population. State testing comparisons also include a historically ambiguous label and mix different date coverage.

## Verification table

| Audit area | Result | Independent finding |
|---|---|---|
| Input row counts and hashes | PASS | Cases 18,110; testing 16,335; vaccination 7,845. All 15 Stage 6 inputs matched manifest sizes and hashes. |
| Output hashes and sizes | PASS | All 44 outputs matched their manifest sizes and SHA-256 hashes. The manifest does not hash itself. |
| Previous stages and original files | PASS | All 82 tracked prior-stage/audit/source hashes matched; all three original CSV hashes matched. |
| Chart catalogue and files | PASS | 40 PNGs, 40 unique catalogue paths, no missing/extra files, no duplicate hashes. All 40 images opened; minimum dimensions 2060 × 1168. |
| Case rankings | PASS | Common date independently reproduced as 11 Aug 2021, with 35 comparable state/UT rows. Top confirmed-case ordering matches source data. |
| Seven-day overall case average | **FAIL** | State-level rolling averages are summed instead of rolling the daily comparable total. Difference on 72 of 553 eligible dates; on 28 Jul 2021 the plotted-source value is 31,682.9 vs 37,154.6 cases/day. All-missing initial windows are converted to zero. |
| State testing and positivity rankings | PARTIAL | Rankings use each state's full, differing date range; the positivity top 25 includes `Dadra and Nagar Haveli and Daman and Diu`, treated as ambiguous in Stage 5. |
| Testing positivity range views | PASS | 5,456 valid values; 5,448 within 0–100%; 8 above 100%. Full-range and readable in-range counts match, with no underlying removal. |
| Vaccination charts | PASS | Latest common state/UT date is 9 Aug 2021; 20 ranked state/UT bars exclude India. India aggregate is shown separately. |
| Correlation charts | **FAIL** | Stage 6 plotted populations are larger than the Stage 5 statistic populations. Testing-volume chart: 16,218 plotted vs 16,066 in Stage 5. Positivity chart: 5,390 plotted vs 5,259 in Stage 5. The coefficient labels and n therefore do not describe the same plotted rows. |
| Pooled case distributions | PARTIAL | Histograms/boxplots include 18,061 rows, including 521 special/ambiguous observations, while the comparable-state population is 17,540. The report says distributions use comparable labels. |
| Early-growth chart | PASS | 35 models × 14 observations = 490; all windows contain positive one-day changes. 26 fits have R² < 0.5 and 9 estimates are nonpositive, as labeled. Calendar dates are not printed on panels. |
| Axes, duplicates and interpretation | PARTIAL | No duplicate images and no invented wave boundaries or causal claims found. The positivity scatter's 2,450% maximum compresses the main point cloud, though all values remain visible. |
| Automated quality checks | PARTIAL | They validate assets, hashes, catalogue coverage and selected counts, but do not test the incorrect rolling aggregation, matching coefficient/sample populations, or category filtering. |

## Specific findings and corrections needed

### High — Overall rolling average is not the rolling average of the total

[stage6_visualisation.py](/C:/Users/ACER/Desktop/IBM%20project/p39_stage6_visualisation/stage6_visualisation.py:33) sums per-state rolling means for `confirmed_7d`. Independently aggregating daily one-day case changes first and then taking a seven-calendar-day rolling mean differs on 72/553 defined dates. On 28 July 2021, the chart input is 31,682.9 versus 37,154.6 cases/day from the aggregate-total calculation. On 30 January 2020, the all-missing state rolling values sum to 0. The report and chart call this a total seven-day average. Calculate the rolling mean after date-level aggregation and keep undefined windows missing.

### High — Correlation coefficients and plotted sample sizes are misaligned

[stage6_visualisation.py](/C:/Users/ACER/Desktop/IBM%20project/p39_stage6_visualisation/stage6_visualisation.py:69) plots all matched intervals; lines 112–117 attach Stage 5 coefficients after dropping rows outside Stage 5's comparable-state population. The 152 `Dadra and Nagar Haveli and Daman and Diu` testing-volume pairs and 131 positivity pairs remain in Stage 6 plots. Thus the displayed Stage 5 coefficient and `n` refer to different observations than the points and fitted line. Independent results on plotted rows were testing volume Pearson 0.57285 / Spearman 0.78903 at n=16,218 versus Stage 5 0.57210 / 0.78555 at n=16,066; positivity Spearman was 0.68425 at n=5,390 versus Stage 5 0.69357 at n=5,259. Apply identical exclusions and derive labels from the plotted rows; add pairwise n to the heatmap.

### Medium — State testing comparisons are not date-comparable

[stage6_visualisation.py](/C:/Users/ACER/Desktop/IBM%20project/p39_stage6_visualisation/stage6_visualisation.py:79) and line 81 rank median values over each state's full interval history. The positivity chart includes the ambiguous combined DNH/ Daman and Diu label. Its records end 20 October 2020 (170 intervals), while Maharashtra extends to 10 August 2021 (488 intervals). Exclude ambiguous categories and define a common period, or show each state's period and describe the rankings as period-specific.

### Medium — Pooled distributions include special and ambiguous case labels

[stage6_visualisation.py](/C:/Users/ACER/Desktop/IBM%20project/p39_stage6_visualisation/stage6_visualisation.py:97) sends the unfiltered case feature table into histograms; lines 100–103 do the same for boxplots. Each case variable has 18,061 numeric values, versus 17,540 comparable-state values. The additional 521 values include 59 `Cases being reassigned to states`, 459 rows under the combined DNH/DD label, plus three one-row categories. [stage6_report.md](/C:/Users/ACER/Desktop/IBM%20project/p39_stage6_visualisation/stage6_report.md:8) says these distributions use comparable labels. Filter these categories or document the all-category population and correct the report.

### Medium — Positivity scatter is difficult to read at full scale

The positivity/case scatter includes all eight values above 100%, with a maximum of 2,450%. This compresses the common 0–100% point cloud. Keep the full-range values, but add a clearly labeled in-range view or inset and annotate the excluded display points.

### Quality-check gap

[stage6_visualisation.py](/C:/Users/ACER/Desktop/IBM%20project/p39_stage6_visualisation/stage6_visualisation.py:140) checks that observation counts are positive and images/hashes pass, but it does not assert formula correctness, common ranking populations, special-label exclusions, or agreement between correlation plot n and Stage 5 n. The validation should calculate and fail on those conditions.

## Verified charts and interpretation

- Case/death rankings use a common 11 Aug 2021 date, exclude special/ambiguous labels, and reproduce the source ordering.
- Positivity histograms correctly retain all 5,456 valid interval values in the full-range figure and use 5,448 in the 0–100% figure; the eight >100% observations are display-filtered only.
- The vaccination state comparison uses the latest exact common date, 9 Aug 2021, excludes India, and shows 20 state/UT bars. India's aggregate is plotted separately.
- The 35 growth panels each match 14 positive one-day observations (490 total); 26/35 have R² < 0.5 and 9/35 have nonpositive growth. The chart states these are not wave definitions.
- No official wave boundaries or unsupported causal claims were found. Axes and units are generally present; inspected figures are readable at full resolution. The growth panels use indices 0–13 without calendar date labels, a minor context limitation.

## Preservation and deliverables

The 82 Stage 1–5, Stage 4/5 audit and original-source entries recorded in the Stage 6 manifest all matched their current hashes. The three original CSVs matched their recorded hashes. Stage 6's script directs generated writes to its own output folder; it was not run during this audit. This audit created only:

- `p39_stage6_independent_audit/stage6_independent_audit.md`
- `p39_stage6_independent_audit/stage6_independent_checks.json`

The Stage 6 charts should be corrected and revalidated before they are relied on for Stage 7 insights.
