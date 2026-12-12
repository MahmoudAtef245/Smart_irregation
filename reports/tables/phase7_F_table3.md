# F = xgb-level-F1, existing Phase 4 run: Table 3 comparison (L0, 5 seeds, records of tag v1.1-trackR)

Source: `data/interim/phase4/L0/tasks.jsonl` via `phase4_tables.load_level`; published values from `configs/phase1.yaml` `paper_table3` (Table 3, p. 11). ± = SD (ddof 1) over the 5 seed-level CV means. Outcome = the 5-seed mean against the printed value; "equal at 2 d.p." = equal after rounding to the paper's two decimals. Indicative comparison (protocol details and dataset version caveats as in COMPARISON.md).

| sector | metric | published (Table 3, p. 11) | F = xgb-level-F1, existing Phase 4 run (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.953 ± 0.022 | 0.915 to 0.968 | -0.017 | -1.8 | NOT better | no | 0.914 ± 0.008 | +0.039 | NO (4/5 seeds) |
| 1 | Accuracy | 0.95 | 0.960 ± 0.015 | 0.934 to 0.971 | +0.010 | +1.0 | better | yes | 0.925 ± 0.010 | +0.034 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.796 ± 0.092 | 0.733 to 0.955 | -0.914 | -53.4 | better | no | 1.192 ± 0.212 | -0.396 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.988 ± 0.002 | 0.985 to 0.990 | +0.098 | +11.0 | better | no | 0.957 ± 0.018 | +0.031 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.531 ± 0.131 | 1.406 to 1.712 | — | — | n/a | n/a | 2.649 ± 0.468 | -1.118 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.910 ± 0.022 | 0.886 to 0.943 | -0.060 | -6.2 | NOT better | no | 0.890 ± 0.007 | +0.020 | yes (5/5 seeds) |
| 2 | Accuracy | 0.96 | 0.957 ± 0.012 | 0.937 to 0.970 | -0.003 | -0.3 | NOT better (equal at 2 d.p.) | yes | 0.943 ± 0.005 | +0.013 | NO (4/5 seeds) |
| 2 | MAE | 0.6 | 0.550 ± 0.030 | 0.513 to 0.598 | -0.050 | -8.3 | better | no | 0.765 ± 0.013 | -0.214 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.983 ± 0.003 | 0.980 to 0.988 | -0.007 | -0.7 | NOT better | no | 0.970 ± 0.001 | +0.013 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.379 ± 0.078 | 1.276 to 1.457 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.627 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.669 ± 0.025 | 0.636 to 0.700 | +0.009 | +1.4 | better | yes | 0.584 ± 0.023 | +0.086 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.782 ± 0.026 | 0.746 to 0.815 | +0.022 | +2.9 | better | yes | 0.701 ± 0.009 | +0.081 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 3.582 ± 0.318 | 3.143 to 3.963 | -0.108 | -2.9 | better | yes | 5.231 ± 0.406 | -1.649 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.764 ± 0.049 | 0.704 to 0.831 | +0.114 | +17.6 | better | no | 0.510 ± 0.091 | +0.255 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 4.581 ± 0.379 | 4.075 to 5.031 | — | — | n/a | n/a | 6.835 ± 0.605 | -2.255 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.798 ± 0.025 | 0.755 to 0.818 | -0.122 | -13.3 | NOT better | no | 0.725 ± 0.022 | +0.073 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.892 ± 0.013 | 0.871 to 0.904 | +0.022 | +2.5 | better | no | 0.846 ± 0.008 | +0.046 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.255 ± 0.069 | 1.184 to 1.368 | -0.815 | -39.4 | better | no | 1.764 ± 0.055 | -0.509 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.957 ± 0.005 | 0.950 to 0.962 | +0.037 | +4.0 | better | no | 0.905 ± 0.003 | +0.051 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.078 ± 0.056 | 2.025 to 2.164 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.988 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.976 ± 0.003 | 0.973 to 0.980 | -0.004 | -0.4 | NOT better (equal at 2 d.p.) | yes | 0.943 ± 0.002 | +0.033 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.974 ± 0.003 | 0.971 to 0.977 | +0.024 | +2.5 | better | no | 0.939 ± 0.002 | +0.035 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.466 ± 0.127 | 1.258 to 1.591 | -0.614 | -29.5 | better | no | 1.958 ± 0.068 | -0.492 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.988 ± 0.003 | 0.985 to 0.992 | +0.008 | +0.8 | better | no | 0.977 ± 0.003 | +0.010 | yes (5/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.521 ± 0.300 | 2.114 to 2.912 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.805 | yes (5/5 seeds) |

| count | cells | n |
|---|---|---|
| cells where the mean beats the published value | 20 | 14 |
| … of which equal at 2 d.p. | 20 | 0 |
| cells not better but equal at 2 d.p. | 20 | 2 |
| cells with the published value inside the seed range | 20 | 6 |
| beats the published value: F1_macro | 5 | 1 |
| beats the published value: Accuracy | 5 | 4 |
| beats the published value: MAE | 5 | 5 |
| beats the published value: R2 | 5 | 4 |
| beats the published value: sector 1 | 4 | 3 |
| beats the published value: sector 2 | 4 | 1 |
| beats the published value: sector 3 | 4 | 4 |
| beats the published value: sector 4 | 4 | 3 |
| beats the published value: sector 5 | 4 | 3 |
| better than the reproduction in all seeds (Table 3 metrics) | 20 | 18 |
