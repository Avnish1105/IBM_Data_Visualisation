# Stage 3 input inspection

Inputs were read directly from Stage 1 and Stage 2; all prior-stage files were treated as read-only.

| Dataset | Rows | Columns | Date coverage | Labels |
|---|---:|---:|---|---:|
| cases | 18110 | 20 | 2020-01-30 to 2021-08-11 | 43 |
| testing | 16335 | 16 | 2020-04-01 to 2021-08-10 | 36 |
| vaccination | 7845 | 36 | 2021-01-16 to 2021-08-16 | 37 |

## Columns, types and missingness

### cases

| Column | Type | Missing | Missing % |
|---|---|---:|---:|
| `record_id` | int64 | 0 | 0.00% |
| `date` | str | 0 | 0.00% |
| `time` | str | 0 | 0.00% |
| `state_or_area` | str | 0 | 0.00% |
| `confirmed_indian_national` | float64 | 17664 | 97.54% |
| `confirmed_foreign_national` | float64 | 17664 | 97.54% |
| `cured` | int64 | 0 | 0.00% |
| `deaths` | int64 | 0 | 0.00% |
| `confirmed` | int64 | 0 | 0.00% |
| `date_parsed` | datetime64[us] | 0 | 0.00% |
| `change_confirmed` | float64 | 43 | 0.24% |
| `negative_change_confirmed` | bool | 0 | 0.00% |
| `change_cured` | float64 | 43 | 0.24% |
| `negative_change_cured` | bool | 0 | 0.00% |
| `change_deaths` | float64 | 43 | 0.24% |
| `negative_change_deaths` | bool | 0 | 0.00% |
| `elapsed_days` | float64 | 43 | 0.24% |
| `suspicious_total` | bool | 0 | 0.00% |
| `special_category` | bool | 0 | 0.00% |
| `invalid_date` | bool | 0 | 0.00% |
### testing

| Column | Type | Missing | Missing % |
|---|---|---:|---:|
| `date` | str | 0 | 0.00% |
| `state` | str | 0 | 0.00% |
| `total_samples` | int64 | 0 | 0.00% |
| `negative` | float64 | 9368 | 57.35% |
| `positive` | float64 | 10674 | 65.34% |
| `date_parsed` | str | 0 | 0.00% |
| `change_total_samples` | float64 | 36 | 0.22% |
| `negative_change_total_samples` | bool | 0 | 0.00% |
| `change_negative` | float64 | 9496 | 58.13% |
| `negative_change_negative` | bool | 0 | 0.00% |
| `change_positive` | float64 | 10801 | 66.12% |
| `negative_change_positive` | bool | 0 | 0.00% |
| `elapsed_days` | float64 | 36 | 0.22% |
| `negative_exceeds_total` | bool | 0 | 0.00% |
| `positive_exceeds_total` | bool | 0 | 0.00% |
| `invalid_date` | bool | 0 | 0.00% |
### vaccination

| Column | Type | Missing | Missing % |
|---|---|---:|---:|
| `updated_on` | str | 0 | 0.00% |
| `state` | str | 0 | 0.00% |
| `total_doses_administered` | float64 | 224 | 2.86% |
| `sessions` | float64 | 224 | 2.86% |
| `sites` | float64 | 224 | 2.86% |
| `first_dose_administered` | float64 | 224 | 2.86% |
| `second_dose_administered` | float64 | 224 | 2.86% |
| `male_doses_administered` | float64 | 384 | 4.89% |
| `female_doses_administered` | float64 | 384 | 4.89% |
| `transgender_doses_administered` | float64 | 384 | 4.89% |
| `covaxin_doses_administered` | float64 | 224 | 2.86% |
| `covishield_doses_administered` | float64 | 224 | 2.86% |
| `sputnik_v_doses_administered` | float64 | 4850 | 61.82% |
| `aefi` | float64 | 2407 | 30.68% |
| `18_44_years_doses_administered` | float64 | 6143 | 78.30% |
| `45_60_years_doses_administered` | float64 | 6143 | 78.30% |
| `60plus_years_doses_administered` | float64 | 6143 | 78.30% |
| `18_44_yearsindividuals_vaccinated` | float64 | 4112 | 52.42% |
| `45_60_yearsindividuals_vaccinated` | float64 | 4111 | 52.40% |
| `60plus_yearsindividuals_vaccinated` | float64 | 4111 | 52.40% |
| `maleindividuals_vaccinated` | float64 | 7685 | 97.96% |
| `femaleindividuals_vaccinated` | float64 | 7685 | 97.96% |
| `transgenderindividuals_vaccinated` | float64 | 7685 | 97.96% |
| `total_individuals_vaccinated` | float64 | 1926 | 24.55% |
| `updated_on_parsed` | str | 0 | 0.00% |
| `change_total_doses_administered` | float64 | 262 | 3.34% |
| `negative_change_total_doses_administered` | bool | 0 | 0.00% |
| `change_first_dose_administered` | float64 | 262 | 3.34% |
| `negative_change_first_dose_administered` | bool | 0 | 0.00% |
| `change_second_dose_administered` | float64 | 262 | 3.34% |
| `negative_change_second_dose_administered` | bool | 0 | 0.00% |
| `elapsed_days` | float64 | 37 | 0.47% |
| `all_numeric_missing` | bool | 0 | 0.00% |
| `total_doses_mismatch` | bool | 0 | 0.00% |
| `negative_value` | bool | 0 | 0.00% |
| `invalid_date` | bool | 0 | 0.00% |
### case_daily

| Column | Type | Missing | Missing % |
|---|---|---:|---:|
| `date_parsed` | datetime64[us] | 0 | 0.00% |
| `record_id` | float64 | 42 | 0.23% |
| `date` | str | 42 | 0.23% |
| `time` | str | 42 | 0.23% |
| `state_or_area` | str | 0 | 0.00% |
| `confirmed_indian_national` | float64 | 17706 | 97.54% |
| `confirmed_foreign_national` | float64 | 17706 | 97.54% |
| `cured` | float64 | 42 | 0.23% |
| `deaths` | float64 | 42 | 0.23% |
| `confirmed` | float64 | 42 | 0.23% |
| `change_confirmed` | float64 | 85 | 0.47% |
| `negative_change_confirmed` | object | 42 | 0.23% |
| `change_cured` | float64 | 85 | 0.47% |
| `negative_change_cured` | object | 42 | 0.23% |
| `change_deaths` | float64 | 85 | 0.47% |
| `negative_change_deaths` | object | 42 | 0.23% |
| `elapsed_days` | float64 | 85 | 0.47% |
| `suspicious_total` | object | 42 | 0.23% |
| `special_category` | object | 42 | 0.23% |
| `invalid_date` | object | 42 | 0.23% |
| `is_special_category` | bool | 0 | 0.00% |
| `analysis_included` | bool | 0 | 0.00% |
| `new_confirmed` | float64 | 91 | 0.50% |
| `new_confirmed_interval_total` | float64 | 85 | 0.47% |
| `new_confirmed_revision` | object | 42 | 0.23% |
| `new_confirmed_avg_daily_rate` | float64 | 85 | 0.47% |
| `new_deaths` | float64 | 91 | 0.50% |
| `new_deaths_interval_total` | float64 | 85 | 0.47% |
| `new_deaths_revision` | object | 42 | 0.23% |
| `new_deaths_avg_daily_rate` | float64 | 85 | 0.47% |
| `new_recoveries` | float64 | 91 | 0.50% |
| `new_recoveries_interval_total` | float64 | 85 | 0.47% |
| `new_recoveries_revision` | object | 42 | 0.23% |
| `new_recoveries_avg_daily_rate` | float64 | 85 | 0.47% |
| `new_confirmed_rolling_7d_avg` | float64 | 346 | 1.91% |
| `new_deaths_rolling_7d_avg` | float64 | 346 | 1.91% |
### case_monthly

| Column | Type | Missing | Missing % |
|---|---|---:|---:|
| `state_or_area` | str | 0 | 0.00% |
| `month` | str | 0 | 0.00% |
| `new_confirmed_sum` | float64 | 0 | 0.00% |
| `confirmed_daily_observations` | int64 | 0 | 0.00% |
| `new_deaths_sum` | float64 | 0 | 0.00% |
| `death_daily_observations` | int64 | 0 | 0.00% |
### CFR

| Column | Type | Missing | Missing % |
|---|---|---:|---:|
| `record_id` | int64 | 0 | 0.00% |
| `date` | str | 0 | 0.00% |
| `time` | str | 0 | 0.00% |
| `state_or_area` | str | 0 | 0.00% |
| `confirmed_indian_national` | float64 | 17664 | 97.54% |
| `confirmed_foreign_national` | float64 | 17664 | 97.54% |
| `cured` | int64 | 0 | 0.00% |
| `deaths` | int64 | 0 | 0.00% |
| `confirmed` | int64 | 0 | 0.00% |
| `date_parsed` | str | 0 | 0.00% |
| `change_confirmed` | float64 | 43 | 0.24% |
| `negative_change_confirmed` | bool | 0 | 0.00% |
| `change_cured` | float64 | 43 | 0.24% |
| `negative_change_cured` | bool | 0 | 0.00% |
| `change_deaths` | float64 | 43 | 0.24% |
| `negative_change_deaths` | bool | 0 | 0.00% |
| `elapsed_days` | float64 | 43 | 0.24% |
| `suspicious_total` | bool | 0 | 0.00% |
| `special_category` | bool | 0 | 0.00% |
| `invalid_date` | bool | 0 | 0.00% |
| `is_special_category` | bool | 0 | 0.00% |
| `analysis_included` | bool | 0 | 0.00% |
| `new_confirmed` | float64 | 49 | 0.27% |
| `new_confirmed_interval_total` | float64 | 43 | 0.24% |
| `new_confirmed_revision` | bool | 0 | 0.00% |
| `new_confirmed_avg_daily_rate` | float64 | 43 | 0.24% |
| `new_deaths` | float64 | 49 | 0.27% |
| `new_deaths_interval_total` | float64 | 43 | 0.24% |
| `new_deaths_revision` | bool | 0 | 0.00% |
| `new_deaths_avg_daily_rate` | float64 | 43 | 0.24% |
| `new_recoveries` | float64 | 49 | 0.27% |
| `new_recoveries_interval_total` | float64 | 43 | 0.24% |
| `new_recoveries_revision` | bool | 0 | 0.00% |
| `new_recoveries_avg_daily_rate` | float64 | 43 | 0.24% |
| `cfr_numerator_deaths` | int64 | 0 | 0.00% |
| `cfr_denominator_confirmed` | int64 | 0 | 0.00% |
| `cfr_percent` | float64 | 46 | 0.25% |
| `cfr_interpretable` | bool | 0 | 0.00% |
| `cfr_unusual` | bool | 0 | 0.00% |
### testing_case_intervals

| Column | Type | Missing | Missing % |
|---|---|---:|---:|
| `date` | str | 0 | 0.00% |
| `state` | str | 0 | 0.00% |
| `total_samples` | int64 | 0 | 0.00% |
| `negative` | float64 | 9368 | 57.35% |
| `positive` | float64 | 10674 | 65.34% |
| `date_parsed` | str | 0 | 0.00% |
| `change_total_samples` | float64 | 36 | 0.22% |
| `negative_change_total_samples` | bool | 0 | 0.00% |
| `change_negative` | float64 | 9496 | 58.13% |
| `negative_change_negative` | bool | 0 | 0.00% |
| `change_positive` | float64 | 10801 | 66.12% |
| `negative_change_positive` | bool | 0 | 0.00% |
| `elapsed_days` | float64 | 36 | 0.22% |
| `negative_exceeds_total` | bool | 0 | 0.00% |
| `positive_exceeds_total` | bool | 0 | 0.00% |
| `invalid_date` | bool | 0 | 0.00% |
| `interval_start` | str | 36 | 0.22% |
| `interval_end` | datetime64[us] | 0 | 0.00% |
| `testing_elapsed_days` | float64 | 36 | 0.22% |
| `test_change_total_samples` | float64 | 36 | 0.22% |
| `test_avg_daily_samples` | float64 | 36 | 0.22% |
| `test_avg_daily_positive` | float64 | 10801 | 66.12% |
| `case_confirmed_start` | float64 | 113 | 0.69% |
| `case_confirmed_end` | float64 | 77 | 0.47% |
| `case_change_same_interval` | float64 | 117 | 0.72% |
| `case_avg_daily_confirmed_same_interval` | float64 | 117 | 0.72% |
| `case_interval_match_status` | str | 0 | 0.00% |
| `case_revision_same_interval` | bool | 0 | 0.00% |
| `interval_positivity_pct` | float64 | 10879 | 66.60% |
| `positivity_revision_invalid` | bool | 0 | 0.00% |
| `positivity_missing_input` | bool | 0 | 0.00% |
| `positivity_nonpositive_denominator` | bool | 0 | 0.00% |
| `positivity_outside_0_100` | bool | 0 | 0.00% |
| `positivity_status` | str | 0 | 0.00% |


Numeric summaries exclude identifiers, date encodings, and boolean flags. They cover measurable cumulative case counts, daily case changes and rolling means, testing counts and interval changes, interval positivity, CFR, and vaccine totals, products, age/sex bands, AEFI, sessions and sites.

Case labels retained: Andaman and Nicobar Islands, Andhra Pradesh, Arunachal Pradesh, Assam, Bihar, Bihar****, Chandigarh, Chhattisgarh, Dadra and Nagar Haveli, Dadra and Nagar Haveli and Daman and Diu, Daman & Diu, Delhi, Goa, Gujarat, Haryana, Himachal Pradesh, Jammu and Kashmir, Jharkhand, Karnataka, Kerala, Ladakh, Lakshadweep, Madhya Pradesh, Madhya Pradesh***, Maharashtra, Maharashtra***, Manipur, Meghalaya, Mizoram, Nagaland, Odisha, Puducherry, Punjab, Rajasthan, Sikkim, Tamil Nadu, Telangana, Tripura, Uttar Pradesh, Uttarakhand, West Bengal. Special categories retained but excluded from ordinary state comparisons: Cases being reassigned to states, Unassigned. Starred and historically ambiguous labels are kept distinct and excluded from comparative state boxplots. Vaccination `India` is kept outside state comparisons.

Inputs contain negative revisions; Stage 2 flags were preserved. Testing positivity is defined as interval change in Positive divided by interval change in TotalSamples, times 100. It is calculated only for nonnegative positive change, positive TotalSamples change, and positive elapsed days; invalid revisions/denominators are retained with a status and no positivity value. Values outside 0–100% are calculated and flagged.

No wave definition was available in supplied reports; no wave-period comparison is made. No hypothesis tests, formal inference, correlation, or imputation is performed.
