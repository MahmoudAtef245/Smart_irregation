# P-09 (A): Table 3 metrics + RMSE, L0 (published files, published target, the paper's 3-day group CV)

Source: `data/interim/phase4/L0/tasks.jsonl` (tag v1.1-trackR); strings checked equal to `phase4_trackR.csv`. ± = std over the 5 seed-level CV means. **NO** = ET does not beat that value.

| sector | metric | published (Table 3, p. 11) | our reproduction | ET-level-F1 | ET − published | ET − published (%) | ET beats published | reproduction − published (%) | ET − reproduction (mean of 5 paired seeds) | ET better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.914 ± 0.008 | 0.959 ± 0.005 | -0.011 | -1.1 | NO | -5.8 | +0.045 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.925 ± 0.010 | 0.962 ± 0.004 | +0.012 | +1.2 | yes | -2.6 | +0.036 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 1.192 ± 0.212 | 0.800 ± 0.103 | -0.910 | -53.2 | yes | -30.3 | -0.392 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.957 ± 0.018 | 0.979 ± 0.003 | +0.089 | +10.0 | yes | +7.6 | +0.021 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 2.649 ± 0.468 | 1.848 ± 0.156 | — | — | n/a | — | -0.801 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.890 ± 0.007 | 0.892 ± 0.014 | -0.078 | -8.0 | NO | -8.3 | +0.003 | NO (2/5 seeds) |
| 2 | Accuracy | 0.96 | 0.943 ± 0.005 | 0.953 ± 0.004 | -0.007 | -0.8 | NO | -1.7 | +0.009 | yes (5/5 seeds) |
| 2 | MAE | 0.6 | 0.765 ± 0.013 | 0.515 ± 0.011 | -0.085 | -14.2 | yes | +27.4 | -0.250 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.970 ± 0.001 | 0.984 ± 0.001 | -0.006 | -0.6 | NO | -2.0 | +0.014 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 2.006 ± 0.019 | 1.316 ± 0.031 | — | — | n/a | — | -0.690 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.584 ± 0.023 | 0.725 ± 0.020 | +0.065 | +9.9 | yes | -11.6 | +0.142 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.701 ± 0.009 | 0.830 ± 0.020 | +0.070 | +9.2 | yes | -7.8 | +0.129 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 5.231 ± 0.406 | 2.764 ± 0.165 | -0.926 | -25.1 | yes | +41.8 | -2.467 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.510 ± 0.091 | 0.867 ± 0.020 | +0.217 | +33.4 | yes | -21.6 | +0.357 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 6.835 ± 0.605 | 3.480 ± 0.196 | — | — | n/a | — | -3.355 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.725 ± 0.022 | 0.816 ± 0.005 | -0.104 | -11.3 | NO | -21.1 | +0.090 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.846 ± 0.008 | 0.905 ± 0.005 | +0.035 | +4.0 | yes | -2.8 | +0.059 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.764 ± 0.055 | 1.318 ± 0.068 | -0.752 | -36.3 | yes | -14.8 | -0.446 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.905 ± 0.003 | 0.946 ± 0.004 | +0.026 | +2.8 | yes | -1.6 | +0.041 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 3.066 ± 0.056 | 2.272 ± 0.046 | — | — | n/a | — | -0.794 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.943 ± 0.002 | 0.974 ± 0.005 | -0.006 | -0.7 | NO | -3.8 | +0.031 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.939 ± 0.002 | 0.972 ± 0.004 | +0.022 | +2.3 | yes | -1.1 | +0.033 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.958 ± 0.068 | 1.369 ± 0.165 | -0.711 | -34.2 | yes | -5.9 | -0.589 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.977 ± 0.003 | 0.984 ± 0.007 | +0.004 | +0.4 | yes (equal at the paper's precision) | -0.3 | +0.007 | NO (4/5 seeds) |
| 5 | RMSE | not stated in the paper | 3.325 ± 0.126 | 2.405 ± 0.253 | — | — | n/a | — | -0.921 | yes (5/5 seeds) |

| comparison | cells | count |
|---|---|---|
| ET mean beats the published Table 3 value | 20 | 14 |
| … of which equal at the paper's 2-decimal precision | 20 | 1 |
| ET better than the reproduction in all 5 seeds (Table 3 metrics) | 20 | 18 |
| ET better than the reproduction in all 5 seeds (incl. RMSE) | 25 | 23 |
| ET mean beats the published value: F1_macro | 5 | 1 |
| ET mean beats the published value: Accuracy | 5 | 4 |
| ET mean beats the published value: MAE | 5 | 5 |
| ET mean beats the published value: R2 | 5 | 4 |
| Table 3 metrics in which ET's mean beats the published value: sector 1 | 4 | 3 |
| Table 3 metrics in which ET's mean beats the published value: sector 2 | 4 | 1 |
| Table 3 metrics in which ET's mean beats the published value: sector 3 | 4 | 4 |
| Table 3 metrics in which ET's mean beats the published value: sector 4 | 4 | 3 |
| Table 3 metrics in which ET's mean beats the published value: sector 5 | 4 | 3 |
