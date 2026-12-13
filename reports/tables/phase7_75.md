# Step 7.5: confirmation on fresh seeds 47–51 (A, B, E; ENS = 0.5 B + 0.5 E)

Records: every record file (`phase7_store`, P7-D25). Seeds 47–51 were never used for any choice. R is not run on these seeds (P7-D24), so there is no reproduction column.

## Win / tie / loss against Table 3 at 2 d.p. (20 cells; unrounded better beside)

### Seeds 47–51

| config | wins (2 d.p.) | ties (2 d.p.) | losses (2 d.p.) | better, unrounded | cells |
|---|---|---|---|---|---|
| A | 4 | 2 | 14 | 4 | 20 |
| B | 14 | 2 | 4 | 14 | 20 |
| E | 13 | 3 | 4 | 14 | 20 |
| ENS | 14 | 2 | 4 | 15 | 20 |

### Seeds 42–46 (for comparison; same code path)

| config | wins (2 d.p.) | ties (2 d.p.) | losses (2 d.p.) | better, unrounded | cells |
|---|---|---|---|---|---|
| A | 4 | 3 | 13 | 6 | 20 |
| B | 13 | 3 | 4 | 14 | 20 |
| E | 13 | 3 | 4 | 15 | 20 |
| ENS | 14 | 3 | 3 | 15 | 20 |

## Head-to-head against A (cells where x is better on the mean, of 20)

| comparison | x better on the mean |
|---|---|
| E − A, seeds 42–46 | 20/20 |
| E − A, seeds 47–51 | 20/20 |
| ENS − A, seeds 42–46 | 20/20 |
| ENS − A, seeds 47–51 | 20/20 |

## Head-to-head against A per cell (mean difference x − A; better in k of 25 seed–fold pairs)

| comparison | sector | metric | x mean | y mean | mean difference | better in (seed-fold pairs) |
|---|---|---|---|---|---|---|
| ENS − A, seeds 47–51 | 1 | F1_macro | 0.9632 | 0.9422 | 0.021 | 21/25 |
| ENS − A, seeds 47–51 | 1 | Accuracy | 0.9654 | 0.9474 | 0.018 | 20/25 |
| ENS − A, seeds 47–51 | 1 | MAE | 0.7536 | 1.158 | -0.4044 | 24/25 |
| ENS − A, seeds 47–51 | 1 | R2 | 0.9862 | 0.9614 | 0.0249 | 25/25 |
| ENS − A, seeds 47–51 | 1 | RMSE | 1.586 | 2.508 | -0.9226 | 25/25 |
| ENS − A, seeds 47–51 | 2 | F1_macro | 0.9277 | 0.8617 | 0.066 | 22/25 |
| ENS − A, seeds 47–51 | 2 | Accuracy | 0.9649 | 0.927 | 0.0379 | 22/25 |
| ENS − A, seeds 47–51 | 2 | MAE | 0.5203 | 0.758 | -0.2377 | 25/25 |
| ENS − A, seeds 47–51 | 2 | R2 | 0.9861 | 0.9769 | 0.0092 | 21/25 |
| ENS − A, seeds 47–51 | 2 | RMSE | 1.294 | 1.783 | -0.4892 | 21/25 |
| ENS − A, seeds 47–51 | 3 | F1_macro | 0.7088 | 0.6005 | 0.1083 | 23/25 |
| ENS − A, seeds 47–51 | 3 | Accuracy | 0.8184 | 0.7083 | 0.1102 | 24/25 |
| ENS − A, seeds 47–51 | 3 | MAE | 3.099 | 4.909 | -1.81 | 25/25 |
| ENS − A, seeds 47–51 | 3 | R2 | 0.8396 | 0.6404 | 0.1991 | 25/25 |
| ENS − A, seeds 47–51 | 3 | RMSE | 3.898 | 6.111 | -2.213 | 25/25 |
| ENS − A, seeds 47–51 | 4 | F1_macro | 0.8232 | 0.6705 | 0.1527 | 25/25 |
| ENS − A, seeds 47–51 | 4 | Accuracy | 0.9096 | 0.8146 | 0.095 | 25/25 |
| ENS − A, seeds 47–51 | 4 | MAE | 1.251 | 1.809 | -0.5583 | 24/25 |
| ENS − A, seeds 47–51 | 4 | R2 | 0.9325 | 0.8782 | 0.0543 | 25/25 |
| ENS − A, seeds 47–51 | 4 | RMSE | 2.126 | 2.934 | -0.8082 | 25/25 |
| ENS − A, seeds 47–51 | 5 | F1_macro | 0.975 | 0.929 | 0.046 | 24/25 |
| ENS − A, seeds 47–51 | 5 | Accuracy | 0.9726 | 0.9262 | 0.0465 | 24/25 |
| ENS − A, seeds 47–51 | 5 | MAE | 1.175 | 1.956 | -0.7815 | 25/25 |
| ENS − A, seeds 47–51 | 5 | R2 | 0.9926 | 0.9797 | 0.0129 | 23/25 |
| ENS − A, seeds 47–51 | 5 | RMSE | 2.031 | 3.171 | -1.139 | 23/25 |
| E − A, seeds 47–51 | 1 | F1_macro | 0.9614 | 0.9422 | 0.0192 | 20/25 |
| E − A, seeds 47–51 | 1 | Accuracy | 0.9636 | 0.9474 | 0.0162 | 20/25 |
| E − A, seeds 47–51 | 1 | MAE | 0.839 | 1.158 | -0.319 | 23/25 |
| E − A, seeds 47–51 | 1 | R2 | 0.9776 | 0.9614 | 0.0163 | 23/25 |
| E − A, seeds 47–51 | 1 | RMSE | 1.91 | 2.508 | -0.5981 | 23/25 |
| E − A, seeds 47–51 | 2 | F1_macro | 0.9161 | 0.8617 | 0.0544 | 19/25 |
| E − A, seeds 47–51 | 2 | Accuracy | 0.9591 | 0.927 | 0.0321 | 21/25 |
| E − A, seeds 47–51 | 2 | MAE | 0.5209 | 0.758 | -0.2371 | 25/25 |
| E − A, seeds 47–51 | 2 | R2 | 0.9853 | 0.9769 | 0.0085 | 21/25 |
| E − A, seeds 47–51 | 2 | RMSE | 1.302 | 1.783 | -0.4809 | 21/25 |
| E − A, seeds 47–51 | 3 | F1_macro | 0.726 | 0.6005 | 0.1255 | 25/25 |
| E − A, seeds 47–51 | 3 | Accuracy | 0.8306 | 0.7083 | 0.1223 | 25/25 |
| E − A, seeds 47–51 | 3 | MAE | 2.981 | 4.909 | -1.928 | 25/25 |
| E − A, seeds 47–51 | 3 | R2 | 0.8573 | 0.6404 | 0.2168 | 25/25 |
| E − A, seeds 47–51 | 3 | RMSE | 3.745 | 6.111 | -2.366 | 25/25 |
| E − A, seeds 47–51 | 4 | F1_macro | 0.8212 | 0.6705 | 0.1507 | 25/25 |
| E − A, seeds 47–51 | 4 | Accuracy | 0.9118 | 0.8146 | 0.0972 | 25/25 |
| E − A, seeds 47–51 | 4 | MAE | 1.321 | 1.809 | -0.4875 | 25/25 |
| E − A, seeds 47–51 | 4 | R2 | 0.9207 | 0.8782 | 0.0425 | 25/25 |
| E − A, seeds 47–51 | 4 | RMSE | 2.296 | 2.934 | -0.6386 | 25/25 |
| E − A, seeds 47–51 | 5 | F1_macro | 0.9728 | 0.929 | 0.0439 | 24/25 |
| E − A, seeds 47–51 | 5 | Accuracy | 0.9706 | 0.9262 | 0.0444 | 24/25 |
| E − A, seeds 47–51 | 5 | MAE | 1.253 | 1.956 | -0.7037 | 24/25 |
| E − A, seeds 47–51 | 5 | R2 | 0.9891 | 0.9797 | 0.0094 | 24/25 |
| E − A, seeds 47–51 | 5 | RMSE | 2.233 | 3.171 | -0.9375 | 24/25 |
| ENS − A, seeds 42–46 | 1 | F1_macro | 0.9635 | 0.9377 | 0.0258 | 22/25 |
| ENS − A, seeds 42–46 | 1 | Accuracy | 0.9661 | 0.9524 | 0.0136 | 20/25 |
| ENS − A, seeds 42–46 | 1 | MAE | 0.7179 | 1.137 | -0.4194 | 25/25 |
| ENS − A, seeds 42–46 | 1 | R2 | 0.988 | 0.9631 | 0.0249 | 25/25 |
| ENS − A, seeds 42–46 | 1 | RMSE | 1.489 | 2.453 | -0.9636 | 25/25 |
| ENS − A, seeds 42–46 | 2 | F1_macro | 0.9255 | 0.8774 | 0.0481 | 19/25 |
| ENS − A, seeds 42–46 | 2 | Accuracy | 0.9633 | 0.9327 | 0.0306 | 20/25 |
| ENS − A, seeds 42–46 | 2 | MAE | 0.492 | 0.7507 | -0.2587 | 25/25 |
| ENS − A, seeds 42–46 | 2 | R2 | 0.9863 | 0.9758 | 0.0105 | 20/25 |
| ENS − A, seeds 42–46 | 2 | RMSE | 1.257 | 1.809 | -0.5526 | 20/25 |
| ENS − A, seeds 42–46 | 3 | F1_macro | 0.695 | 0.5952 | 0.0998 | 25/25 |
| ENS − A, seeds 42–46 | 3 | Accuracy | 0.807 | 0.6994 | 0.1076 | 25/25 |
| ENS − A, seeds 42–46 | 3 | MAE | 3.138 | 5.183 | -2.045 | 25/25 |
| ENS − A, seeds 42–46 | 3 | R2 | 0.8333 | 0.5783 | 0.255 | 25/25 |
| ENS − A, seeds 42–46 | 3 | RMSE | 3.943 | 6.571 | -2.629 | 25/25 |
| ENS − A, seeds 42–46 | 4 | F1_macro | 0.8241 | 0.6667 | 0.1574 | 25/25 |
| ENS − A, seeds 42–46 | 4 | Accuracy | 0.9104 | 0.8131 | 0.0973 | 24/25 |
| ENS − A, seeds 42–46 | 4 | MAE | 1.225 | 1.842 | -0.6175 | 24/25 |
| ENS − A, seeds 42–46 | 4 | R2 | 0.9553 | 0.9153 | 0.04 | 25/25 |
| ENS − A, seeds 42–46 | 4 | RMSE | 2.091 | 2.919 | -0.8287 | 25/25 |
| ENS − A, seeds 42–46 | 5 | F1_macro | 0.9757 | 0.9388 | 0.0369 | 22/25 |
| ENS − A, seeds 42–46 | 5 | Accuracy | 0.9734 | 0.9353 | 0.0381 | 22/25 |
| ENS − A, seeds 42–46 | 5 | MAE | 1.225 | 1.856 | -0.631 | 25/25 |
| ENS − A, seeds 42–46 | 5 | R2 | 0.9907 | 0.984 | 0.0067 | 22/25 |
| ENS − A, seeds 42–46 | 5 | RMSE | 2.174 | 2.91 | -0.7361 | 22/25 |
| E − A, seeds 42–46 | 1 | F1_macro | 0.9615 | 0.9377 | 0.0238 | 20/25 |
| E − A, seeds 42–46 | 1 | Accuracy | 0.9641 | 0.9524 | 0.0116 | 19/25 |
| E − A, seeds 42–46 | 1 | MAE | 0.7512 | 1.137 | -0.3861 | 25/25 |
| E − A, seeds 42–46 | 1 | R2 | 0.9831 | 0.9631 | 0.02 | 25/25 |
| E − A, seeds 42–46 | 1 | RMSE | 1.679 | 2.453 | -0.7737 | 25/25 |
| E − A, seeds 42–46 | 2 | F1_macro | 0.9216 | 0.8774 | 0.0442 | 16/25 |
| E − A, seeds 42–46 | 2 | Accuracy | 0.9604 | 0.9327 | 0.0277 | 19/25 |
| E − A, seeds 42–46 | 2 | MAE | 0.503 | 0.7507 | -0.2477 | 25/25 |
| E − A, seeds 42–46 | 2 | R2 | 0.9856 | 0.9758 | 0.0098 | 24/25 |
| E − A, seeds 42–46 | 2 | RMSE | 1.269 | 1.809 | -0.5404 | 24/25 |
| E − A, seeds 42–46 | 3 | F1_macro | 0.7104 | 0.5952 | 0.1151 | 25/25 |
| E − A, seeds 42–46 | 3 | Accuracy | 0.8178 | 0.6994 | 0.1184 | 25/25 |
| E − A, seeds 42–46 | 3 | MAE | 3.091 | 5.183 | -2.091 | 25/25 |
| E − A, seeds 42–46 | 3 | R2 | 0.8469 | 0.5783 | 0.2686 | 25/25 |
| E − A, seeds 42–46 | 3 | RMSE | 3.847 | 6.571 | -2.724 | 25/25 |
| E − A, seeds 42–46 | 4 | F1_macro | 0.8242 | 0.6667 | 0.1575 | 25/25 |
| E − A, seeds 42–46 | 4 | Accuracy | 0.916 | 0.8131 | 0.1029 | 25/25 |
| E − A, seeds 42–46 | 4 | MAE | 1.309 | 1.842 | -0.5333 | 24/25 |
| E − A, seeds 42–46 | 4 | R2 | 0.9461 | 0.9153 | 0.0308 | 24/25 |
| E − A, seeds 42–46 | 4 | RMSE | 2.272 | 2.919 | -0.6476 | 24/25 |
| E − A, seeds 42–46 | 5 | F1_macro | 0.9704 | 0.9388 | 0.0317 | 22/25 |
| E − A, seeds 42–46 | 5 | Accuracy | 0.9686 | 0.9353 | 0.0333 | 22/25 |
| E − A, seeds 42–46 | 5 | MAE | 1.384 | 1.856 | -0.4722 | 22/25 |
| E − A, seeds 42–46 | 5 | R2 | 0.9843 | 0.984 | 0.0004 | 21/25 |
| E − A, seeds 42–46 | 5 | RMSE | 2.408 | 2.91 | -0.5015 | 21/25 |

## Outcome against the paper: same under both seed sets (Table 3 cells)

| config | cells with the same outcome |
|---|---|
| A | 19/20 |
| B | 17/20 |
| E | 18/20 |
| ENS | 19/20 |

## Water check (seed 47; refits on Kaggle)

Refits reproduce their records: **yes** (50/50; max |Δ| = 0). Δ_ENS = 0.5 Δ_B + 0.5 Δ_E row by row.

| config | max_share_negative_pct | cells | passed |
|---|---|---|---|
| E | 0 | 25 | True |
| ENS | 0 | 25 | True |

| config | minutes | median | share_negative_pct |
|---|---|---|---|
| E | 10 | 0.1426 | 0 |
| E | 30 | 0.4531 | 0 |
| E | 60 | 0.8868 | 0 |
| E | 120 | 1.22 | 0 |
| E | 180 | 1.649 | 0 |
| ENS | 10 | 0.1961 | 0 |
| ENS | 30 | 0.4603 | 0 |
| ENS | 60 | 0.7505 | 0 |
| ENS | 120 | 0.955 | 0 |
| ENS | 180 | 1.326 | 0 |

## Seeds 47–51 next to seeds 42–46, per configuration, sector and metric

| config | sector | metric | seeds 42–46 (mean ± SD) | seeds 47–51 (mean ± SD) | 47–51 − 42–46 | published | outcome 42–46 | outcome 47–51 | same outcome |
|---|---|---|---|---|---|---|---|---|---|
| A | 1 | F1_macro | 0.938 ± 0.018 | 0.942 ± 0.002 | 0.0045 | 0.97 | loss | loss | yes |
| A | 1 | Accuracy | 0.952 ± 0.004 | 0.947 ± 0.002 | -0.005 | 0.95 | tie | tie | yes |
| A | 1 | MAE | 1.137 ± 0.109 | 1.158 ± 0.087 | 0.0207 | 1.71 | win | win | yes |
| A | 1 | R2 | 0.963 ± 0.005 | 0.961 ± 0.005 | -0.0017 | 0.89 | win | win | yes |
| A | 1 | RMSE | 2.453 ± 0.205 | 2.508 ± 0.167 | 0.0557 | not stated in the paper | n/a | n/a | n/a |
| A | 2 | F1_macro | 0.877 ± 0.010 | 0.862 ± 0.032 | -0.0157 | 0.97 | loss | loss | yes |
| A | 2 | Accuracy | 0.933 ± 0.009 | 0.927 ± 0.018 | -0.0057 | 0.96 | loss | loss | yes |
| A | 2 | MAE | 0.751 ± 0.008 | 0.758 ± 0.018 | 0.0073 | 0.6 | loss | loss | yes |
| A | 2 | R2 | 0.976 ± 0.001 | 0.977 ± 0.001 | 0.0011 | 0.99 | loss | loss | yes |
| A | 2 | RMSE | 1.809 ± 0.018 | 1.783 ± 0.043 | -0.0264 | not stated in the paper | n/a | n/a | n/a |
| A | 3 | F1_macro | 0.595 ± 0.009 | 0.601 ± 0.007 | 0.0053 | 0.66 | loss | loss | yes |
| A | 3 | Accuracy | 0.699 ± 0.008 | 0.708 ± 0.009 | 0.0089 | 0.76 | loss | loss | yes |
| A | 3 | MAE | 5.183 ± 0.108 | 4.909 ± 0.162 | -0.2738 | 3.69 | loss | loss | yes |
| A | 3 | R2 | 0.578 ± 0.040 | 0.640 ± 0.029 | 0.0622 | 0.65 | loss | loss | yes |
| A | 3 | RMSE | 6.571 ± 0.295 | 6.111 ± 0.240 | -0.4601 | not stated in the paper | n/a | n/a | n/a |
| A | 4 | F1_macro | 0.667 ± 0.039 | 0.671 ± 0.015 | 0.0038 | 0.92 | loss | loss | yes |
| A | 4 | Accuracy | 0.813 ± 0.010 | 0.815 ± 0.020 | 0.0015 | 0.87 | loss | loss | yes |
| A | 4 | MAE | 1.842 ± 0.106 | 1.809 ± 0.092 | -0.0335 | 2.07 | win | win | yes |
| A | 4 | R2 | 0.915 ± 0.009 | 0.878 ± 0.052 | -0.0371 | 0.92 | tie | loss | NO |
| A | 4 | RMSE | 2.919 ± 0.123 | 2.934 ± 0.129 | 0.0148 | not stated in the paper | n/a | n/a | n/a |
| A | 5 | F1_macro | 0.939 ± 0.005 | 0.929 ± 0.011 | -0.0098 | 0.98 | loss | loss | yes |
| A | 5 | Accuracy | 0.935 ± 0.005 | 0.926 ± 0.010 | -0.0091 | 0.95 | loss | loss | yes |
| A | 5 | MAE | 1.856 ± 0.066 | 1.956 ± 0.148 | 0.1 | 2.08 | win | win | yes |
| A | 5 | R2 | 0.984 ± 0.002 | 0.980 ± 0.004 | -0.0043 | 0.98 | tie | tie | yes |
| A | 5 | RMSE | 2.910 ± 0.073 | 3.171 ± 0.296 | 0.2613 | not stated in the paper | n/a | n/a | n/a |
| B | 1 | F1_macro | 0.965 ± 0.001 | 0.964 ± 0.002 | -0.0013 | 0.97 | tie | loss | NO |
| B | 1 | Accuracy | 0.969 ± 0.001 | 0.968 ± 0.001 | -0.0008 | 0.95 | win | win | yes |
| B | 1 | MAE | 0.792 ± 0.110 | 0.804 ± 0.127 | 0.012 | 1.71 | win | win | yes |
| B | 1 | R2 | 0.988 ± 0.003 | 0.987 ± 0.003 | -0.0007 | 0.89 | win | win | yes |
| B | 1 | RMSE | 1.542 ± 0.179 | 1.581 ± 0.195 | 0.0387 | not stated in the paper | n/a | n/a | n/a |
| B | 2 | F1_macro | 0.924 ± 0.021 | 0.929 ± 0.020 | 0.0048 | 0.97 | loss | loss | yes |
| B | 2 | Accuracy | 0.963 ± 0.007 | 0.967 ± 0.007 | 0.004 | 0.96 | tie | win | NO |
| B | 2 | MAE | 0.538 ± 0.032 | 0.557 ± 0.037 | 0.0188 | 0.6 | win | win | yes |
| B | 2 | R2 | 0.986 ± 0.003 | 0.986 ± 0.004 | -0.0003 | 0.99 | tie | tie | yes |
| B | 2 | RMSE | 1.313 ± 0.074 | 1.364 ± 0.115 | 0.0504 | not stated in the paper | n/a | n/a | n/a |
| B | 3 | F1_macro | 0.653 ± 0.014 | 0.659 ± 0.023 | 0.0054 | 0.66 | loss | tie | NO |
| B | 3 | Accuracy | 0.766 ± 0.019 | 0.770 ± 0.021 | 0.004 | 0.76 | win | win | yes |
| B | 3 | MAE | 3.562 ± 0.244 | 3.563 ± 0.349 | 0.0014 | 3.69 | win | win | yes |
| B | 3 | R2 | 0.779 ± 0.031 | 0.783 ± 0.047 | 0.0033 | 0.65 | win | win | yes |
| B | 3 | RMSE | 4.550 ± 0.249 | 4.555 ± 0.397 | 0.005 | not stated in the paper | n/a | n/a | n/a |
| B | 4 | F1_macro | 0.805 ± 0.006 | 0.801 ± 0.009 | -0.004 | 0.92 | loss | loss | yes |
| B | 4 | Accuracy | 0.892 ± 0.005 | 0.891 ± 0.011 | -0.0012 | 0.87 | win | win | yes |
| B | 4 | MAE | 1.260 ± 0.081 | 1.265 ± 0.087 | 0.0054 | 2.07 | win | win | yes |
| B | 4 | R2 | 0.956 ± 0.005 | 0.937 ± 0.025 | -0.0191 | 0.92 | win | win | yes |
| B | 4 | RMSE | 2.087 ± 0.068 | 2.089 ± 0.028 | 0.0025 | not stated in the paper | n/a | n/a | n/a |
| B | 5 | F1_macro | 0.975 ± 0.003 | 0.975 ± 0.002 | 0.0004 | 0.98 | loss | loss | yes |
| B | 5 | Accuracy | 0.972 ± 0.003 | 0.972 ± 0.002 | 0.0003 | 0.95 | win | win | yes |
| B | 5 | MAE | 1.478 ± 0.159 | 1.399 ± 0.140 | -0.0789 | 2.08 | win | win | yes |
| B | 5 | R2 | 0.986 ± 0.004 | 0.988 ± 0.003 | 0.0014 | 0.98 | win | win | yes |
| B | 5 | RMSE | 2.594 ± 0.301 | 2.448 ± 0.271 | -0.1458 | not stated in the paper | n/a | n/a | n/a |
| E | 1 | F1_macro | 0.961 ± 0.004 | 0.961 ± 0.001 | -0.0001 | 0.97 | loss | loss | yes |
| E | 1 | Accuracy | 0.964 ± 0.004 | 0.964 ± 0.001 | -0.0004 | 0.95 | win | win | yes |
| E | 1 | MAE | 0.751 ± 0.114 | 0.839 ± 0.092 | 0.0878 | 1.71 | win | win | yes |
| E | 1 | R2 | 0.983 ± 0.007 | 0.978 ± 0.003 | -0.0054 | 0.89 | win | win | yes |
| E | 1 | RMSE | 1.679 ± 0.279 | 1.910 ± 0.151 | 0.2312 | not stated in the paper | n/a | n/a | n/a |
| E | 2 | F1_macro | 0.922 ± 0.008 | 0.916 ± 0.011 | -0.0055 | 0.97 | loss | loss | yes |
| E | 2 | Accuracy | 0.960 ± 0.003 | 0.959 ± 0.004 | -0.0013 | 0.96 | tie | tie | yes |
| E | 2 | MAE | 0.503 ± 0.015 | 0.521 ± 0.004 | 0.018 | 0.6 | win | win | yes |
| E | 2 | R2 | 0.986 ± 0.001 | 0.985 ± 0.001 | -0.0003 | 0.99 | tie | tie | yes |
| E | 2 | RMSE | 1.269 ± 0.035 | 1.302 ± 0.019 | 0.0332 | not stated in the paper | n/a | n/a | n/a |
| E | 3 | F1_macro | 0.710 ± 0.010 | 0.726 ± 0.020 | 0.0156 | 0.66 | win | win | yes |
| E | 3 | Accuracy | 0.818 ± 0.007 | 0.831 ± 0.020 | 0.0128 | 0.76 | win | win | yes |
| E | 3 | MAE | 3.091 ± 0.162 | 2.981 ± 0.163 | -0.1105 | 3.69 | win | win | yes |
| E | 3 | R2 | 0.847 ± 0.020 | 0.857 ± 0.025 | 0.0104 | 0.65 | win | win | yes |
| E | 3 | RMSE | 3.847 ± 0.181 | 3.745 ± 0.187 | -0.1024 | not stated in the paper | n/a | n/a | n/a |
| E | 4 | F1_macro | 0.824 ± 0.005 | 0.821 ± 0.005 | -0.003 | 0.92 | loss | loss | yes |
| E | 4 | Accuracy | 0.916 ± 0.004 | 0.912 ± 0.006 | -0.0042 | 0.87 | win | win | yes |
| E | 4 | MAE | 1.309 ± 0.044 | 1.321 ± 0.048 | 0.0123 | 2.07 | win | win | yes |
| E | 4 | R2 | 0.946 ± 0.002 | 0.921 ± 0.032 | -0.0254 | 0.92 | win | tie | NO |
| E | 4 | RMSE | 2.272 ± 0.012 | 2.296 ± 0.035 | 0.0238 | not stated in the paper | n/a | n/a | n/a |
| E | 5 | F1_macro | 0.970 ± 0.005 | 0.973 ± 0.001 | 0.0024 | 0.98 | loss | loss | yes |
| E | 5 | Accuracy | 0.969 ± 0.005 | 0.971 ± 0.001 | 0.002 | 0.95 | win | win | yes |
| E | 5 | MAE | 1.384 ± 0.130 | 1.253 ± 0.097 | -0.1315 | 2.08 | win | win | yes |
| E | 5 | R2 | 0.984 ± 0.006 | 0.989 ± 0.003 | 0.0047 | 0.98 | tie | win | NO |
| E | 5 | RMSE | 2.408 ± 0.191 | 2.233 ± 0.127 | -0.1746 | not stated in the paper | n/a | n/a | n/a |
| ENS | 1 | F1_macro | 0.963 ± 0.006 | 0.963 ± 0.004 | -0.0003 | 0.97 | loss | loss | yes |
| ENS | 1 | Accuracy | 0.966 ± 0.006 | 0.965 ± 0.004 | -0.0006 | 0.95 | win | win | yes |
| ENS | 1 | MAE | 0.718 ± 0.111 | 0.754 ± 0.113 | 0.0356 | 1.71 | win | win | yes |
| ENS | 1 | R2 | 0.988 ± 0.004 | 0.986 ± 0.003 | -0.0018 | 0.89 | win | win | yes |
| ENS | 1 | RMSE | 1.489 ± 0.224 | 1.586 ± 0.187 | 0.0966 | not stated in the paper | n/a | n/a | n/a |
| ENS | 2 | F1_macro | 0.925 ± 0.011 | 0.928 ± 0.010 | 0.0023 | 0.97 | loss | loss | yes |
| ENS | 2 | Accuracy | 0.963 ± 0.004 | 0.965 ± 0.004 | 0.0016 | 0.96 | tie | tie | yes |
| ENS | 2 | MAE | 0.492 ± 0.013 | 0.520 ± 0.018 | 0.0282 | 0.6 | win | win | yes |
| ENS | 2 | R2 | 0.986 ± 0.001 | 0.986 ± 0.002 | -0.0003 | 0.99 | tie | tie | yes |
| ENS | 2 | RMSE | 1.257 ± 0.030 | 1.294 ± 0.064 | 0.037 | not stated in the paper | n/a | n/a | n/a |
| ENS | 3 | F1_macro | 0.695 ± 0.012 | 0.709 ± 0.020 | 0.0137 | 0.66 | win | win | yes |
| ENS | 3 | Accuracy | 0.807 ± 0.012 | 0.818 ± 0.023 | 0.0115 | 0.76 | win | win | yes |
| ENS | 3 | MAE | 3.138 ± 0.193 | 3.099 ± 0.195 | -0.0389 | 3.69 | win | win | yes |
| ENS | 3 | R2 | 0.833 ± 0.023 | 0.840 ± 0.028 | 0.0063 | 0.65 | win | win | yes |
| ENS | 3 | RMSE | 3.943 ± 0.192 | 3.898 ± 0.197 | -0.0448 | not stated in the paper | n/a | n/a | n/a |
| ENS | 4 | F1_macro | 0.824 ± 0.004 | 0.823 ± 0.004 | -0.0009 | 0.92 | loss | loss | yes |
| ENS | 4 | Accuracy | 0.910 ± 0.003 | 0.910 ± 0.004 | -0.0008 | 0.87 | win | win | yes |
| ENS | 4 | MAE | 1.225 ± 0.056 | 1.251 ± 0.066 | 0.0258 | 2.07 | win | win | yes |
| ENS | 4 | R2 | 0.955 ± 0.004 | 0.932 ± 0.029 | -0.0228 | 0.92 | win | win | yes |
| ENS | 4 | RMSE | 2.091 ± 0.049 | 2.126 ± 0.033 | 0.0353 | not stated in the paper | n/a | n/a | n/a |
| ENS | 5 | F1_macro | 0.976 ± 0.000 | 0.975 ± 0.002 | -0.0007 | 0.98 | tie | loss | NO |
| ENS | 5 | Accuracy | 0.973 ± 0.000 | 0.973 ± 0.002 | -0.0008 | 0.95 | win | win | yes |
| ENS | 5 | MAE | 1.225 ± 0.089 | 1.175 ± 0.078 | -0.0505 | 2.08 | win | win | yes |
| ENS | 5 | R2 | 0.991 ± 0.003 | 0.993 ± 0.002 | 0.0019 | 0.98 | win | win | yes |
| ENS | 5 | RMSE | 2.174 ± 0.246 | 2.031 ± 0.218 | -0.1421 | not stated in the paper | n/a | n/a | n/a |
