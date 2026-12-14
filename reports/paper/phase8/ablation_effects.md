# Ablation: seed-paired differences (x − y), mean ± SD over 5 seeds

Negative MAE differences and positive F1-macro / R² differences favour x. The constraint effects exist under grouped CV only: no unconstrained model was run with the purge.


## MAE (% VWC) (x better in k of 5 seeds)

| protocol | effect | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|---|
| grouped CV, seeds 42–46 | algorithm effect, monotone, F1 inputs (ET-Eng-M − XGB-Eng-M) | -0.041 ± 0.023 (5/5) | -0.035 ± 0.036 (4/5) | -0.471 ± 0.127 (5/5) | +0.050 ± 0.091 (2/5) | -0.094 ± 0.074 (5/5) |
| grouped CV, seeds 42–46 | constraint effect, ET (ET-Eng-M − ET-Eng) | -0.054 ± 0.040 (4/5) | -0.012 ± 0.002 (5/5) | +0.328 ± 0.129 (0/5) | -0.010 ± 0.027 (3/5) | +0.039 ± 0.066 (1/5) |
| grouped CV, seeds 42–46 | constraint effect, XGB (XGB-Eng-M − XGB-Eng) | +0.028 ± 0.019 (0/5) | -0.008 ± 0.031 (3/5) | +0.014 ± 0.094 (3/5) | -0.006 ± 0.028 (2/5) | -0.026 ± 0.143 (3/5) |
| grouped CV, seeds 42–46 | feature effect, XGB-M (XGB-Eng-M − XGB-Base-M) | -0.345 ± 0.034 (5/5) | -0.212 ± 0.031 (5/5) | -1.621 ± 0.247 (5/5) | -0.583 ± 0.154 (5/5) | -0.379 ± 0.131 (5/5) |
| grouped CV, seeds 42–46 | residual target over the 24-h mean (ET-Eng-M-Res24 − ET-Eng-M) | +0.235 ± 0.050 (0/5) | +0.283 ± 0.010 (0/5) | +3.619 ± 0.297 (0/5) | +0.266 ± 0.012 (0/5) | +0.290 ± 0.099 (0/5) |
| grouped CV, seeds 42–46 | total (ET-Eng-M − XGB-Base-M) | -0.386 ± 0.049 (5/5) | -0.248 ± 0.021 (5/5) | -2.091 ± 0.185 (5/5) | -0.533 ± 0.117 (5/5) | -0.472 ± 0.079 (5/5) |
| purged CV, seeds 42–46 | algorithm effect, monotone, F1 inputs (ET-Eng-M − XGB-Eng-M) | -0.775 ± 0.350 (5/5) | -0.175 ± 0.041 (5/5) | — | -0.297 ± 0.169 (5/5) | -0.232 ± 0.235 (4/5) |
| purged CV, seeds 42–46 | feature effect, XGB-M (XGB-Eng-M − XGB-Base-M) | -0.157 ± 0.236 (4/5) | -0.134 ± 0.102 (5/5) | — | -0.362 ± 0.356 (5/5) | -0.487 ± 0.136 (5/5) |
| purged CV, seeds 42–46 | residual target over the 24-h mean (ET-Eng-M-Res24 − ET-Eng-M) | -0.356 ± 0.244 (5/5) | +0.212 ± 0.068 (0/5) | — | -0.126 ± 0.018 (5/5) | -0.397 ± 0.218 (5/5) |
| purged CV, seeds 42–46 | total (ET-Eng-M − XGB-Base-M) | -0.932 ± 0.203 (5/5) | -0.309 ± 0.075 (5/5) | — | -0.658 ± 0.218 (5/5) | -0.719 ± 0.110 (5/5) |

## F1-macro (x better in k of 5 seeds)

| protocol | effect | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|---|
| grouped CV, seeds 42–46 | algorithm effect, monotone, F1 inputs (ET-Eng-M − XGB-Eng-M) | -0.004 ± 0.003 (0/5) | -0.003 ± 0.018 (1/5) | +0.057 ± 0.012 (5/5) | +0.020 ± 0.009 (5/5) | -0.004 ± 0.004 (1/5) |
| grouped CV, seeds 42–46 | constraint effect, ET (ET-Eng-M − ET-Eng) | +0.003 ± 0.007 (3/5) | +0.029 ± 0.022 (4/5) | -0.015 ± 0.014 (1/5) | +0.008 ± 0.006 (5/5) | -0.003 ± 0.001 (0/5) |
| grouped CV, seeds 42–46 | constraint effect, XGB (XGB-Eng-M − XGB-Eng) | +0.001 ± 0.002 (3/5) | +0.021 ± 0.023 (4/5) | -0.001 ± 0.026 (3/5) | +0.004 ± 0.012 (3/5) | -0.001 ± 0.003 (2/5) |
| grouped CV, seeds 42–46 | feature effect, XGB-M (XGB-Eng-M − XGB-Base-M) | +0.028 ± 0.019 (5/5) | +0.047 ± 0.030 (5/5) | +0.058 ± 0.018 (5/5) | +0.138 ± 0.034 (5/5) | +0.036 ± 0.006 (5/5) |
| grouped CV, seeds 42–46 | residual target over the 24-h mean (ET-Eng-M-Res24 − ET-Eng-M) | -0.018 ± 0.005 (0/5) | -0.105 ± 0.008 (0/5) | -0.179 ± 0.013 (0/5) | -0.230 ± 0.004 (0/5) | -0.092 ± 0.038 (0/5) |
| grouped CV, seeds 42–46 | total (ET-Eng-M − XGB-Base-M) | +0.024 ± 0.020 (5/5) | +0.044 ± 0.017 (5/5) | +0.115 ± 0.014 (5/5) | +0.157 ± 0.039 (5/5) | +0.032 ± 0.008 (5/5) |
| purged CV, seeds 42–46 | algorithm effect, monotone, F1 inputs (ET-Eng-M − XGB-Eng-M) | +0.060 ± 0.021 (5/5) | -0.035 ± 0.014 (0/5) | — | +0.047 ± 0.006 (5/5) | -0.050 ± 0.014 (0/5) |
| purged CV, seeds 42–46 | feature effect, XGB-M (XGB-Eng-M − XGB-Base-M) | +0.017 ± 0.031 (4/5) | +0.032 ± 0.028 (5/5) | — | -0.020 ± 0.020 (1/5) | +0.060 ± 0.030 (5/5) |
| purged CV, seeds 42–46 | residual target over the 24-h mean (ET-Eng-M-Res24 − ET-Eng-M) | -0.024 ± 0.002 (0/5) | -0.027 ± 0.013 (0/5) | — | -0.082 ± 0.008 (0/5) | +0.067 ± 0.010 (5/5) |
| purged CV, seeds 42–46 | total (ET-Eng-M − XGB-Base-M) | +0.078 ± 0.035 (5/5) | -0.004 ± 0.032 (2/5) | — | +0.027 ± 0.020 (5/5) | +0.010 ± 0.017 (4/5) |
