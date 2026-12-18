# Stage 2 input inspection

Inspected the three Stage 1 CSVs and `p39_stage1_final/data_dictionary.json` directly. All Stage 1 files were read only. Numeric columns containing missing values load as `float64`; label and serialized date columns load as strings; flags load as booleans.

| Input | Shape | Date range / unique dates | State or area labels |
|---|---:|---|---:|
| `cases_cleaned.csv` | 18,110 × 20 | 2020-01-30–2021-08-11 / 560 | 43, including special and starred labels |
| `testing_cleaned.csv` | 16,335 × 16 | 2020-04-01–2021-08-10 / 497 | 36 |
| `vaccination_cleaned.csv` | 7,845 × 36 | 2021-01-16–2021-08-16 / 213 | 37, including `India` |

## Actual columns and types

**Cases (`cases_cleaned.csv`)**

`record_id` int64; `date` str; `time` str; `state_or_area` str; `confirmed_indian_national` float64; `confirmed_foreign_national` float64; `cured` int64; `deaths` int64; `confirmed` int64; `date_parsed` str; `change_confirmed` float64; `negative_change_confirmed` bool; `change_cured` float64; `negative_change_cured` bool; `change_deaths` float64; `negative_change_deaths` bool; `elapsed_days` float64; `suspicious_total` bool; `special_category` bool; `invalid_date` bool.

Missing: 17,664 in each national/foreign count column; 43 in each change column and `elapsed_days`. Existing interval and quality fields are listed above.

**Testing (`testing_cleaned.csv`)**

`date` str; `state` str; `total_samples` int64; `negative` float64; `positive` float64; `date_parsed` str; `change_total_samples` float64; `negative_change_total_samples` bool; `change_negative` float64; `negative_change_negative` bool; `change_positive` float64; `negative_change_positive` bool; `elapsed_days` float64; `negative_exceeds_total` bool; `positive_exceeds_total` bool; `invalid_date` bool.

Missing: `negative` 9,368; `positive` 10,674; `change_total_samples` 36; `change_negative` 9,496; `change_positive` 10,801; `elapsed_days` 36. Existing interval and quality fields are listed above.

**Vaccination (`vaccination_cleaned.csv`)**

`updated_on` str; `state` str; `total_doses_administered` float64; `sessions` float64; `sites` float64; `first_dose_administered` float64; `second_dose_administered` float64; `male_doses_administered` float64; `female_doses_administered` float64; `transgender_doses_administered` float64; `covaxin_doses_administered` float64; `covishield_doses_administered` float64; `sputnik_v_doses_administered` float64; `aefi` float64; `18_44_years_doses_administered` float64; `45_60_years_doses_administered` float64; `60plus_years_doses_administered` float64; `18_44_yearsindividuals_vaccinated` float64; `45_60_yearsindividuals_vaccinated` float64; `60plus_yearsindividuals_vaccinated` float64; `maleindividuals_vaccinated` float64; `femaleindividuals_vaccinated` float64; `transgenderindividuals_vaccinated` float64; `total_individuals_vaccinated` float64; `updated_on_parsed` str; `change_total_doses_administered` float64; `negative_change_total_doses_administered` bool; `change_first_dose_administered` float64; `negative_change_first_dose_administered` bool; `change_second_dose_administered` float64; `negative_change_second_dose_administered` bool; `elapsed_days` float64; `all_numeric_missing` bool; `total_doses_mismatch` bool; `negative_value` bool; `invalid_date` bool.

There are 224 rows where all numeric measures are missing. Other high-missing fields include Sputnik V (4,850), each age-band dose field (6,143), and each sex-based individual count (7,685). Existing interval and quality fields are listed above.

## Rules applied

- Negative revisions remain in interval totals and are flagged; none are zeroed or removed. For multi-day intervals, original change and average daily rate are separate; only one-day changes are labeled daily counts.
- Rolling means require seven consecutive calendar days of observed one-day changes. Missing dates remain missing; revisions remain part of a complete window.
- Monthly sums use exact one-day increments only and include observation-coverage counts. Multi-day totals are not assigned to a calendar day.
- Special categories are retained but excluded from genuine state comparisons. Starred and ambiguous labels remain distinct. `India` remains separate in vaccination reference output.
- Testing-case comparisons require exact state and both exact endpoint dates. No interpolation or future observations are used; unmatched intervals remain with a reason code.
- CFR is cumulative deaths divided by cumulative confirmed cases times 100, where confirmed is positive. Numerator and denominator are retained; this is observed CFR, not infection fatality rate.
