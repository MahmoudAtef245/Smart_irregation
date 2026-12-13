# Step 7.3b/c: class weights and F1-aware trial choice (L0, seeds 42–46, 30 trials)

Source: C:\Users\CairoLap\Desktop\Claude +claude\data\interim\phase7\L0\tasks.jsonl. R = Phase 4 L0 reproduction. Conventions as in `phase7_ablation_table3.md`.

## Table 3 counts

| count | D-rt | D-w | E-w | D-f1sel | E-f1sel |
|---|---|---|---|---|---|
| beats the published value: Accuracy | 4 | 5 | 4 | 4 | 4 |
| beats the published value: F1_macro | 1 | 1 | 1 | 1 | 1 |
| beats the published value: MAE | 5 | 5 | 4 | 5 | 5 |
| beats the published value: R2 | 4 | 4 | 4 | 4 | 4 |
| beats the published value: sector 1 | 3 | 3 | 3 | 3 | 3 |
| beats the published value: sector 2 | 1 | 2 | 1 | 1 | 1 |
| beats the published value: sector 3 | 4 | 4 | 3 | 4 | 4 |
| beats the published value: sector 4 | 3 | 3 | 3 | 3 | 3 |
| beats the published value: sector 5 | 3 | 3 | 3 | 3 | 3 |
| better than the reproduction in all seeds (Table 3 metrics) | 18 | 19 | 19 | 17 | 19 |
| cells not better but equal at 2 d.p. | 0 | 1 | 2 | 0 | 2 |
| cells where the mean beats the published value | 14 | 15 | 13 | 14 | 14 |
| cells with the published value inside the seed range | 1 | 2 | 3 | 1 | 2 |
| … of which equal at 2 d.p. | 1 | 2 | 1 | 1 | 1 |

## Paired changes, mean over sectors (MAE: negative = first better)

| change | Accuracy | F1_macro | MAE | R2 |
|---|---|---|---|---|
| 3b weights, ET (D-w − D) | -0.0003 | 0.003 | 0.1174 | -0.0128 |
| 3b weights, monotone ET (E-w − E) | -0.0031 | -0.0054 | 0.1546 | -0.0178 |
| 3c F1-aware choice, ET (D-f1sel − D-rt) | -0.0003 | -0.001 | 0.003 | -0.0007 |
| 3c F1-aware choice, monotone ET (E-f1sel − E) | -0.0003 | -0.0006 | 0.0252 | -0.0021 |

## 3c: F1-aware choice equal to the MAE choice

| config | sector | F1 choice = MAE choice (tasks) | tasks |
|---|---|---|---|
| D-f1sel | 1 | 5 | 25 |
| D-f1sel | 2 | 4 | 25 |
| D-f1sel | 3 | 6 | 25 |
| D-f1sel | 4 | 5 | 25 |
| D-f1sel | 5 | 8 | 25 |
| E-f1sel | 1 | 4 | 25 |
| E-f1sel | 2 | 4 | 25 |
| E-f1sel | 3 | 8 | 25 |
| E-f1sel | 4 | 6 | 25 |
| E-f1sel | 5 | 6 | 25 |

## D-rt checks

vs D of step 7.2 (criterion, P7-D19): 125/125 tasks identical, max |Δp| = 0.  
vs Phase 4 laptop (reported only, P7-D17): 68/125 identical, max |Δp| = 4.62.

## Table 3 cells at the paper's precision (win / tie / loss at 2 d.p.; unrounded better beside)

| config | wins (2 d.p.) | ties (2 d.p.) | losses (2 d.p.) | better, unrounded | cells |
|---|---|---|---|---|---|
| D-rt | 13 | 1 | 6 | 14 | 20 |
| D-w | 13 | 3 | 4 | 15 | 20 |
| E-w | 12 | 3 | 5 | 13 | 20 |
| D-f1sel | 13 | 1 | 6 | 14 | 20 |
| E-f1sel | 13 | 3 | 4 | 14 | 20 |

## 3b: per-class F1 before and after class weights (S2 Stress highlighted)

| pair | sector | class | mean true rows per fold | F1 before (D) | F1 after (D-w) | change | highlight | F1 before (E) | F1 after (E-w) |
|---|---|---|---|---|---|---|---|---|---|
| D-w vs D | 1 | Danger | 372.2 | 0.945 | 0.95 | 0.005 |  |  |  |
| D-w vs D | 1 | Stress | 851.8 | 0.956 | 0.958 | 0.003 |  |  |  |
| D-w vs D | 1 | Optimal | 682.2 | 0.974 | 0.975 | 0.001 |  |  |  |
| D-w vs D | 2 | Danger | 1442 | 0.985 | 0.988 | 0.002 |  |  |  |
| D-w vs D | 2 | Stress | 337.8 | 0.741 | 0.828 | 0.087 | S2 Stress (weights can plausibly help) |  |  |
| D-w vs D | 2 | Optimal | 605.6 | 0.953 | 0.958 | 0.006 |  |  |  |
| D-w vs D | 3 | Stress | 8 | 0 | 0 | 0 |  |  |  |
| D-w vs D | 3 | Optimal | 124.6 | 0.925 | 0.91 | -0.015 |  |  |  |
| D-w vs D | 3 | Excess | 52.2 | 0.686 | 0.66 | -0.026 |  |  |  |
| D-w vs D | 3 | Saturation | 45.2 | 0.681 | 0.661 | -0.02 |  |  |  |
| D-w vs D | 4 | Stress | 1474 | 0.936 | 0.943 | 0.008 |  |  |  |
| D-w vs D | 4 | Optimal | 911 | 0.873 | 0.883 | 0.01 |  |  |  |
| D-w vs D | 4 | Excess | 147.4 | 0.745 | 0.742 | -0.003 |  |  |  |
| D-w vs D | 4 | Saturation | 13 | 0 | 0 | 0 |  |  |  |
| D-w vs D | 5 | Danger | 576.4 | 0.976 | 0.969 | -0.007 |  |  |  |
| D-w vs D | 5 | Stress | 1015 | 0.968 | 0.964 | -0.004 |  |  |  |
| D-w vs D | 5 | Optimal | 771 | 0.977 | 0.977 | -0.001 |  |  |  |
| E-w vs E | 1 | Danger | 372.2 |  |  | -0.008 |  | 0.95 | 0.942 |
| E-w vs E | 1 | Stress | 851.8 |  |  | -0.006 |  | 0.959 | 0.953 |
| E-w vs E | 1 | Optimal | 682.2 |  |  | -0.002 |  | 0.976 | 0.973 |
| E-w vs E | 2 | Danger | 1442 |  |  | -0 |  | 0.985 | 0.985 |
| E-w vs E | 2 | Stress | 337.8 |  |  | -0.008 | S2 Stress (weights can plausibly help) | 0.818 | 0.81 |
| E-w vs E | 2 | Optimal | 605.6 |  |  | -0.005 |  | 0.962 | 0.957 |
| E-w vs E | 3 | Stress | 8 |  |  | 0 |  | 0 | 0 |
| E-w vs E | 3 | Optimal | 124.6 |  |  | -0.008 |  | 0.921 | 0.912 |
| E-w vs E | 3 | Excess | 52.2 |  |  | -0.011 |  | 0.672 | 0.661 |
| E-w vs E | 3 | Saturation | 45.2 |  |  | -0.009 |  | 0.652 | 0.643 |
| E-w vs E | 4 | Stress | 1474 |  |  | 0.002 |  | 0.945 | 0.947 |
| E-w vs E | 4 | Optimal | 911 |  |  | 0 |  | 0.887 | 0.888 |
| E-w vs E | 4 | Excess | 147.4 |  |  | -0.011 |  | 0.746 | 0.735 |
| E-w vs E | 4 | Saturation | 13 |  |  | 0 |  | 0 | 0 |
| E-w vs E | 5 | Danger | 576.4 |  |  | -0.004 |  | 0.975 | 0.972 |
| E-w vs E | 5 | Stress | 1015 |  |  | -0.004 |  | 0.963 | 0.959 |
| E-w vs E | 5 | Optimal | 771 |  |  | -0.004 |  | 0.972 | 0.969 |

## 3c baseline: D-rt (its own MAE-selected trials) vs D of step 7.2, per sector and metric

The 3c change for D is D-f1sel − D-rt: same trials, only the selection rule differs.

| sector | metric | D (step 7.2) | D-rt (step 7.3) | D-rt − D |
|---|---|---|---|---|
| 1 | F1_macro | 0.9583 | 0.9583 | 0 |
| 1 | Accuracy | 0.9611 | 0.9611 | 0 |
| 1 | MAE | 0.8054 | 0.8054 | 0 |
| 1 | R2 | 0.9789 | 0.9789 | 0 |
| 2 | F1_macro | 0.8931 | 0.8931 | 0 |
| 2 | Accuracy | 0.9537 | 0.9537 | 0 |
| 2 | MAE | 0.5148 | 0.5148 | 0 |
| 2 | R2 | 0.9839 | 0.9839 | 0 |
| 3 | F1_macro | 0.7251 | 0.7251 | 0 |
| 3 | Accuracy | 0.8297 | 0.8297 | 0 |
| 3 | MAE | 2.764 | 2.764 | 0 |
| 3 | R2 | 0.867 | 0.867 | 0 |
| 4 | F1_macro | 0.8164 | 0.8164 | 0 |
| 4 | Accuracy | 0.9057 | 0.9057 | 0 |
| 4 | MAE | 1.319 | 1.319 | 0 |
| 4 | R2 | 0.9459 | 0.9459 | 0 |
| 5 | F1_macro | 0.9739 | 0.9739 | 0 |
| 5 | Accuracy | 0.9725 | 0.9725 | 0 |
| 5 | MAE | 1.346 | 1.346 | 0 |
| 5 | R2 | 0.9847 | 0.9847 | 0 |

## D-rt = et-level-F1

| sector | metric | published (Table 3, p. 11) | D-rt = et-level-F1 (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.958 ± 0.005 | 0.950 to 0.963 | -0.012 | -1.2 | NOT better | no | 0.914 ± 0.008 | +0.044 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.961 ± 0.004 | 0.955 to 0.965 | +0.011 | +1.2 | better | no | 0.925 ± 0.010 | +0.036 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.805 ± 0.112 | 0.711 to 0.996 | -0.905 | -52.9 | better | no | 1.192 ± 0.212 | -0.387 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.979 ± 0.003 | 0.974 to 0.983 | +0.089 | +10.0 | better | no | 0.957 ± 0.018 | +0.022 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.851 ± 0.170 | 1.649 to 2.114 | — | — | n/a | n/a | 2.649 ± 0.468 | -0.798 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.893 ± 0.016 | 0.879 to 0.916 | -0.077 | -7.9 | NOT better | no | 0.890 ± 0.007 | +0.003 | NO (2/5 seeds) |
| 2 | Accuracy | 0.96 | 0.954 ± 0.005 | 0.949 to 0.959 | -0.006 | -0.7 | NOT better | no | 0.943 ± 0.005 | +0.010 | yes (5/5 seeds) |
| 2 | MAE | 0.6 | 0.515 ± 0.013 | 0.500 to 0.536 | -0.085 | -14.2 | better | no | 0.765 ± 0.013 | -0.250 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.984 ± 0.001 | 0.983 to 0.985 | -0.006 | -0.6 | NOT better | no | 0.970 ± 0.001 | +0.014 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.318 ± 0.034 | 1.289 to 1.376 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.688 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.725 ± 0.020 | 0.714 to 0.760 | +0.065 | +9.9 | better | no | 0.584 ± 0.023 | +0.142 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.830 ± 0.020 | 0.818 to 0.864 | +0.070 | +9.2 | better | no | 0.701 ± 0.009 | +0.129 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 2.764 ± 0.165 | 2.470 to 2.868 | -0.926 | -25.1 | better | no | 5.231 ± 0.406 | -2.467 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.867 ± 0.020 | 0.854 to 0.903 | +0.217 | +33.4 | better | no | 0.510 ± 0.091 | +0.357 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 3.480 ± 0.196 | 3.132 to 3.591 | — | — | n/a | n/a | 6.835 ± 0.605 | -3.355 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.816 ± 0.006 | 0.807 to 0.822 | -0.104 | -11.3 | NOT better | no | 0.725 ± 0.022 | +0.091 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.906 ± 0.005 | 0.897 to 0.910 | +0.036 | +4.1 | better | no | 0.846 ± 0.008 | +0.060 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.319 ± 0.067 | 1.254 to 1.413 | -0.751 | -36.3 | better | no | 1.764 ± 0.055 | -0.445 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.946 ± 0.003 | 0.942 to 0.951 | +0.026 | +2.8 | better | no | 0.905 ± 0.003 | +0.041 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.272 ± 0.044 | 2.231 to 2.339 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.794 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.974 ± 0.005 | 0.967 to 0.979 | -0.006 | -0.6 | NOT better | no | 0.943 ± 0.002 | +0.031 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.972 ± 0.004 | 0.967 to 0.977 | +0.022 | +2.4 | better | no | 0.939 ± 0.002 | +0.033 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.346 ± 0.154 | 1.173 to 1.573 | -0.734 | -35.3 | better | no | 1.958 ± 0.068 | -0.613 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.985 ± 0.007 | 0.975 to 0.992 | +0.005 | +0.5 | better (equal at 2 d.p.) | yes | 0.977 ± 0.003 | +0.008 | NO (4/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.372 ± 0.241 | 2.091 to 2.732 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.953 | yes (5/5 seeds) |

## D-w = et-level-F1 weighted

| sector | metric | published (Table 3, p. 11) | D-w = et-level-F1 weighted (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.961 ± 0.004 | 0.957 to 0.966 | -0.009 | -0.9 | NOT better | no | 0.914 ± 0.008 | +0.047 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.964 ± 0.003 | 0.960 to 0.968 | +0.014 | +1.4 | better | no | 0.925 ± 0.010 | +0.038 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.783 ± 0.112 | 0.639 to 0.945 | -0.927 | -54.2 | better | no | 1.192 ± 0.212 | -0.409 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.980 ± 0.007 | 0.973 to 0.991 | +0.090 | +10.1 | better | no | 0.957 ± 0.018 | +0.022 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.803 ± 0.287 | 1.354 to 2.115 | — | — | n/a | n/a | 2.649 ± 0.468 | -0.846 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.925 ± 0.014 | 0.909 to 0.941 | -0.045 | -4.7 | NOT better | no | 0.890 ± 0.007 | +0.035 | yes (5/5 seeds) |
| 2 | Accuracy | 0.96 | 0.962 ± 0.005 | 0.956 to 0.968 | +0.002 | +0.2 | better (equal at 2 d.p.) | yes | 0.943 ± 0.005 | +0.018 | yes (5/5 seeds) |
| 2 | MAE | 0.6 | 0.498 ± 0.010 | 0.489 to 0.509 | -0.102 | -17.0 | better | no | 0.765 ± 0.013 | -0.267 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.986 ± 0.001 | 0.985 to 0.988 | -0.004 | -0.4 | NOT better (equal at 2 d.p.) | no | 0.970 ± 0.001 | +0.016 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.241 ± 0.038 | 1.186 to 1.283 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.765 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.705 ± 0.019 | 0.690 to 0.739 | +0.045 | +6.8 | better | no | 0.584 ± 0.023 | +0.122 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.813 ± 0.017 | 0.800 to 0.842 | +0.053 | +7.0 | better | no | 0.701 ± 0.009 | +0.112 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 3.351 ± 0.268 | 2.911 to 3.610 | -0.339 | -9.2 | better | no | 5.231 ± 0.406 | -1.879 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.802 ± 0.038 | 0.767 to 0.867 | +0.152 | +23.4 | better | no | 0.510 ± 0.091 | +0.293 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 4.217 ± 0.297 | 3.719 to 4.472 | — | — | n/a | n/a | 6.835 ± 0.605 | -2.618 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.821 ± 0.006 | 0.815 to 0.830 | -0.099 | -10.8 | NOT better | no | 0.725 ± 0.022 | +0.095 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.914 ± 0.006 | 0.907 to 0.923 | +0.044 | +5.0 | better | no | 0.846 ± 0.008 | +0.068 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.274 ± 0.047 | 1.219 to 1.322 | -0.796 | -38.5 | better | no | 1.764 ± 0.055 | -0.490 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.947 ± 0.002 | 0.944 to 0.951 | +0.027 | +2.9 | better | no | 0.905 ± 0.003 | +0.042 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.250 ± 0.015 | 2.232 to 2.268 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.816 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.970 ± 0.006 | 0.965 to 0.979 | -0.010 | -1.0 | NOT better | no | 0.943 ± 0.002 | +0.027 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.969 ± 0.006 | 0.965 to 0.977 | +0.019 | +2.0 | better | no | 0.939 ± 0.002 | +0.030 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.429 ± 0.196 | 1.190 to 1.650 | -0.651 | -31.3 | better | no | 1.958 ± 0.068 | -0.529 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.981 ± 0.008 | 0.975 to 0.991 | +0.001 | +0.1 | better (equal at 2 d.p.) | yes | 0.977 ± 0.003 | +0.004 | NO (2/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.508 ± 0.276 | 2.158 to 2.768 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.817 | yes (5/5 seeds) |

## E-w = et_mono-level-F1 weighted

| sector | metric | published (Table 3, p. 11) | E-w = et_mono-level-F1 weighted (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.956 ± 0.006 | 0.948 to 0.962 | -0.014 | -1.5 | NOT better | no | 0.914 ± 0.008 | +0.042 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.959 ± 0.005 | 0.953 to 0.964 | +0.009 | +0.9 | better | no | 0.925 ± 0.010 | +0.034 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.822 ± 0.103 | 0.769 to 1.006 | -0.888 | -51.9 | better | no | 1.192 ± 0.212 | -0.370 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.977 ± 0.004 | 0.970 to 0.982 | +0.087 | +9.8 | better | no | 0.957 ± 0.018 | +0.020 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.896 ± 0.188 | 1.740 to 2.223 | — | — | n/a | n/a | 2.649 ± 0.468 | -0.753 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.917 ± 0.013 | 0.904 to 0.932 | -0.053 | -5.4 | NOT better | no | 0.890 ± 0.007 | +0.028 | yes (5/5 seeds) |
| 2 | Accuracy | 0.96 | 0.958 ± 0.005 | 0.952 to 0.964 | -0.002 | -0.2 | NOT better (equal at 2 d.p.) | yes | 0.943 ± 0.005 | +0.014 | yes (5/5 seeds) |
| 2 | MAE | 0.6 | 0.496 ± 0.009 | 0.486 to 0.507 | -0.104 | -17.4 | better | no | 0.765 ± 0.013 | -0.269 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.987 ± 0.000 | 0.987 to 0.988 | -0.003 | -0.3 | NOT better (equal at 2 d.p.) | no | 0.970 ± 0.001 | +0.018 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.220 ± 0.014 | 1.204 to 1.240 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.786 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.700 ± 0.019 | 0.679 to 0.731 | +0.040 | +6.1 | better | no | 0.584 ± 0.023 | +0.117 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.813 ± 0.017 | 0.793 to 0.838 | +0.053 | +6.9 | better | no | 0.701 ± 0.009 | +0.112 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 3.756 ± 0.288 | 3.387 to 4.142 | +0.066 | +1.8 | NOT better | yes | 5.231 ± 0.406 | -1.475 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.765 ± 0.046 | 0.709 to 0.831 | +0.115 | +17.6 | better | no | 0.510 ± 0.091 | +0.255 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 4.703 ± 0.349 | 4.266 to 5.151 | — | — | n/a | n/a | 6.835 ± 0.605 | -2.132 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.821 ± 0.004 | 0.817 to 0.826 | -0.099 | -10.7 | NOT better | no | 0.725 ± 0.022 | +0.096 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.917 ± 0.004 | 0.911 to 0.922 | +0.047 | +5.4 | better | no | 0.846 ± 0.008 | +0.071 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.295 ± 0.050 | 1.245 to 1.371 | -0.775 | -37.4 | better | no | 1.764 ± 0.055 | -0.469 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.946 ± 0.003 | 0.944 to 0.951 | +0.026 | +2.9 | better | no | 0.905 ± 0.003 | +0.041 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.263 ± 0.025 | 2.236 to 2.294 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.803 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.967 ± 0.006 | 0.961 to 0.973 | -0.013 | -1.4 | NOT better | no | 0.943 ± 0.002 | +0.024 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.965 ± 0.005 | 0.960 to 0.971 | +0.015 | +1.5 | better | no | 0.939 ± 0.002 | +0.025 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.443 ± 0.197 | 1.237 to 1.684 | -0.637 | -30.6 | better | no | 1.958 ± 0.068 | -0.516 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.981 ± 0.008 | 0.973 to 0.990 | +0.001 | +0.1 | better (equal at 2 d.p.) | yes | 0.977 ± 0.003 | +0.004 | NO (2/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.501 ± 0.283 | 2.198 to 2.805 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.824 | yes (5/5 seeds) |

## D-f1sel = et-level-F1 (F1-aware choice on D-rt trials)

| sector | metric | published (Table 3, p. 11) | D-f1sel = et-level-F1 (F1-aware choice on D-rt trials) (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.958 ± 0.005 | 0.952 to 0.962 | -0.012 | -1.2 | NOT better | no | 0.914 ± 0.008 | +0.044 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.961 ± 0.004 | 0.956 to 0.964 | +0.011 | +1.2 | better | no | 0.925 ± 0.010 | +0.036 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.797 ± 0.105 | 0.740 to 0.984 | -0.913 | -53.4 | better | no | 1.192 ± 0.212 | -0.395 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.979 ± 0.003 | 0.975 to 0.983 | +0.089 | +10.0 | better | no | 0.957 ± 0.018 | +0.022 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.831 ± 0.144 | 1.734 to 2.073 | — | — | n/a | n/a | 2.649 ± 0.468 | -0.818 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.888 ± 0.017 | 0.868 to 0.915 | -0.082 | -8.5 | NOT better | no | 0.890 ± 0.007 | -0.002 | NO (2/5 seeds) |
| 2 | Accuracy | 0.96 | 0.952 ± 0.005 | 0.947 to 0.958 | -0.008 | -0.9 | NOT better | no | 0.943 ± 0.005 | +0.008 | NO (4/5 seeds) |
| 2 | MAE | 0.6 | 0.516 ± 0.014 | 0.506 to 0.540 | -0.084 | -14.0 | better | no | 0.765 ± 0.013 | -0.249 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.984 ± 0.001 | 0.983 to 0.985 | -0.006 | -0.6 | NOT better | no | 0.970 ± 0.001 | +0.014 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.310 ± 0.042 | 1.266 to 1.379 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.696 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.724 ± 0.016 | 0.709 to 0.751 | +0.064 | +9.7 | better | no | 0.584 ± 0.023 | +0.140 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.828 ± 0.014 | 0.817 to 0.853 | +0.068 | +8.9 | better | no | 0.701 ± 0.009 | +0.127 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 2.805 ± 0.132 | 2.574 to 2.905 | -0.885 | -24.0 | better | no | 5.231 ± 0.406 | -2.426 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.863 ± 0.019 | 0.852 to 0.897 | +0.213 | +32.8 | better | no | 0.510 ± 0.091 | +0.354 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 3.536 ± 0.169 | 3.244 to 3.651 | — | — | n/a | n/a | 6.835 ± 0.605 | -3.299 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.818 ± 0.004 | 0.813 to 0.823 | -0.102 | -11.0 | NOT better | no | 0.725 ± 0.022 | +0.093 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.908 ± 0.003 | 0.904 to 0.911 | +0.038 | +4.4 | better | no | 0.846 ± 0.008 | +0.062 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.313 ± 0.058 | 1.247 to 1.386 | -0.757 | -36.6 | better | no | 1.764 ± 0.055 | -0.450 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.946 ± 0.003 | 0.943 to 0.951 | +0.026 | +2.9 | better | no | 0.905 ± 0.003 | +0.041 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.266 ± 0.039 | 2.228 to 2.314 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.801 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.974 ± 0.004 | 0.967 to 0.977 | -0.006 | -0.6 | NOT better | no | 0.943 ± 0.002 | +0.031 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.973 ± 0.004 | 0.967 to 0.976 | +0.023 | +2.4 | better | no | 0.939 ± 0.002 | +0.033 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.332 ± 0.164 | 1.157 to 1.526 | -0.748 | -36.0 | better | no | 1.958 ± 0.068 | -0.626 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.984 ± 0.007 | 0.976 to 0.992 | +0.004 | +0.4 | better (equal at 2 d.p.) | yes | 0.977 ± 0.003 | +0.007 | NO (3/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.431 ± 0.331 | 2.079 to 2.878 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.894 | yes (5/5 seeds) |

## E-f1sel = et_mono-level-F1 (F1-aware choice on E trials)

| sector | metric | published (Table 3, p. 11) | E-f1sel = et_mono-level-F1 (F1-aware choice on E trials) (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.959 ± 0.005 | 0.951 to 0.962 | -0.011 | -1.2 | NOT better | no | 0.914 ± 0.008 | +0.044 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.961 ± 0.004 | 0.954 to 0.964 | +0.011 | +1.2 | better | no | 0.925 ± 0.010 | +0.036 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.823 ± 0.094 | 0.774 to 0.991 | -0.887 | -51.9 | better | no | 1.192 ± 0.212 | -0.369 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.977 ± 0.004 | 0.970 to 0.980 | +0.087 | +9.8 | better | no | 0.957 ± 0.018 | +0.020 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.912 ± 0.167 | 1.811 to 2.203 | — | — | n/a | n/a | 2.649 ± 0.468 | -0.737 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.920 ± 0.010 | 0.907 to 0.933 | -0.050 | -5.1 | NOT better | no | 0.890 ± 0.007 | +0.031 | yes (5/5 seeds) |
| 2 | Accuracy | 0.96 | 0.960 ± 0.004 | 0.955 to 0.965 | -0.000 | -0.0 | NOT better (equal at 2 d.p.) | yes | 0.943 ± 0.005 | +0.017 | yes (5/5 seeds) |
| 2 | MAE | 0.6 | 0.508 ± 0.008 | 0.501 to 0.521 | -0.092 | -15.3 | better | no | 0.765 ± 0.013 | -0.257 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.985 ± 0.001 | 0.985 to 0.986 | -0.005 | -0.5 | NOT better (equal at 2 d.p.) | no | 0.970 ± 0.001 | +0.015 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.289 ± 0.023 | 1.272 to 1.328 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.717 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.714 ± 0.007 | 0.703 to 0.719 | +0.054 | +8.2 | better | no | 0.584 ± 0.023 | +0.130 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.821 ± 0.006 | 0.812 to 0.829 | +0.061 | +8.0 | better | no | 0.701 ± 0.009 | +0.120 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 3.131 ± 0.113 | 2.966 to 3.282 | -0.559 | -15.2 | better | no | 5.231 ± 0.406 | -2.100 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.844 ± 0.017 | 0.826 to 0.870 | +0.194 | +29.9 | better | no | 0.510 ± 0.091 | +0.335 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 3.891 ± 0.140 | 3.704 to 4.075 | — | — | n/a | n/a | 6.835 ± 0.605 | -2.944 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.823 ± 0.003 | 0.821 to 0.827 | -0.097 | -10.6 | NOT better | no | 0.725 ± 0.022 | +0.097 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.916 ± 0.003 | 0.912 to 0.919 | +0.046 | +5.3 | better | no | 0.846 ± 0.008 | +0.070 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.318 ± 0.042 | 1.272 to 1.366 | -0.752 | -36.3 | better | no | 1.764 ± 0.055 | -0.446 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.945 ± 0.003 | 0.944 to 0.950 | +0.025 | +2.8 | better | no | 0.905 ± 0.003 | +0.040 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.288 ± 0.016 | 2.270 to 2.304 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.779 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.969 ± 0.006 | 0.960 to 0.975 | -0.011 | -1.1 | NOT better | no | 0.943 ± 0.002 | +0.026 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.967 ± 0.006 | 0.959 to 0.973 | +0.017 | +1.8 | better | no | 0.939 ± 0.002 | +0.028 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.385 ± 0.130 | 1.254 to 1.554 | -0.695 | -33.4 | better | no | 1.958 ± 0.068 | -0.573 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.984 ± 0.005 | 0.978 to 0.990 | +0.004 | +0.4 | better (equal at 2 d.p.) | yes | 0.977 ± 0.003 | +0.007 | NO (4/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.455 ± 0.145 | 2.229 to 2.630 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.870 | yes (5/5 seeds) |
