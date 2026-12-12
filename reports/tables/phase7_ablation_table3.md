# Step 7.2 ablation: Table 3 comparison per configuration (L0, seeds 42–46, 30 trials)

Source: Phase 7 task records (C:\Users\CairoLap\Desktop\Claude +claude\data\interim\phase7\L0\tasks.jsonl); environment(s): [['8e2fbce41090205ac9b605824b1cc873f0c4b8da', '3.13.18']]. R (the reproduction) = Phase 4 L0 records (laptop); its Kaggle refit check is in `phase7_water_identity.csv`. Conventions as in `phase7_F_table3.md`.

## A = xgb_mono-level-F0

| sector | metric | published (Table 3, p. 11) | A = xgb_mono-level-F0 (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.938 ± 0.018 | 0.905 to 0.951 | -0.032 | -3.3 | NOT better | no | 0.914 ± 0.008 | +0.024 | NO (4/5 seeds) |
| 1 | Accuracy | 0.95 | 0.952 ± 0.004 | 0.948 to 0.957 | +0.002 | +0.3 | better (equal at 2 d.p.) | yes | 0.925 ± 0.010 | +0.027 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 1.137 ± 0.109 | 1.053 to 1.324 | -0.573 | -33.5 | better | no | 1.192 ± 0.212 | -0.055 | NO (3/5 seeds) |
| 1 | R2 | 0.89 | 0.963 ± 0.005 | 0.955 to 0.967 | +0.073 | +8.2 | better | no | 0.957 ± 0.018 | +0.006 | NO (4/5 seeds) |
| 1 | RMSE | not stated in the paper | 2.453 ± 0.205 | 2.291 to 2.795 | — | — | n/a | n/a | 2.649 ± 0.468 | -0.196 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.877 ± 0.010 | 0.866 to 0.889 | -0.093 | -9.5 | NOT better | no | 0.890 ± 0.007 | -0.012 | NO (1/5 seeds) |
| 2 | Accuracy | 0.96 | 0.933 ± 0.009 | 0.922 to 0.944 | -0.027 | -2.8 | NOT better | no | 0.943 ± 0.005 | -0.011 | NO (0/5 seeds) |
| 2 | MAE | 0.6 | 0.751 ± 0.008 | 0.742 to 0.760 | +0.151 | +25.1 | NOT better | no | 0.765 ± 0.013 | -0.014 | NO (3/5 seeds) |
| 2 | R2 | 0.99 | 0.976 ± 0.001 | 0.975 to 0.977 | -0.014 | -1.4 | NOT better | no | 0.970 ± 0.001 | +0.006 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.809 ± 0.018 | 1.779 to 1.827 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.197 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.595 ± 0.009 | 0.588 to 0.609 | -0.065 | -9.8 | NOT better | no | 0.584 ± 0.023 | +0.012 | NO (3/5 seeds) |
| 3 | Accuracy | 0.76 | 0.699 ± 0.008 | 0.685 to 0.705 | -0.061 | -8.0 | NOT better | no | 0.701 ± 0.009 | -0.001 | NO (2/5 seeds) |
| 3 | MAE | 3.69 | 5.183 ± 0.108 | 5.055 to 5.304 | +1.493 | +40.4 | NOT better | no | 5.231 ± 0.406 | -0.048 | NO (4/5 seeds) |
| 3 | R2 | 0.65 | 0.578 ± 0.040 | 0.544 to 0.643 | -0.072 | -11.0 | NOT better | no | 0.510 ± 0.091 | +0.069 | NO (4/5 seeds) |
| 3 | RMSE | not stated in the paper | 6.571 ± 0.295 | 6.122 to 6.883 | — | — | n/a | n/a | 6.835 ± 0.605 | -0.264 | NO (4/5 seeds) |
| 4 | F1_macro | 0.92 | 0.667 ± 0.039 | 0.612 to 0.720 | -0.253 | -27.5 | NOT better | no | 0.725 ± 0.022 | -0.059 | NO (0/5 seeds) |
| 4 | Accuracy | 0.87 | 0.813 ± 0.010 | 0.803 to 0.827 | -0.057 | -6.5 | NOT better | no | 0.846 ± 0.008 | -0.033 | NO (0/5 seeds) |
| 4 | MAE | 2.07 | 1.842 ± 0.106 | 1.721 to 1.974 | -0.228 | -11.0 | better | no | 1.764 ± 0.055 | +0.079 | NO (1/5 seeds) |
| 4 | R2 | 0.92 | 0.915 ± 0.009 | 0.901 to 0.923 | -0.005 | -0.5 | NOT better (equal at 2 d.p.) | yes | 0.905 ± 0.003 | +0.010 | NO (4/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.919 ± 0.123 | 2.798 to 3.118 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.147 | NO (4/5 seeds) |
| 5 | F1_macro | 0.98 | 0.939 ± 0.005 | 0.931 to 0.945 | -0.041 | -4.2 | NOT better | no | 0.943 ± 0.002 | -0.004 | NO (1/5 seeds) |
| 5 | Accuracy | 0.95 | 0.935 ± 0.005 | 0.929 to 0.941 | -0.015 | -1.6 | NOT better | no | 0.939 ± 0.002 | -0.004 | NO (1/5 seeds) |
| 5 | MAE | 2.08 | 1.856 ± 0.066 | 1.759 to 1.919 | -0.224 | -10.8 | better | no | 1.958 ± 0.068 | -0.102 | NO (4/5 seeds) |
| 5 | R2 | 0.98 | 0.984 ± 0.002 | 0.982 to 0.986 | +0.004 | +0.4 | better (equal at 2 d.p.) | no | 0.977 ± 0.003 | +0.007 | yes (5/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.910 ± 0.073 | 2.824 to 2.992 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.416 | yes (5/5 seeds) |

## B = xgb_mono-level-F1

| sector | metric | published (Table 3, p. 11) | B = xgb_mono-level-F1 (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.965 ± 0.001 | 0.964 to 0.967 | -0.005 | -0.5 | NOT better (equal at 2 d.p.) | no | 0.914 ± 0.008 | +0.051 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.969 ± 0.001 | 0.968 to 0.971 | +0.019 | +2.0 | better | no | 0.925 ± 0.010 | +0.043 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.792 ± 0.110 | 0.691 to 0.976 | -0.918 | -53.7 | better | no | 1.192 ± 0.212 | -0.400 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.988 ± 0.003 | 0.982 to 0.991 | +0.098 | +11.0 | better | no | 0.957 ± 0.018 | +0.030 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.542 ± 0.179 | 1.365 to 1.841 | — | — | n/a | n/a | 2.649 ± 0.468 | -1.106 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.924 ± 0.021 | 0.894 to 0.946 | -0.046 | -4.7 | NOT better | no | 0.890 ± 0.007 | +0.035 | yes (5/5 seeds) |
| 2 | Accuracy | 0.96 | 0.963 ± 0.007 | 0.952 to 0.970 | +0.003 | +0.3 | better (equal at 2 d.p.) | yes | 0.943 ± 0.005 | +0.019 | yes (5/5 seeds) |
| 2 | MAE | 0.6 | 0.538 ± 0.032 | 0.494 to 0.572 | -0.062 | -10.3 | better | no | 0.765 ± 0.013 | -0.226 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.986 ± 0.003 | 0.982 to 0.989 | -0.004 | -0.4 | NOT better (equal at 2 d.p.) | no | 0.970 ± 0.001 | +0.016 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.313 ± 0.074 | 1.224 to 1.409 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.693 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.653 ± 0.014 | 0.637 to 0.668 | -0.007 | -1.0 | NOT better | yes | 0.584 ± 0.023 | +0.070 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.766 ± 0.019 | 0.743 to 0.790 | +0.006 | +0.8 | better | yes | 0.701 ± 0.009 | +0.065 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 3.562 ± 0.244 | 3.193 to 3.881 | -0.128 | -3.5 | better | yes | 5.231 ± 0.406 | -1.669 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.779 ± 0.031 | 0.750 to 0.832 | +0.129 | +19.9 | better | no | 0.510 ± 0.091 | +0.270 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 4.550 ± 0.249 | 4.139 to 4.817 | — | — | n/a | n/a | 6.835 ± 0.605 | -2.286 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.805 ± 0.006 | 0.798 to 0.812 | -0.115 | -12.5 | NOT better | no | 0.725 ± 0.022 | +0.079 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.892 ± 0.005 | 0.884 to 0.897 | +0.022 | +2.5 | better | no | 0.846 ± 0.008 | +0.046 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.260 ± 0.081 | 1.171 to 1.362 | -0.810 | -39.2 | better | no | 1.764 ± 0.055 | -0.504 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.956 ± 0.005 | 0.949 to 0.960 | +0.036 | +3.9 | better | no | 0.905 ± 0.003 | +0.051 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.087 ± 0.068 | 2.011 to 2.159 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.980 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.975 ± 0.003 | 0.970 to 0.976 | -0.005 | -0.6 | NOT better | no | 0.943 ± 0.002 | +0.032 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.972 ± 0.003 | 0.967 to 0.974 | +0.022 | +2.3 | better | no | 0.939 ± 0.002 | +0.033 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.478 ± 0.159 | 1.293 to 1.633 | -0.602 | -29.0 | better | no | 1.958 ± 0.068 | -0.481 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.986 ± 0.004 | 0.983 to 0.990 | +0.006 | +0.6 | better | no | 0.977 ± 0.003 | +0.009 | yes (5/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.594 ± 0.301 | 2.259 to 3.004 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.731 | yes (5/5 seeds) |

## C = et-level-F0

| sector | metric | published (Table 3, p. 11) | C = et-level-F0 (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.949 ± 0.007 | 0.937 to 0.953 | -0.021 | -2.1 | NOT better | no | 0.914 ± 0.008 | +0.035 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.954 ± 0.006 | 0.944 to 0.958 | +0.004 | +0.4 | better (equal at 2 d.p.) | yes | 0.925 ± 0.010 | +0.029 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 1.041 ± 0.137 | 0.957 to 1.284 | -0.669 | -39.1 | better | no | 1.192 ± 0.212 | -0.151 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.969 ± 0.006 | 0.958 to 0.973 | +0.079 | +8.9 | better | no | 0.957 ± 0.018 | +0.012 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 2.224 ± 0.229 | 2.081 to 2.631 | — | — | n/a | n/a | 2.649 ± 0.468 | -0.425 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.863 ± 0.011 | 0.848 to 0.876 | -0.107 | -11.0 | NOT better | no | 0.890 ± 0.007 | -0.026 | NO (0/5 seeds) |
| 2 | Accuracy | 0.96 | 0.939 ± 0.005 | 0.932 to 0.944 | -0.021 | -2.2 | NOT better | no | 0.943 ± 0.005 | -0.004 | NO (1/5 seeds) |
| 2 | MAE | 0.6 | 0.662 ± 0.007 | 0.652 to 0.670 | +0.062 | +10.4 | NOT better | no | 0.765 ± 0.013 | -0.102 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.978 ± 0.001 | 0.978 to 0.979 | -0.012 | -1.2 | NOT better | no | 0.970 ± 0.001 | +0.008 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.505 ± 0.029 | 1.486 to 1.556 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.501 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.630 ± 0.014 | 0.619 to 0.655 | -0.030 | -4.5 | NOT better | no | 0.584 ± 0.023 | +0.047 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.733 ± 0.015 | 0.721 to 0.758 | -0.027 | -3.5 | NOT better | no | 0.701 ± 0.009 | +0.033 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 4.640 ± 0.205 | 4.280 to 4.790 | +0.950 | +25.7 | NOT better | no | 5.231 ± 0.406 | -0.591 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.639 ± 0.046 | 0.609 to 0.720 | -0.011 | -1.6 | NOT better | yes | 0.510 ± 0.091 | +0.130 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 5.893 ± 0.321 | 5.348 to 6.170 | — | — | n/a | n/a | 6.835 ± 0.605 | -0.943 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.765 ± 0.009 | 0.751 to 0.774 | -0.155 | -16.9 | NOT better | no | 0.725 ± 0.022 | +0.039 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.862 ± 0.006 | 0.854 to 0.868 | -0.008 | -1.0 | NOT better | no | 0.846 ± 0.008 | +0.016 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.584 ± 0.030 | 1.548 to 1.614 | -0.486 | -23.5 | better | no | 1.764 ± 0.055 | -0.180 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.933 ± 0.001 | 0.931 to 0.934 | +0.013 | +1.4 | better | no | 0.905 ± 0.003 | +0.027 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.607 ± 0.038 | 2.559 to 2.665 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.459 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.925 ± 0.012 | 0.912 to 0.938 | -0.055 | -5.7 | NOT better | no | 0.943 ± 0.002 | -0.018 | NO (0/5 seeds) |
| 5 | Accuracy | 0.95 | 0.923 ± 0.010 | 0.911 to 0.935 | -0.027 | -2.8 | NOT better | no | 0.939 ± 0.002 | -0.016 | NO (0/5 seeds) |
| 5 | MAE | 2.08 | 1.862 ± 0.266 | 1.545 to 2.098 | -0.218 | -10.5 | better | yes | 1.958 ± 0.068 | -0.096 | NO (2/5 seeds) |
| 5 | R2 | 0.98 | 0.973 ± 0.013 | 0.961 to 0.987 | -0.007 | -0.7 | NOT better | yes | 0.977 ± 0.003 | -0.004 | NO (2/5 seeds) |
| 5 | RMSE | not stated in the paper | 3.209 ± 0.486 | 2.721 to 3.763 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.117 | NO (3/5 seeds) |

## D = et-level-F1

| sector | metric | published (Table 3, p. 11) | D = et-level-F1 (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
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

## E = et_mono-level-F1

| sector | metric | published (Table 3, p. 11) | E = et_mono-level-F1 (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.961 ± 0.004 | 0.955 to 0.965 | -0.009 | -0.9 | NOT better | no | 0.914 ± 0.008 | +0.047 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.964 ± 0.004 | 0.958 to 0.968 | +0.014 | +1.5 | better | no | 0.925 ± 0.010 | +0.039 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.751 ± 0.114 | 0.650 to 0.928 | -0.959 | -56.1 | better | no | 1.192 ± 0.212 | -0.441 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.983 ± 0.007 | 0.976 to 0.990 | +0.093 | +10.5 | better | no | 0.957 ± 0.018 | +0.026 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.679 ± 0.279 | 1.386 to 2.032 | — | — | n/a | n/a | 2.649 ± 0.468 | -0.970 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.922 ± 0.008 | 0.911 to 0.932 | -0.048 | -5.0 | NOT better | no | 0.890 ± 0.007 | +0.032 | yes (5/5 seeds) |
| 2 | Accuracy | 0.96 | 0.960 ± 0.003 | 0.956 to 0.965 | +0.000 | +0.0 | better (equal at 2 d.p.) | yes | 0.943 ± 0.005 | +0.017 | yes (5/5 seeds) |
| 2 | MAE | 0.6 | 0.503 ± 0.015 | 0.488 to 0.527 | -0.097 | -16.2 | better | no | 0.765 ± 0.013 | -0.262 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.986 ± 0.001 | 0.985 to 0.986 | -0.004 | -0.4 | NOT better (equal at 2 d.p.) | no | 0.970 ± 0.001 | +0.016 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.269 ± 0.035 | 1.240 to 1.329 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.737 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.710 ± 0.010 | 0.701 to 0.724 | +0.050 | +7.6 | better | no | 0.584 ± 0.023 | +0.127 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.818 ± 0.007 | 0.811 to 0.829 | +0.058 | +7.6 | better | no | 0.701 ± 0.009 | +0.117 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 3.091 ± 0.162 | 2.905 to 3.304 | -0.599 | -16.2 | better | no | 5.231 ± 0.406 | -2.139 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.847 ± 0.020 | 0.823 to 0.875 | +0.197 | +30.3 | better | no | 0.510 ± 0.091 | +0.337 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 3.847 ± 0.181 | 3.630 to 4.091 | — | — | n/a | n/a | 6.835 ± 0.605 | -2.988 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.824 ± 0.005 | 0.817 to 0.831 | -0.096 | -10.4 | NOT better | no | 0.725 ± 0.022 | +0.099 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.916 ± 0.004 | 0.911 to 0.921 | +0.046 | +5.3 | better | no | 0.846 ± 0.008 | +0.070 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.309 ± 0.044 | 1.257 to 1.357 | -0.761 | -36.8 | better | no | 1.764 ± 0.055 | -0.455 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.946 ± 0.002 | 0.944 to 0.950 | +0.026 | +2.8 | better | no | 0.905 ± 0.003 | +0.041 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.272 ± 0.012 | 2.257 to 2.289 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.795 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.970 ± 0.005 | 0.963 to 0.975 | -0.010 | -1.0 | NOT better | no | 0.943 ± 0.002 | +0.027 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.969 ± 0.005 | 0.962 to 0.973 | +0.019 | +2.0 | better | no | 0.939 ± 0.002 | +0.029 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.384 ± 0.130 | 1.215 to 1.504 | -0.696 | -33.5 | better | no | 1.958 ± 0.068 | -0.574 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.984 ± 0.006 | 0.979 to 0.991 | +0.004 | +0.4 | better (equal at 2 d.p.) | yes | 0.977 ± 0.003 | +0.007 | NO (4/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.408 ± 0.191 | 2.145 to 2.573 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.917 | yes (5/5 seeds) |

## F = xgb-level-F1

| sector | metric | published (Table 3, p. 11) | F = xgb-level-F1 (mean ± SD, 5 seeds) | seed range | − published | − published (%) | outcome | published inside seed range | our reproduction (mean ± SD) | − reproduction (mean of paired seeds) | better than reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.965 ± 0.003 | 0.960 to 0.968 | -0.005 | -0.5 | NOT better | no | 0.914 ± 0.008 | +0.051 | yes (5/5 seeds) |
| 1 | Accuracy | 0.95 | 0.968 ± 0.003 | 0.963 to 0.971 | +0.018 | +1.9 | better | no | 0.925 ± 0.010 | +0.042 | yes (5/5 seeds) |
| 1 | MAE | 1.71 | 0.764 ± 0.120 | 0.652 to 0.968 | -0.946 | -55.3 | better | no | 1.192 ± 0.212 | -0.428 | yes (5/5 seeds) |
| 1 | R2 | 0.89 | 0.988 ± 0.003 | 0.983 to 0.991 | +0.098 | +11.0 | better | no | 0.957 ± 0.018 | +0.031 | yes (5/5 seeds) |
| 1 | RMSE | not stated in the paper | 1.508 ± 0.201 | 1.344 to 1.839 | — | — | n/a | n/a | 2.649 ± 0.468 | -1.141 | yes (5/5 seeds) |
| 2 | F1_macro | 0.97 | 0.904 ± 0.021 | 0.885 to 0.939 | -0.066 | -6.8 | NOT better | no | 0.890 ± 0.007 | +0.014 | NO (4/5 seeds) |
| 2 | Accuracy | 0.96 | 0.957 ± 0.006 | 0.951 to 0.968 | -0.003 | -0.4 | NOT better (equal at 2 d.p.) | yes | 0.943 ± 0.005 | +0.013 | yes (5/5 seeds) |
| 2 | MAE | 0.6 | 0.546 ± 0.012 | 0.530 to 0.562 | -0.054 | -8.9 | better | no | 0.765 ± 0.013 | -0.218 | yes (5/5 seeds) |
| 2 | R2 | 0.99 | 0.984 ± 0.002 | 0.980 to 0.987 | -0.006 | -0.7 | NOT better | no | 0.970 ± 0.001 | +0.014 | yes (5/5 seeds) |
| 2 | RMSE | not stated in the paper | 1.388 ± 0.056 | 1.322 to 1.468 | — | — | n/a | n/a | 2.006 ± 0.019 | -0.618 | yes (5/5 seeds) |
| 3 | F1_macro | 0.66 | 0.655 ± 0.033 | 0.609 to 0.688 | -0.005 | -0.8 | NOT better | yes | 0.584 ± 0.023 | +0.071 | yes (5/5 seeds) |
| 3 | Accuracy | 0.76 | 0.769 ± 0.028 | 0.728 to 0.798 | +0.009 | +1.2 | better | yes | 0.701 ± 0.009 | +0.068 | yes (5/5 seeds) |
| 3 | MAE | 3.69 | 3.548 ± 0.309 | 3.105 to 3.940 | -0.142 | -3.8 | better | yes | 5.231 ± 0.406 | -1.683 | yes (5/5 seeds) |
| 3 | R2 | 0.65 | 0.773 ± 0.043 | 0.736 to 0.845 | +0.123 | +18.9 | better | no | 0.510 ± 0.091 | +0.264 | yes (5/5 seeds) |
| 3 | RMSE | not stated in the paper | 4.522 ± 0.354 | 3.953 to 4.904 | — | — | n/a | n/a | 6.835 ± 0.605 | -2.314 | yes (5/5 seeds) |
| 4 | F1_macro | 0.92 | 0.800 ± 0.011 | 0.786 to 0.810 | -0.120 | -13.0 | NOT better | no | 0.725 ± 0.022 | +0.075 | yes (5/5 seeds) |
| 4 | Accuracy | 0.87 | 0.885 ± 0.010 | 0.870 to 0.895 | +0.015 | +1.7 | better | no | 0.846 ± 0.008 | +0.039 | yes (5/5 seeds) |
| 4 | MAE | 2.07 | 1.266 ± 0.074 | 1.154 to 1.343 | -0.804 | -38.9 | better | no | 1.764 ± 0.055 | -0.498 | yes (5/5 seeds) |
| 4 | R2 | 0.92 | 0.956 ± 0.005 | 0.949 to 0.961 | +0.036 | +3.9 | better | no | 0.905 ± 0.003 | +0.051 | yes (5/5 seeds) |
| 4 | RMSE | not stated in the paper | 2.103 ± 0.081 | 2.004 to 2.204 | — | — | n/a | n/a | 3.066 ± 0.056 | -0.964 | yes (5/5 seeds) |
| 5 | F1_macro | 0.98 | 0.976 ± 0.001 | 0.975 to 0.977 | -0.004 | -0.4 | NOT better (equal at 2 d.p.) | no | 0.943 ± 0.002 | +0.033 | yes (5/5 seeds) |
| 5 | Accuracy | 0.95 | 0.974 ± 0.001 | 0.973 to 0.975 | +0.024 | +2.5 | better | no | 0.939 ± 0.002 | +0.034 | yes (5/5 seeds) |
| 5 | MAE | 2.08 | 1.504 ± 0.249 | 1.266 to 1.884 | -0.576 | -27.7 | better | no | 1.958 ± 0.068 | -0.454 | yes (5/5 seeds) |
| 5 | R2 | 0.98 | 0.984 ± 0.009 | 0.969 to 0.990 | +0.004 | +0.4 | better (equal at 2 d.p.) | yes | 0.977 ± 0.003 | +0.007 | NO (4/5 seeds) |
| 5 | RMSE | not stated in the paper | 2.617 ± 0.471 | 2.267 to 3.371 | — | — | n/a | n/a | 3.325 ± 0.126 | -0.708 | NO (4/5 seeds) |

## Counts

| count | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| beats the published value: Accuracy | 1 | 5 | 1 | 4 | 5 | 4 |
| beats the published value: F1_macro | 0 | 0 | 0 | 1 | 1 | 0 |
| beats the published value: MAE | 3 | 5 | 3 | 5 | 5 | 5 |
| beats the published value: R2 | 2 | 4 | 2 | 4 | 4 | 4 |
| beats the published value: sector 1 | 3 | 3 | 3 | 3 | 3 | 3 |
| beats the published value: sector 2 | 0 | 2 | 0 | 1 | 2 | 1 |
| beats the published value: sector 3 | 0 | 3 | 0 | 4 | 4 | 3 |
| beats the published value: sector 4 | 1 | 3 | 2 | 3 | 3 | 3 |
| beats the published value: sector 5 | 2 | 3 | 1 | 3 | 3 | 3 |
| better than the reproduction in all seeds (Table 3 metrics) | 3 | 20 | 14 | 18 | 19 | 18 |
| cells not better but equal at 2 d.p. | 1 | 2 | 0 | 0 | 1 | 2 |
| cells where the mean beats the published value | 6 | 14 | 6 | 14 | 15 | 13 |
| cells with the published value inside the seed range | 2 | 4 | 4 | 1 | 2 | 5 |
| … of which equal at 2 d.p. | 2 | 1 | 1 | 1 | 2 | 1 |
