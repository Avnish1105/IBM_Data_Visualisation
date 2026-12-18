# P39 Stage 3 — Distribution analysis

Descriptive distribution analysis only; no hypothesis testing, inference, correlation or dashboard work. Source observations and outliers are preserved.

## Data and methods

Numeric summaries include count, missingness, mean, median, mode when at most 100 unique values, min/max, sample standard deviation and variance, quartiles, IQR, skewness, excess kurtosis and CV where defined. IQR fences are Q1−1.5×IQR and Q3+1.5×IQR; z-score flags use absolute z > 3. Outliers are statistical extremes, not automatic errors.

Positivity is interval change Positive / interval change TotalSamples × 100. It is calculated only when both changes exist, elapsed days > 0, total-sample change > 0, and positive change is nonnegative. Negative revisions remain in the output and receive an uninterpretable status; values outside 0–100% are retained and flagged. A multi-day value is interval positivity, never daily positivity.

## Findings

- State distributions exclude special case categories and separately exclude starred/historically ambiguous labels from comparable-state boxplots. They remain in the source-derived tables. India vaccination aggregate remains separate.
- No documented wave boundaries were supplied, so no wave comparison was made.
- Positivity statuses: {"missing_required_input": 10794, "calculated": 5448, "nonpositive_total_sample_change": 50, "negative_revision_not_interpretable": 35, "outside_0_100_flagged": 8}.
- Outlier records flagged by IQR and/or |z|>3: 37147. See `stage3_outlier_summary.csv`; none were removed or capped.
- Strongly skewed variables (|skewness| > 1) should be reviewed from `stage3_numeric_summary.csv`; transformations are not applied.

Missingness, numeric summaries, category proportions, exclusions and plots are in the companion files. CV is omitted when mean is zero or undefined. Modes are omitted for high-cardinality numeric measures.
