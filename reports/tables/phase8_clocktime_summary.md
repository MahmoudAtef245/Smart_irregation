# The earlier clock-time experiment (Track M; REPORT.md §6) — from existing records only

Setup: the true clock-time 24-h target, the chronological option-C split (70/15/15 within each sector's irrigation season, 24-h gaps), one held-out in-season test set and one dry-down test set, every model evaluated once on the test sets (R-28 … R-32). Source tables: `phase3_comparisons.csv`, `phase3_metrics_by_sector.csv`. Not cited as §11: §11 is the Track R study (P8-D15).

## Models vs persistence (M5) on the test sets (MAE difference = model − persistence, % VWC; moving-block bootstrap 95 % CI; Wilcoxon signed-rank on per-sector errors)

| x | model | test_set | MAE_x_mean | MAE persistence (M5) | MAE_diff | ci95_lo | ci95_hi | wilcoxon_p | sectors_won_by_x | per_sector_diff | result |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | lasso-delta-F0 | test | 4.112 | 3.958 | 0.1545 | -0.2295 | 0.3123 | 0.625 | 1 | S1 -1.665 / S2 +2.383 / S3 +0.000 / S4 +0.036 / S5 +0.019 | not distinguishable |
| M3 | lgbm-mono-delta-F0 | test | 4.338 | 3.958 | 0.3807 | 0.0225 | 0.5661 | 1 | 2 | S1 -2.151 / S2 +4.017 / S3 +0.218 / S4 -0.286 / S5 +0.105 | worse |
| M6 | hybrid-v2 | test | 4.22 | 3.958 | 0.2624 | -0.1816 | 0.4585 | 1 | 3 | S1 -2.148 / S2 +3.421 / S3 +0.185 / S4 -0.143 / S5 -0.003 | not distinguishable |
| M1 | lasso-delta-F0 | test_dry | 9.219 | 1.112 | 8.107 | 8.061 | 8.224 | 0.1875 | 1 | S1 +22.344 / S2 +17.271 / S3 +0.934 / S4 +0.079 / S5 -0.092 | worse |
| M3 | lgbm-mono-delta-F0 | test_dry | 6.888 | 1.112 | 5.776 | 5.676 | 5.893 | 0.0625 | 0 | S1 +10.109 / S2 +11.520 / S3 +0.120 / S4 +5.419 / S5 +1.714 | worse |
| M6 | hybrid-v2 | test_dry | 6.697 | 1.112 | 5.586 | 5.509 | 5.651 | 0.0625 | 0 | S1 +15.124 / S2 +7.785 / S3 +1.495 / S4 +3.127 / S5 +0.398 | worse |

## In-season test MAE per sector (% VWC)

| sector | MAE M1 (winner) | MAE persistence |
|---|---|---|
| 1 | 7.054 | 8.72 |
| 2 | 5.691 | 3.308 |
| 3 | 2.776 | 2.776 |
| 4 | 2.881 | 2.845 |
| 5 | 2.159 | 2.14 |

**Reading:** with the clock-time target and the chronological split, the winner (M1) is not distinguishable from persistence on the in-season test set, and every model is worse than persistence on the dry-down set. This is the main limitation of the cross-validated results of Phases 7 and 8.
