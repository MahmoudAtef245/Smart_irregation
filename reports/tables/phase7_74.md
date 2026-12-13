# Step 7.4: equal-weight ensemble of B and E (L0, seeds 42–46; recorded predictions, nothing trained)

Source: C:\Users\CairoLap\Desktop\Claude +claude\data\interim\phase7\L0\tasks.jsonl. Members fixed by P7-D23. Member metrics recomputed from the recorded predictions with the record metric code: max deviation 0 (tolerance 1e-09).

**Caveat:** the members were chosen on the same folds that are reported here (as D-41), so ENS is slightly optimistic.

## Candidate rule (P7-D23)

| condition | ENS | E | holds |
|---|---|---|---|
| (1) lower mean sector MAE than E | 1.36 | 1.408 | True |
| (2) no more Table 3 losses at 2 d.p. than E | 3 | 4 | True |
| (3) passes the water check | pass | pass | True |

**Candidate for step 7.5: ENS.**

## Table 3 cells at the paper's precision (win / tie / loss at 2 d.p.; unrounded better beside)

| config | wins (2 d.p.) | ties (2 d.p.) | losses (2 d.p.) | better, unrounded | cells |
|---|---|---|---|---|---|
| B | 13 | 3 | 4 | 14 | 20 |
| E | 13 | 3 | 4 | 15 | 20 |
| ENS | 14 | 3 | 3 | 15 | 20 |

## Paired changes, mean over sectors (MAE: negative = ENS better)

| change | Accuracy | F1_macro | MAE | R2 |
|---|---|---|---|---|
| ENS − B | 0.0117 | 0.0123 | -0.1664 | 0.0118 |
| ENS − E | -0.0013 | -0.0009 | -0.0482 | 0.0015 |

## Water check (seed 42; Δ_ENS = 0.5 Δ_B + 0.5 Δ_E from the exact step 7.2 refits)

Passed: **yes** (largest share of negative Δ over sector × amount: 0.0 %).

| minutes | median | share_negative_pct |
|---|---|---|
| 10 | 0.2078 | 0 |
| 30 | 0.5062 | 0 |
| 60 | 0.7441 | 0 |
| 120 | 0.9959 | 0 |
| 180 | 1.365 | 0 |

## ENS = 0.5 × B + 0.5 × E (equal weights, not tuned)

| sector | metric | published (Table 3, p. 11) | ENS = 0.5 × B + 0.5 × E (equal weights, not tuned) (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.963 ± 0.006 | 0.958 to 0.970 | -0.007 | -0.7 | NOT better | yes | 0.914 ± 0.008 | +0.049 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.966 ± 0.006 | 0.960 to 0.973 | +0.016 | +1.7 | better | no | 0.925 ± 0.010 | +0.041 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.718 ± 0.111 | 0.615 to 0.897 | -0.992 | -58.0 | better | no | 1.192 ± 0.212 | -0.474 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.988 ± 0.004 | 0.982 to 0.992 | +0.098 | +11.0 | better | no | 0.957 ± 0.018 | +0.031 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.489 ± 0.224 | 1.245 to 1.822 | — | — | n/a | n/a | 2.649 ± 0.468 | -1.160 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.925 ± 0.011 | 0.912 to 0.937 | -0.045 | -4.6 | NOT better | no | 0.890 ± 0.007 | +0.036 | yes (5/5 seeds) |
| 2 | Accuracy | 0.96 | 0.963 ± 0.004 | 0.958 to 0.968 | +0.003 | +0.3 | better (equal at 2 d.p.) | yes | 0.943 ± 0.005 | +0.020 | yes (5/5 seeds) |
| 2 | MAE | 0.6 | 0.492 ± 0.013 | 0.471 to 0.506 | -0.108 | -18.0 | better | no | 0.765 ± 0.013 | -0.273 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.986 ± 0.001 | 0.985 to 0.988 | -0.004 | -0.4 | NOT better (equal at 2 d.p.) | no | 0.970 ± 0.001 | +0.016 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.257 ± 0.030 | 1.224 to 1.294 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.749 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.695 ± 0.012 | 0.685 to 0.717 | +0.035 | +5.3 | better | no | 0.584 ± 0.023 | +0.111 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.807 ± 0.012 | 0.796 to 0.826 | +0.047 | +6.2 | better | no | 0.701 ± 0.009 | +0.106 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 3.138 ± 0.193 | 2.832 to 3.365 | -0.552 | -15.0 | better | no | 5.231 ± 0.406 | -2.093 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.833 ± 0.023 | 0.810 to 0.871 | +0.183 | +28.2 | better | no | 0.510 ± 0.091 | +0.324 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 3.943 ± 0.192 | 3.647 to 4.185 | — | — | n/a | n/a | 6.835 ± 0.605 | -2.893 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.824 ± 0.004 | 0.818 to 0.829 | -0.096 | -10.4 | NOT better | no | 0.725 ± 0.022 | +0.099 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.910 ± 0.003 | 0.908 to 0.915 | +0.040 | +4.6 | better | no | 0.846 ± 0.008 | +0.065 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.225 ± 0.056 | 1.171 to 1.316 | -0.845 | -40.8 | better | no | 1.764 ± 0.055 | -0.539 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.955 ± 0.004 | 0.951 to 0.961 | +0.035 | +3.8 | better | no | 0.905 ± 0.003 | +0.050 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.091 ± 0.049 | 2.038 to 2.157 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.976 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.976 ± 0.000 | 0.975 to 0.976 | -0.004 | -0.4 | NOT better (equal at 2 d.p.) | no | 0.943 ± 0.002 | +0.033 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.973 ± 0.000 | 0.973 to 0.974 | +0.023 | +2.5 | better | no | 0.939 ± 0.002 | +0.034 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.225 ± 0.089 | 1.130 to 1.363 | -0.855 | -41.1 | better | no | 1.958 ± 0.068 | -0.733 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.991 ± 0.003 | 0.986 to 0.993 | +0.011 | +1.1 | better | no | 0.977 ± 0.003 | +0.014 | yes (5/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.174 ± 0.246 | 1.941 to 2.565 | — | — | n/a | n/a | 3.325 ± 0.126 | -1.152 | yes (5/5 seeds) |

| count | cells | n |
|---|---|---|
| cells where the mean beats the published value | 20 | 15 |
| … of which equal at 2 d.p. | 20 | 1 |
| cells not better but equal at 2 d.p. | 20 | 2 |
| cells with the published value inside the seed range | 20 | 2 |
| beats the published value: F1_macro | 5 | 1 |
| beats the published value: Accuracy | 5 | 5 |
| beats the published value: MAE | 5 | 5 |
| beats the published value: R2 | 5 | 4 |
| beats the published value: sector 1 | 4 | 3 |
| beats the published value: sector 2 | 4 | 2 |
| beats the published value: sector 3 | 4 | 4 |
| beats the published value: sector 4 | 4 | 3 |
| beats the published value: sector 5 | 4 | 3 |
| better than the reproduction in all seeds (Table 3 metrics) | 20 | 20 |
