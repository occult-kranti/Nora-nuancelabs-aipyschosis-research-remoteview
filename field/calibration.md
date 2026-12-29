# Can the recorded confidence score predict correctness in the final year?

This retrospective analysis plan was fixed before model fitting. The archive, its prior publication, column names, dates, session structure, confidence values and some example rows were already available. This is a historical holdout, with no external preregistration or evidence that the score was frozen before feedback.

## Data and split

Credit Greg Kolodziejzyk for the [trial archive](https://doi.org/10.5281/zenodo.14165916) and Adrian Ryan for the [session transformation](https://doi.org/10.5281/zenodo.14165838). The trial table and derivative describe the same observations. Contains information from Greg Kolodziejzyk’s *13-year associative remote viewing experiment results* and its session-level derivative, both made available under the [Open Data Commons Attribution License 1.0](https://opendatacommons.org/licenses/by/1-0/). Retain this notice with derived outputs. Run `python calibration.py INPUT_DIR OUTPUT_DIR` with the following local names. The script checks all three SHA-256 digests before reading rows.

| Local name | Source | SHA-256 |
|---|---|---|
| greg.csv | GregsARVdata2-dates-fixed.csv | cd4d7a63796d1433de180876f2edb578b70c98c8574859c664a7c4578f7e501a |
| greg_session.csv | GregK-Session-Data.csv | d2d22911e27c02ebe2fb0c37425b0a82b6efda35dde65605c48756bbe8bb8dd8 |
| gtransform.zip | Archive containing Ryan's R transformation | a3f7209b113d3b6f2f9c60db198aa38e3787daf6d504407ed67549556b54439c |

Sort stably by viewing date and time, interpreting dates as day/month/year in recorded local time. Start a new session after a gap strictly greater than 30 minutes. Recode Right.Wrong from +1/−1 to 1/0. Verify every published session number, row count and hit count across all 825 sessions. Fit only rows viewed before 2011 with feedback dated before 1 January 2011. Hold out every 2011 viewing. Retain the single held-out row with an implausible 1969 feedback date. Treat its feedback day as unknown and keep it with its viewing session. Use dates only for splitting, validation and uncertainty. Missing feedback clock times do not affect day grouping.

## Model and measures

Fit one logistic regression to archive correctness using only the numeric human confidence score. Standardize by the training mean and population standard deviation. Minimize summed binary log loss plus one half the squared standardized slope. Leave the intercept unpenalized. Use no tuning, added features or holdout recalibration. Compare with constant probabilities equal to the training hit rate and 0.5.

The primary contrast is mean paired binary Brier loss for the fitted model minus that for the training-rate constant. Negative favors the fitted model. Binary Brier loss here is the squared difference between predicted probability and the 0/1 outcome. Also report the difference against 0.5 and mean natural-log losses. Show reliability in fixed confidence bands below 1, [1, 1.5), [1.5, 2), [2, 2.5) and 2.5 or higher.

For 95% percentile intervals, keep the fitted model and baselines fixed. Join trials connected by a common session or valid feedback day, including indirect links. Draw as many whole components with replacement as observed and recompute trial-weighted differences. For serial sensitivity order the components by first viewing and resample circular blocks of four consecutive components, truncating at the original component count. Use 20,000 draws each, Python random seeds 47021 and 47022, and linear percentile interpolation. Few clusters, variable sizes, temporal drift and connections outside these groups limit precision.

The output ledger includes only ordered held-out row IDs, reconstructed session numbers, archive outcomes, confidence scores, model probabilities and threshold diagnostics. Predict an archive hit when probability is at least 0.5. Classifier correctness means that this binary prediction agrees with the archive indicator. It differs from whether the original trial was recorded as a hit. Probability loss is primary.

This tests an association with a recorded score in one archive. Selection, repeated outcomes, feedback timing and changing scoring practices could explain a pattern. The design cannot establish anomalous perception or independently verify the underlying events.
