# COVID-19 in India: Waves, States and Testing

An MCA data analytics project examining state/UT case reporting, testing intervals, vaccination observations and their descriptive relationships. The project uses three Kaggle CSV datasets and a staged Python workflow, with a Streamlit dashboard for exploration.

## Research question

> How did the waves differ between states, and did testing explain case counts?

The dataset and project reports do not establish official COVID-19 wave boundaries. Accordingly, the analysis describes trends and state differences without assigning official wave periods.

## Objectives

- Profile and clean the case, testing and vaccination datasets while preserving missing values, revisions and special labels.
- Create interval-aware changes and comparable state/date summaries.
- Describe distributions, uncertainty and early growth using documented methods.
- Compare exact matched testing and case intervals and report descriptive correlations with limitations.
- Present existing analysis outputs through a locally runnable dashboard.

## Datasets

Source: [COVID-19 in India — Kaggle](https://www.kaggle.com/datasets/sudalairajkumar/covid19-in-india). The Kaggle record describes the case, testing and vaccination files and reports CC0 (Public Domain) licensing. Confirm the source terms when redistributing.

| Original file | Rows in source project | Columns | Content |
|---|---:|---:|---|
| `covid_19_india.csv` | 18,110 | 9 | State/area-date cumulative confirmed, cured and death observations |
| `StatewiseTestingDetails.csv` | 16,336 | 5 | State-date cumulative testing snapshots and reported positive/negative counts |
| `covid_vaccine_statewise.csv` | 7,845 | 24 | State/India aggregate-date vaccination reports |

Cleaned Stage 1 outputs contain 18,110 case rows, 16,335 testing rows (one confirmed exact duplicate removed), and 7,845 vaccination rows. Raw source CSVs are retained unchanged. The `India` vaccination aggregate remains distinct from state/UT records.

Dataset field notes: [Stage 1 data dictionary](p39_stage1_final/data_dictionary.json) · [Stage 1 profile report](p39_stage1_final/profile_report.md) · [Testing cleaning log](p39_stage1_final/testing_cleaning_log.json)

## Technologies

- Python, Pandas, NumPy and Matplotlib for staged data work and plots.
- Seaborn is used in the legacy `analysis_sections.py` script.
- Streamlit and Pandas power the current dashboard. Dashboard runtime dependencies are listed in [requirements.txt](p39_stage8_dashboard/requirements.txt).

## Workflow

1. Inspect source files and document schema/quality.
2. Clean each dataset with logs and validation checks.
3. Engineer interval-aware features and exact date/state comparisons.
4. Describe distributions, missingness and outliers.
5. Summarize statistics, sampling, cluster-bootstrap intervals and exploratory growth fits.
6. Calculate correlation analyses with temporal-dependence and matching limitations.
7. Create the Stage 6 chart set.
8. Present existing outputs in the Stage 8 Streamlit dashboard.

## Findings reported by the project

- Stage 5 reports a positive pooled association between testing volume and matched-interval average daily case rates (Pearson *r* = 0.572, *n* = 16,066; Spearman ρ = 0.786). It is descriptive and does not establish that testing causes infections.
- Interval positivity versus matched-interval case rate is weak by Pearson (*r* = 0.072, *n* = 5,259) and stronger by Spearman (ρ = 0.694, *n* = 5,259). Positivity is calculated per testing interval, not per day.
- Stage 3 reports 37,147 variable-observation outlier flags; these are statistical flags, not confirmed data errors, and were not removed.
- Stage 4 reports 35 exploratory early-growth fits; 26 have R² below 0.5 and 9 have nonpositive estimated growth. They are not wave definitions.
- Stage 6 contains 40 charts. Its targeted correction report records the national seven-day aggregate at 37,154.6 reported cases/day on 28 July 2021. The Stage 6 final independent re-audit was not completed; treat these charts as not finally independently verified.

Evidence: [Stage 1 cleaning/profile report](p39_stage1_final/profile_report.md) · [Stage 3 distribution report](p39_stage3_distribution/stage3_report.md) · [Stage 4 statistical report](p39_stage4_statistics/stage4_report.md) · [Stage 5 correlation report](p39_stage5_correlation/stage5_report.md) · [Stage 6 visualisation report](p39_stage6_visualisation/stage6_report.md) · [Stage 6 chart catalogue](p39_stage6_visualisation/stage6_chart_catalogue.csv)

## Dashboard

The dashboard provides ten sections: overview, datasets, cleaning, distributions, statistics, correlations, visualisations, state comparisons, findings and conclusion. It reads existing Stage 1–6 outputs; it does not rerun those stages.

- [Streamlit application](p39_stage8_dashboard/app.py)
- [Dashboard documentation](p39_stage8_dashboard/README.md)
- [Chart-to-section mapping](p39_stage8_dashboard/chart_section_mapping.csv)
- Live dashboard: [COVID-19 India: Waves, States and Testing](https://ibmdatavisualisation-3cxjfzzyig8js7xk4exxya.streamlit.app/)

Run from the project root:

```powershell
python -m pip install -r p39_stage8_dashboard/requirements.txt
python -m streamlit run p39_stage8_dashboard/app.py
```

The app expects the `p39_stage1_final` through `p39_stage6_visualisation` folders to remain beside `p39_stage8_dashboard`.

## Installation

Python 3.13 was used for the current local environment. Install the dashboard requirements with the command above. The requirements file currently contains Streamlit and Pandas, the packages directly imported by the app. The analysis stages use NumPy/Matplotlib, and a legacy script uses Seaborn; use their script-specific environments/dependencies when rerunning those stages.

## Repository structure

```text
.
├── covid_19_india.csv
├── StatewiseTestingDetails.csv
├── covid_vaccine_statewise.csv
├── p39_stage1_final/              # cleaned datasets, data dictionary, logs, checks
├── p39_stage2_analysis/           # interval features and state summaries
├── p39_stage3_distribution/       # profiles, missingness, outliers, positivity
├── p39_stage4_statistics/         # descriptive statistics, intervals, growth
├── p39_stage5_correlation/        # pooled/state correlations and lag outputs
├── p39_stage6_visualisation/      # reports, catalogue and 40 PNG charts
└── p39_stage8_dashboard/          # app, requirements, docs and mapping
```

Independent audit folders for Stages 4–6 contain verification artifacts. Earlier folders (`analysis_output`, `p39_revised`, `p39_revised_auditfix`) are legacy/intermediate work and should be clearly identified before deciding whether to include them in a public repository.

## Limitations and responsible interpretation

- No documented official wave boundaries are present; the project cannot support official wave-to-wave comparisons.
- Cases and tests are aggregate reports, not individual records. Coverage, reporting practices, population size, missingness, revisions and temporal autocorrelation limit comparisons and inference.
- Testing observations are irregular intervals. Case comparisons use exact state/start/end matches; interval positivity is not daily positivity.
- More testing can detect more cases without causing infections. Correlation does not establish causation.
- Vaccination associations are exploratory and do not establish a vaccine effect.
- Raw state counts are not population-adjusted. Special, starred and historically ambiguous labels require care.
- Stage 1 had targeted quality-check corrections but no fresh complete independent re-audit. Stages 2–5 were conditionally verified. Stage 6 targeted checks were reported as passing, but its final independent re-audit is pending.

## AI tools and assistance disclosure

- **IBM Bob AI:** Used for analytical workflow assistance, code development support, debugging and project-related guidance.
- **OpenAI Codex:** Used for Python implementation, code review, validation, visualisation development and Streamlit dashboard development.
- **ChatGPT:** Used for understanding concepts, planning the workflow, interpreting results and documentation assistance.

AI tools assisted development. Project outputs and claims were checked against datasets and validation reports where documented; AI-generated results were not assumed to be correct, and not every stage received a complete independent re-audit.

## Author and academic details

- **Author:** Avnish Rao
- **Register No.:** 26250121
- **Class:** MCA, 1st Year
- **Academic year:** 2026–28
- **University:** St Aloysius Deemed to be University
- **Project date:** 18 December 2026
