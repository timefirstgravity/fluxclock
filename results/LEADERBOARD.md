# FluxClock Model Leaderboard

Total models evaluated: 36

## Ranking by BIC (Bayesian Information Criterion)

| Rank | Model | BIC | AIC | χ²/dof | N | Directory |
|-----:|:------|----:|----:|-------:|--:|:----------|
| 1 | cc_test_sorted ⭐ | 2.76 | 2.82 | 0.14 | 7 | `runs` |
| 2 | comparison_ΛCDM_Baseline_bao  | 10.00 | 10.39 | 2.10 | 5 | `runs` |
| 3 | comparison_ΛCDM_Baseline_cc  | 10.23 | 9.74 | 0.70 | 12 | `runs` |
| 4 | template_test  | 21.56 | 19.89 | 1.06 | 17 | `runs` |
| 5 | ΛCDM  | 21.80 | 20.13 | 1.08 | 17 | `runs` |
| 6 | comparison_ΛCDM_Baseline_ccbao  | 21.80 | 20.13 | 1.08 | 17 | `runs` |
| 7 | comparison_de_Sitter_bao  | 37.95 | 38.34 | 9.09 | 5 | `runs` |
| 8 | comparison_de_Sitter_cc  | 61.98 | 61.49 | 5.41 | 12 | `runs` |
| 9 | comparison_de_Sitter_ccbao  | 101.51 | 99.84 | 6.39 | 17 | `runs` |
| 10 | comparison_de_Sitter_sn  | 234.71 | 233.72 | 12.20 | 20 | `runs` |
| 11 | comparison_ΛCDM_Baseline_sn  | 267.90 | 266.91 | 13.94 | 20 | `runs` |
| 12 | final_pantheon_test  | 288.53 | 285.92 | 2.87 | 100 | `runs` |
| 13 | fit_pantheon_cov_test  | 288.56 | 285.96 | 2.87 | 100 | `runs` |
| 14 | ΛCDM  | 291.70 | 286.87 | 8.26 | 37 | `runs` |
| 15 | comparison_ΛCDM_Baseline_ccsnbao  | 291.70 | 286.87 | 8.26 | 37 | `runs` |
| 16 | production_real  | 336.07 | 327.56 | 2.61 | 126 | `runs` |
| 17 | Horizon Pressure  | 336.07 | 327.56 | 2.61 | 126 | `runs` |
| 18 | real_data_complete  | 336.12 | 327.61 | 2.61 | 126 | `runs` |
| 19 | ΛCDM  | 336.12 | 327.61 | 2.61 | 126 | `runs` |
| 20 | comparison_de_Sitter_ccsnbao  | 338.27 | 333.44 | 9.63 | 37 | `runs` |
| 21 | fit  | 396.36 | 386.22 | 1.78 | 217 | `hpress_a0.02` |
| 22 | a0.015  | 396.36 | 386.22 | 1.78 | 217 | `cal_hp_scan` |
| 23 | a0.012  | 396.36 | 386.22 | 1.78 | 217 | `cal_hp_scan` |
| 24 | a0.010  | 396.36 | 386.22 | 1.78 | 217 | `cal_hp_scan` |
| 25 | Horizon Pressure  | 396.36 | 386.22 | 1.78 | 217 | `exp1_cal` |
| 26 | a0.008  | 396.36 | 386.22 | 1.78 | 217 | `cal_hp_scan` |
| 27 | a0.005  | 396.36 | 386.22 | 1.78 | 217 | `cal_hp_scan` |
| 28 | ΛCDM  | 396.36 | 386.22 | 1.78 | 217 | `exp1` |
| 29 | ΛCDM  | 396.36 | 386.22 | 1.78 | 217 | `exp1_cal` |
| 30 | fit  | 396.36 | 386.22 | 1.78 | 217 | `hpress_a0.05` |
| 31 | fit  | 396.36 | 386.22 | 1.78 | 217 | `hpress_a0.08` |
| 32 | Horizon Pressure  | 1192.26 | 1190.27 | 65.90 | 20 | `runs` |
| 33 | real_data_curated  | 3397.18 | 3394.51 | 130.40 | 28 | `runs` |
| 34 | fit_pantheon_binned_test  | 16801.45 | 16800.61 | 1049.91 | 17 | `runs` |
| 35 | Horizon Pressure  | 16846.02 | 16845.19 | 1052.70 | 17 | `runs` |
| 36 | ΛCDM  | 16851.79 | 16850.96 | 1053.06 | 17 | `runs` |

## Interpretation Guide

- ⭐ indicates ΔBIC < 2 (statistically equivalent to best model)
- ΔBIC < 2: No preference
- 2 < ΔBIC < 6: Positive evidence against model
- 6 < ΔBIC < 10: Strong evidence against model
- ΔBIC > 10: Very strong evidence against model

## Top Models Summary

**1 statistically equivalent models** (ΔBIC < 2):

- **cc_test_sorted**: BIC = 2.76 (ΔBIC = 0.00)

JSON leaderboard saved to runs/leaderboard.json
