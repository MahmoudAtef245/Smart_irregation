# D = et-level-F1, existing Phase 4 run: Table 3 comparison (L0, 5 seeds, records of tag v1.1-trackR)

Source: `data/interim/phase4/L0/tasks.jsonl` via `phase4_tables.load_level`; published values from `configs/phase1.yaml` `paper_table3` (Table 3, p. 11). ± = SD (ddof 1) over the 5 seed-level CV means. Outcome = the 5-seed mean against the printed value; "equal at 2 d.p." = equal after rounding to the paper's two decimals. Indicative comparison (protocol details and dataset version caveats as in COMPARISON.md).

| sector | metric | published (Table 3, p. 11) | D = et-level-F1, existing Phase 4 run (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.959 ± 0.005 | 0.951 to 0.963 | -0.011 | -1.1 | NOT better | no | 0.914 ± 0.008 | +0.045 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.962 ± 0.004 | 0.955 to 0.965 | +0.012 | +1.2 | better | no | 0.925 ± 0.010 | +0.036 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.800 ± 0.103 | 0.717 to 0.979 | -0.910 | -53.2 | better | no | 1.192 ± 0.212 | -0.392 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.979 ± 0.003 | 0.974 to 0.982 | +0.089 | +10.0 | better | no | 0.957 ± 0.018 | +0.021 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.848 ± 0.156 | 1.682 to 2.105 | — | — | n/a | n/a | 2.649 ± 0.468 | -0.801 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.892 ± 0.014 | 0.882 to 0.916 | -0.078 | -8.0 | NOT better | no | 0.890 ± 0.007 | +0.003 | NO (2/5 seeds) |
| 2 | Accuracy | 0.96 | 0.953 ± 0.004 | 0.950 to 0.958 | -0.007 | -0.8 | NOT better | no | 0.943 ± 0.005 | +0.009 | yes (5/5 seeds) |
| 2 | MAE | 0.6 | 0.515 ± 0.011 | 0.503 to 0.532 | -0.085 | -14.2 | better | no | 0.765 ± 0.013 | -0.250 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.984 ± 0.001 | 0.983 to 0.985 | -0.006 | -0.6 | NOT better | no | 0.970 ± 0.001 | +0.014 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.316 ± 0.031 | 1.293 to 1.362 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.690 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.725 ± 0.020 | 0.714 to 0.760 | +0.065 | +9.9 | better | no | 0.584 ± 0.023 | +0.142 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.830 ± 0.020 | 0.818 to 0.864 | +0.070 | +9.2 | better | no | 0.701 ± 0.009 | +0.129 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 2.764 ± 0.165 | 2.470 to 2.868 | -0.926 | -25.1 | better | no | 5.231 ± 0.406 | -2.467 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.867 ± 0.020 | 0.854 to 0.903 | +0.217 | +33.4 | better | no | 0.510 ± 0.091 | +0.357 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 3.480 ± 0.196 | 3.132 to 3.591 | — | — | n/a | n/a | 6.835 ± 0.605 | -3.355 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.816 ± 0.005 | 0.807 to 0.822 | -0.104 | -11.3 | NOT better | no | 0.725 ± 0.022 | +0.090 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.905 ± 0.005 | 0.897 to 0.909 | +0.035 | +4.0 | better | no | 0.846 ± 0.008 | +0.059 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.318 ± 0.068 | 1.250 to 1.414 | -0.752 | -36.3 | better | no | 1.764 ± 0.055 | -0.446 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.946 ± 0.004 | 0.942 to 0.951 | +0.026 | +2.8 | better | no | 0.905 ± 0.003 | +0.041 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.272 ± 0.046 | 2.235 to 2.339 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.794 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.974 ± 0.005 | 0.967 to 0.979 | -0.006 | -0.7 | NOT better | no | 0.943 ± 0.002 | +0.031 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.972 ± 0.004 | 0.967 to 0.977 | +0.022 | +2.3 | better | no | 0.939 ± 0.002 | +0.033 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.369 ± 0.165 | 1.172 to 1.573 | -0.711 | -34.2 | better | no | 1.958 ± 0.068 | -0.589 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.984 ± 0.007 | 0.975 to 0.992 | +0.004 | +0.4 | better (equal at 2 d.p.) | yes | 0.977 ± 0.003 | +0.007 | NO (4/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.405 ± 0.253 | 2.089 to 2.732 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.921 | yes (5/5 seeds) |

| count | cells | n |
|---|---|---|
| cells where the mean beats the published value | 20 | 14 |
| … of which equal at 2 d.p. | 20 | 1 |
| cells not better but equal at 2 d.p. | 20 | 0 |
| cells with the published value inside the seed range | 20 | 1 |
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
