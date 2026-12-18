# P39 Dashboard — Chart-to-Section Mapping Audit

## Root cause

The chart renderer was a single `chart_gallery()` function using `st.image()` for only the currently selected PNG. It was invoked only in Key Visualisations at the time of inspection; the other analysis sections rendered dataframes but no charts. The gallery also showed one image at a time, so users could see tables on analysis pages and reasonably conclude charts were missing. File existence alone did not prove a chart was displayed.

## Mapping and completeness

The source catalogue has 40 rows, 40 unique filenames, and 7 categories. The mapping assigns each chart one primary analytical section based on its catalogue category, chart type and purpose. All 40 are additionally included once in the full gallery. No PNG files were regenerated or edited.

- **Project Overview**: confirmed_over_time, confirmed_7d_over_time, deaths_over_time, recoveries_over_time
- **State Comparisons**: top10_confirmed, top10_deaths, new_confirmed_small_multiples, new_deaths_small_multiples, state_cfr_common_date, new_confirmed_state_boxplot, new_deaths_state_boxplot, state_testing_intensity, state_interval_positivity, state_cumulative_doses_common_date
- **Dataset Overview**: total_testing_volume_over_time, average_daily_testing_rate, testing_positivity_full_range, testing_positivity_in_range, interval_positivity_over_time, cumulative_vaccination_doses, india_first_vs_second_dose, vaccination_interval_changes
- **Correlation Analysis**: testing_volume_vs_case_rate_scatter, interval_positivity_vs_case_rate_scatter, vaccination_vs_following_cases, correlation_heatmap, testing_volume_case_rate, positivity_case_rate, daily_cases_deaths, daily_cases_recoveries, state_correlation_comparison
- **Distribution Analysis**: daily_confirmed_histogram, daily_deaths_histogram, daily_recoveries_histogram, testing_volume_histogram, boxplot_new_confirmed, boxplot_new_deaths, boxplot_change_total_samples, boxplot_interval_positivity_pct
- **Statistical Analysis**: early_growth_fits_small_multiples

Data Cleaning has no Stage 6 chart created specifically for its cleaning decisions; Conclusion uses existing textual summary only. No chart was invented for these sections. Key Findings uses selected supporting visualizations; the complete gallery is separate.

## Title and categorisation notes

The Stage 6 catalogue has no title field. `actual_chart_title` values in the mapping use filename-derived readable labels; the original PNG titles remain embedded in and displayed with each image. This is a source metadata limitation, not a modified chart. Seven original categories are preserved from the catalogue.

## Validation status

- Python source compiles successfully.
- Mapping has 40 rows and 40 unique chart paths; all 40 catalogue filenames are represented exactly once.
- All 7 catalogue categories are represented.
- Automated file/image audit previously found 0 missing and 0 corrupt PNGs.
- A full Streamlit AppTest that renders every gallery image did not complete within the available test run and was stopped. Therefore full in-browser rendering of all 40 and navigation through every section are **not verified**. Do not treat this as a complete visual runtime pass.
