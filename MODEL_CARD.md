Model card - Irish mortgage arrears, one-quarter-ahead forecast
Intended purpose
Forecast next quarter's number of mortgage accounts in arrears (by loan format: PDH and BTL) from the Central Bank of Ireland's aggregate arrears statistics, and flag quarters where arrears rise abnormally. For portfolio-level monitoring and teaching only.

Model
Type: ridge on scale-free features (four past growth rates, growth of the 91-180 day bucket, over-180 share, loan-format flag).
Scope: pooled (one model for both formats = pooled; one per format = separate).
Target: next-quarter growth, converted back to an account count (arrears_total x (1 + growth)).
Hyperparameters: {'alpha': 0.06025401667934468}
Alternatives evaluated: persistence baseline, Ridge, SVR, gradient boosting, small MLP (all tuned with Optuna TPE, 30 trials each).
Training data
Published splits (feature version v1, data vintage 2026-11-22, raw file sha256 fbe9371f12216705...). Train: 66 rows, dev: 16, test: 16, new_data: 12. Entity: All. Splits are by target quarter (train <= 2020Q4, dev <= 2022Q4, test <= 2024Q4, new_data from 2025Q1).

Evaluation methodology
Hyperparameters tuned on 5 expanding-window CV folds from the train split only.
Family chosen on CV + dev with a simplicity tie-break; test scored once by a model refit on train+dev.
Headline metric: relative MAE (model MAE / persistence MAE, averaged over formats; 1.0 = no better than "next quarter = this quarter").
Walk-forward backtest for error analysis and the early-warning scorecard.
Performance
Split	Relative MAE
CV (tuned, mean of folds)	0.113
Dev	0.149
Test (once)	0.100 (95% interval 0.078 to 0.124)
Out-of-time (new_data, walk-forward)	0.145
Test MAE: 33 accounts vs 390 for persistence. Beats persistence on CV and dev: True.

Limitations
Very small data (66 training rows, one macro cycle); intervals are wide and the selection among close models is uncertain.
Aggregate data: loan-book sales between banks and non-banks move counts without changing underlying arrears (entity "All" removes most of this).
Slow to react at turning points; see the "rising vs falling" rows of the error analysis.
No external drivers (employment, rates, house prices).
The early-warning layer has few upward episodes to be validated on; thresholds are fixed, not tuned.
The uncertainty band in the forecast is a rough empirical estimate, not a guarantee.
Appropriate use
Use for aggregate trend monitoring and as a baseline for further work. Do not use it to decide anything about individual borrowers or to infer which restructuring terms prevent repossession: the data cannot show that. Repossession analysis in this project is exploratory only.