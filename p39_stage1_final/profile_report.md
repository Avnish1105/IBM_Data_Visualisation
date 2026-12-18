# P39 Stage 1 profile report

The script reads the three original CSVs as inputs and writes generated files only inside `p39_stage1_final`. **Rerunning overwrites generated output filenames in this folder.** It does not write to original CSV paths. Missing values are not imputed. Derived interval changes use `change_` names and preserve negative changes. The cases `suspicious_total` flag checks only `Cured > Confirmed` or `Deaths > Confirmed` when Confirmed is present; it is not a comprehensive source-anomaly detector. The manifest hashes source and generated output files but intentionally does not hash itself.

## Cases

Rows: 18110<br>
Columns: 20<br>

| Column | Missing | Missing % |
|---|---:|---:|
| record_id | 0 | 0.0 |
| date | 0 | 0.0 |
| time | 0 | 0.0 |
| state_or_area | 0 | 0.0 |
| confirmed_indian_national | 17664 | 97.5373 |
| confirmed_foreign_national | 17664 | 97.5373 |
| cured | 0 | 0.0 |
| deaths | 0 | 0.0 |
| confirmed | 0 | 0.0 |
| date_parsed | 0 | 0.0 |
| change_confirmed | 43 | 0.2374 |
| negative_change_confirmed | 0 | 0.0 |
| change_cured | 43 | 0.2374 |
| negative_change_cured | 0 | 0.0 |
| change_deaths | 43 | 0.2374 |
| negative_change_deaths | 0 | 0.0 |
| elapsed_days | 43 | 0.2374 |
| suspicious_total | 0 | 0.0 |
| special_category | 0 | 0.0 |
| invalid_date | 0 | 0.0 |

## Vaccination

Rows: 7845<br>
Columns: 36<br>

| Column | Missing | Missing % |
|---|---:|---:|
| updated_on | 0 | 0.0 |
| state | 0 | 0.0 |
| total_doses_administered | 224 | 2.8553 |
| sessions | 224 | 2.8553 |
| sites | 224 | 2.8553 |
| first_dose_administered | 224 | 2.8553 |
| second_dose_administered | 224 | 2.8553 |
| male_doses_administered | 384 | 4.8948 |
| female_doses_administered | 384 | 4.8948 |
| transgender_doses_administered | 384 | 4.8948 |
| covaxin_doses_administered | 224 | 2.8553 |
| covishield_doses_administered | 224 | 2.8553 |
| sputnik_v_doses_administered | 4850 | 61.8228 |
| aefi | 2407 | 30.682 |
| 18_44_years_doses_administered | 6143 | 78.3047 |
| 45_60_years_doses_administered | 6143 | 78.3047 |
| 60plus_years_doses_administered | 6143 | 78.3047 |
| 18_44_yearsindividuals_vaccinated | 4112 | 52.4156 |
| 45_60_yearsindividuals_vaccinated | 4111 | 52.4028 |
| 60plus_yearsindividuals_vaccinated | 4111 | 52.4028 |
| maleindividuals_vaccinated | 7685 | 97.9605 |
| femaleindividuals_vaccinated | 7685 | 97.9605 |
| transgenderindividuals_vaccinated | 7685 | 97.9605 |
| total_individuals_vaccinated | 1926 | 24.5507 |
| updated_on_parsed | 0 | 0.0 |
| change_total_doses_administered | 262 | 3.3397 |
| negative_change_total_doses_administered | 0 | 0.0 |
| change_first_dose_administered | 262 | 3.3397 |
| negative_change_first_dose_administered | 0 | 0.0 |
| change_second_dose_administered | 262 | 3.3397 |
| negative_change_second_dose_administered | 0 | 0.0 |
| elapsed_days | 37 | 0.4716 |
| all_numeric_missing | 0 | 0.0 |
| total_doses_mismatch | 0 | 0.0 |
| negative_value | 0 | 0.0 |
| invalid_date | 0 | 0.0 |
