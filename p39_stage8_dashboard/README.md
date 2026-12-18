# P39 Streamlit Dashboard

Interactive dashboard for **COVID-19 in India: Waves, States and Testing**.

## Launch

From the project root, install dependencies into your chosen Python environment and run:

```powershell
python -m pip install -r .\p39_stage8_dashboard\requirements.txt
python -m streamlit run .\p39_stage8_dashboard\app.py
```

The app reads the existing `p39_stage1_final` through `p39_stage6_visualisation` folders relative to this folder. Keep those folders beside `p39_stage8_dashboard`. It does not write to or regenerate stage outputs.

## Evidence and limitations

- No official COVID wave boundaries were provided or established; charts are not labeled as official waves.
- Testing positivity is an interval measure (`change_positive / change_total_samples`), not daily positivity.
- Pooled correlations are descriptive; temporal autocorrelation affects nominal inference, and correlation does not establish causation.
- Vaccination associations are exploratory and non-causal.
- The Stage 6 targeted correction checks were reported as passing, but the requested final independent re-audit has not been completed. Dashboard pages disclose that status.
- Special and historically ambiguous labels remain available and are not silently merged into comparable state rankings.

The dashboard uses the existing Stage 6 chart catalogue and images and presents Stage 1–5 outputs. Missing source files are reported in the app rather than imputed.
