# Confirmation on fresh seeds 47–51

## Purged CV, seeds 47–51 (pre-registered confirmation, P8-D24)

ET-Eng-M-Res24 was defined after the step 8.1 results; this run on fresh seeds confirmed it under the pre-registered rule (lower mean MAE over sectors 1, 2, 4, 5 than both comparisons, and the water check).


### MAE (% VWC), seeds 47–51

| model | purged S1 | purged S2 | purged S4 | purged S5 | purged S1,2,4,5 |
|---|---|---|---|---|---|
| ET-Eng-M-Res24 | 1.327 ± 0.072 | 1.086 ± 0.059 | 1.814 ± 0.019 | 1.945 ± 0.045 | 1.543 ± 0.022 |
| ET-Eng-M | 1.923 ± 0.471 | 0.827 ± 0.029 | 1.931 ± 0.056 | 2.234 ± 0.183 | 1.729 ± 0.109 |
| Persist-24h | 1.378 ± 0.000 | 1.049 ± 0.002 | 1.791 ± 0.012 | 2.193 ± 0.002 | 1.603 ± 0.003 |

### MAE (% VWC), seeds 42–46 (same models, for comparison)

| model | purged S1 | purged S2 | purged S4 | purged S5 | purged S1,2,4,5 |
|---|---|---|---|---|---|
| ET-Eng-M-Res24 | 1.334 ± 0.043 | 1.003 ± 0.093 | 1.811 ± 0.021 | 1.980 ± 0.054 | 1.532 ± 0.039 |
| ET-Eng-M | 1.689 ± 0.210 | 0.791 ± 0.047 | 1.936 ± 0.028 | 2.377 ± 0.242 | 1.698 ± 0.071 |
| Persist-24h | 1.379 ± 0.000 | 1.053 ± 0.002 | 1.791 ± 0.010 | 2.192 ± 0.003 | 1.603 ± 0.002 |

### F1-macro, seeds 47–51

| model | purged S1 | purged S2 | purged S4 | purged S5 | purged S1,2,4,5 |
|---|---|---|---|---|---|
| ET-Eng-M-Res24 | 0.932 ± 0.001 | 0.813 ± 0.013 | 0.541 ± 0.018 | 0.936 ± 0.022 | 0.805 ± 0.007 |
| ET-Eng-M | 0.919 ± 0.032 | 0.842 ± 0.026 | 0.607 ± 0.019 | 0.884 ± 0.007 | 0.813 ± 0.012 |
| Persist-24h | 0.896 ± 0.004 | 0.845 ± 0.000 | 0.596 ± 0.000 | 0.943 ± 0.000 | 0.820 ± 0.001 |

### R², seeds 47–51

| model | purged S1 | purged S2 | purged S4 | purged S5 | purged S1,2,4,5 |
|---|---|---|---|---|---|
| ET-Eng-M-Res24 | 0.939 ± 0.004 | 0.953 ± 0.005 | 0.807 ± 0.094 | 0.964 ± 0.002 | 0.916 ± 0.023 |
| ET-Eng-M | 0.903 ± 0.035 | 0.975 ± 0.002 | 0.877 ± 0.048 | 0.964 ± 0.006 | 0.930 ± 0.017 |
| Persist-24h | 0.939 ± 0.001 | 0.955 ± 0.000 | 0.807 ± 0.091 | 0.963 ± 0.001 | 0.916 ± 0.023 |

### "Beats" (lower mean MAE and better in ≥ 20 of 25 seed–fold pairs), seeds 47–51; reported, not used by the rule

| sector | model | baseline | pairs better | pairs | lower mean MAE | beats |
|---|---|---|---|---|---|---|
| 1 | ET-Eng-M-Res24 | Persist-24h | 19 | 25 | True | False |
| 1 | ET-Eng-M-Res24 | ET-Eng-M | 20 | 25 | True | True |
| 2 | ET-Eng-M-Res24 | Persist-24h | 17 | 25 | False | False |
| 2 | ET-Eng-M-Res24 | ET-Eng-M | 3 | 25 | False | False |
| 4 | ET-Eng-M-Res24 | Persist-24h | 11 | 25 | False | False |
| 4 | ET-Eng-M-Res24 | ET-Eng-M | 13 | 25 | True | False |
| 5 | ET-Eng-M-Res24 | Persist-24h | 23 | 25 | True | True |
| 5 | ET-Eng-M-Res24 | ET-Eng-M | 16 | 25 | True | False |
| 1 | ET-Eng-M | Persist-24h | 10 | 25 | False | False |
| 1 | ET-Eng-M | ET-Eng-M-Res24 | 5 | 25 | False | False |
| 2 | ET-Eng-M | Persist-24h | 23 | 25 | True | True |
| 2 | ET-Eng-M | ET-Eng-M-Res24 | 22 | 25 | True | True |
| 4 | ET-Eng-M | Persist-24h | 12 | 25 | False | False |
| 4 | ET-Eng-M | ET-Eng-M-Res24 | 12 | 25 | False | False |
| 5 | ET-Eng-M | Persist-24h | 13 | 25 | False | False |
| 5 | ET-Eng-M | ET-Eng-M-Res24 | 9 | 25 | False | False |

## Grouped CV (standard but optimistic), seeds 47–51


### MAE (% VWC)

| model | grouped S1 | grouped S2 | grouped S3 | grouped S4 | grouped S5 | grouped S1,2,4,5 |
|---|---|---|---|---|---|---|
| ET-Eng-M | 0.839 ± 0.092 | 0.521 ± 0.004 | 2.981 ± 0.163 | 1.321 ± 0.048 | 1.253 ± 0.097 | 0.983 ± 0.040 |
| ENS (ET-Eng-M + XGB-Eng-M) | 0.754 ± 0.113 | 0.520 ± 0.018 | 3.099 ± 0.195 | 1.251 ± 0.066 | 1.175 ± 0.078 | 0.925 ± 0.028 |
| XGB-Eng-M | 0.804 ± 0.127 | 0.557 ± 0.037 | 3.563 ± 0.349 | 1.265 ± 0.087 | 1.399 ± 0.140 | 1.006 ± 0.059 |
| XGB-Base-M | 1.158 ± 0.087 | 0.758 ± 0.018 | 4.909 ± 0.162 | 1.809 ± 0.092 | 1.956 ± 0.148 | 1.420 ± 0.038 |
| Persist-24h | 1.378 ± 0.000 | 1.049 ± 0.002 | 12.491 ± 0.099 | 1.791 ± 0.012 | 2.193 ± 0.002 | 1.603 ± 0.003 |
| Persist-Last | 3.307 ± 0.000 | 1.953 ± 0.002 | 13.281 ± 0.103 | 3.197 ± 0.009 | 4.075 ± 0.001 | 3.133 ± 0.003 |

### R²

| model | grouped S1 | grouped S2 | grouped S3 | grouped S4 | grouped S5 | grouped S1,2,4,5 |
|---|---|---|---|---|---|---|
| ET-Eng-M | 0.978 ± 0.003 | 0.985 ± 0.001 | 0.857 ± 0.025 | 0.921 ± 0.032 | 0.989 ± 0.003 | 0.968 ± 0.009 |
| ENS (ET-Eng-M + XGB-Eng-M) | 0.986 ± 0.003 | 0.986 ± 0.002 | 0.840 ± 0.028 | 0.932 ± 0.029 | 0.993 ± 0.002 | 0.974 ± 0.007 |
| XGB-Eng-M | 0.987 ± 0.003 | 0.986 ± 0.004 | 0.783 ± 0.047 | 0.937 ± 0.025 | 0.988 ± 0.003 | 0.974 ± 0.007 |
| XGB-Base-M | 0.961 ± 0.005 | 0.977 ± 0.001 | 0.640 ± 0.029 | 0.878 ± 0.052 | 0.980 ± 0.004 | 0.949 ± 0.013 |
| Persist-24h | 0.939 ± 0.001 | 0.955 ± 0.000 | -1.395 ± 0.066 | 0.807 ± 0.091 | 0.963 ± 0.001 | 0.916 ± 0.023 |
| Persist-Last | 0.816 ± 0.001 | 0.896 ± 0.001 | -1.621 ± 0.054 | 0.645 ± 0.145 | 0.932 ± 0.001 | 0.822 ± 0.036 |

### F1-macro

| model | grouped S1 | grouped S2 | grouped S3 | grouped S4 | grouped S5 | grouped S1,2,4,5 |
|---|---|---|---|---|---|---|
| ET-Eng-M | 0.961 ± 0.001 | 0.916 ± 0.011 | 0.726 ± 0.020 | 0.821 ± 0.005 | 0.973 ± 0.001 | 0.918 ± 0.002 |
| ENS (ET-Eng-M + XGB-Eng-M) | 0.963 ± 0.004 | 0.928 ± 0.010 | 0.709 ± 0.020 | 0.823 ± 0.004 | 0.975 ± 0.002 | 0.922 ± 0.002 |
| XGB-Eng-M | 0.964 ± 0.002 | 0.929 ± 0.020 | 0.659 ± 0.023 | 0.801 ± 0.009 | 0.975 ± 0.002 | 0.917 ± 0.006 |
| XGB-Base-M | 0.942 ± 0.002 | 0.862 ± 0.032 | 0.601 ± 0.007 | 0.671 ± 0.015 | 0.929 ± 0.011 | 0.851 ± 0.009 |
| Persist-24h | 0.896 ± 0.004 | 0.845 ± 0.000 | 0.261 ± 0.005 | 0.596 ± 0.000 | 0.943 ± 0.000 | 0.820 ± 0.001 |
| Persist-Last | 0.527 ± 0.001 | 0.597 ± 0.001 | 0.282 ± 0.002 | 0.390 ± 0.001 | 0.494 ± 0.000 | 0.502 ± 0.001 |
