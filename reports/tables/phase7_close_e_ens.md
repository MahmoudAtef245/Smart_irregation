# Phase 7 closing table: E and ENS side by side (mean ± SD over seeds)

E = monotone Extra Trees on F1; ENS = 0.5 B + 0.5 E (fixed weights). Recorded predictions only. The purged CV has no sector 3 (not estimable, P7-D26) and is never compared with the paper.

## Mean MAE over sectors (% VWC)

| evaluation | E | ENS | sectors |
|---|---|---|---|
| seeds 42–46, unpurged | 1.408 | 1.36 | 1–5 |
| seeds 47–51, unpurged | 1.383 | 1.36 | 1–5 |
| seeds 42–46, purged | 1.698 | 1.709 | 1, 2, 4, 5 |

## Per sector and metric

| evaluation | metric | sector | E | ENS |
|---|---|---|---|---|
| seeds 42–46, unpurged | MAE | 1 | 0.7512 ± 0.11 | 0.7179 ± 0.11 |
| seeds 42–46, unpurged | MAE | 2 | 0.503 ± 0.015 | 0.492 ± 0.013 |
| seeds 42–46, unpurged | MAE | 3 | 3.091 ± 0.16 | 3.138 ± 0.19 |
| seeds 42–46, unpurged | MAE | 4 | 1.309 ± 0.044 | 1.225 ± 0.056 |
| seeds 42–46, unpurged | MAE | 5 | 1.384 ± 0.13 | 1.225 ± 0.089 |
| seeds 42–46, unpurged | RMSE | 1 | 1.679 ± 0.28 | 1.489 ± 0.22 |
| seeds 42–46, unpurged | RMSE | 2 | 1.269 ± 0.035 | 1.257 ± 0.03 |
| seeds 42–46, unpurged | RMSE | 3 | 3.847 ± 0.18 | 3.943 ± 0.19 |
| seeds 42–46, unpurged | RMSE | 4 | 2.272 ± 0.012 | 2.091 ± 0.049 |
| seeds 42–46, unpurged | RMSE | 5 | 2.408 ± 0.19 | 2.174 ± 0.25 |
| seeds 42–46, unpurged | R2 | 1 | 0.9831 ± 0.0066 | 0.988 ± 0.004 |
| seeds 42–46, unpurged | R2 | 2 | 0.9856 ± 0.00056 | 0.9863 ± 0.0013 |
| seeds 42–46, unpurged | R2 | 3 | 0.8469 ± 0.02 | 0.8333 ± 0.023 |
| seeds 42–46, unpurged | R2 | 4 | 0.9461 ± 0.0024 | 0.9553 ± 0.004 |
| seeds 42–46, unpurged | R2 | 5 | 0.9843 ± 0.0058 | 0.9907 ± 0.0031 |
| seeds 42–46, unpurged | F1_macro | 1 | 0.9615 ± 0.0039 | 0.9635 ± 0.0057 |
| seeds 42–46, unpurged | F1_macro | 2 | 0.9216 ± 0.0077 | 0.9255 ± 0.011 |
| seeds 42–46, unpurged | F1_macro | 3 | 0.7104 ± 0.0097 | 0.695 ± 0.012 |
| seeds 42–46, unpurged | F1_macro | 4 | 0.8242 ± 0.0053 | 0.8241 ± 0.0044 |
| seeds 42–46, unpurged | F1_macro | 5 | 0.9704 ± 0.0052 | 0.9757 ± 0.00047 |
| seeds 42–46, unpurged | Accuracy | 1 | 0.9641 ± 0.0039 | 0.9661 ± 0.0062 |
| seeds 42–46, unpurged | Accuracy | 2 | 0.9604 ± 0.0032 | 0.9633 ± 0.0042 |
| seeds 42–46, unpurged | Accuracy | 3 | 0.8178 ± 0.0073 | 0.807 ± 0.012 |
| seeds 42–46, unpurged | Accuracy | 4 | 0.916 ± 0.0039 | 0.9104 ± 0.0029 |
| seeds 42–46, unpurged | Accuracy | 5 | 0.9686 ± 0.0049 | 0.9734 ± 0.00049 |
| seeds 47–51, unpurged | MAE | 1 | 0.839 ± 0.092 | 0.7536 ± 0.11 |
| seeds 47–51, unpurged | MAE | 2 | 0.5209 ± 0.0043 | 0.5203 ± 0.018 |
| seeds 47–51, unpurged | MAE | 3 | 2.981 ± 0.16 | 3.099 ± 0.19 |
| seeds 47–51, unpurged | MAE | 4 | 1.321 ± 0.048 | 1.251 ± 0.066 |
| seeds 47–51, unpurged | MAE | 5 | 1.253 ± 0.097 | 1.175 ± 0.078 |
| seeds 47–51, unpurged | RMSE | 1 | 1.91 ± 0.15 | 1.586 ± 0.19 |
| seeds 47–51, unpurged | RMSE | 2 | 1.302 ± 0.019 | 1.294 ± 0.064 |
| seeds 47–51, unpurged | RMSE | 3 | 3.745 ± 0.19 | 3.898 ± 0.2 |
| seeds 47–51, unpurged | RMSE | 4 | 2.296 ± 0.035 | 2.126 ± 0.033 |
| seeds 47–51, unpurged | RMSE | 5 | 2.233 ± 0.13 | 2.031 ± 0.22 |
| seeds 47–51, unpurged | R2 | 1 | 0.9776 ± 0.0029 | 0.9862 ± 0.0032 |
| seeds 47–51, unpurged | R2 | 2 | 0.9853 ± 0.00065 | 0.9861 ± 0.0022 |
| seeds 47–51, unpurged | R2 | 3 | 0.8573 ± 0.025 | 0.8396 ± 0.028 |
| seeds 47–51, unpurged | R2 | 4 | 0.9207 ± 0.032 | 0.9325 ± 0.029 |
| seeds 47–51, unpurged | R2 | 5 | 0.9891 ± 0.0035 | 0.9926 ± 0.0018 |
| seeds 47–51, unpurged | F1_macro | 1 | 0.9614 ± 0.0014 | 0.9632 ± 0.0039 |
| seeds 47–51, unpurged | F1_macro | 2 | 0.9161 ± 0.011 | 0.9277 ± 0.0099 |
| seeds 47–51, unpurged | F1_macro | 3 | 0.726 ± 0.02 | 0.7088 ± 0.02 |
| seeds 47–51, unpurged | F1_macro | 4 | 0.8212 ± 0.0046 | 0.8232 ± 0.004 |
| seeds 47–51, unpurged | F1_macro | 5 | 0.9728 ± 0.0011 | 0.975 ± 0.0017 |
| seeds 47–51, unpurged | Accuracy | 1 | 0.9636 ± 0.0011 | 0.9654 ± 0.0041 |
| seeds 47–51, unpurged | Accuracy | 2 | 0.9591 ± 0.004 | 0.9649 ± 0.0041 |
| seeds 47–51, unpurged | Accuracy | 3 | 0.8306 ± 0.02 | 0.8184 ± 0.023 |
| seeds 47–51, unpurged | Accuracy | 4 | 0.9118 ± 0.0056 | 0.9096 ± 0.0035 |
| seeds 47–51, unpurged | Accuracy | 5 | 0.9706 ± 0.0011 | 0.9726 ± 0.0018 |
| seeds 42–46, purged | MAE | 1 | 1.689 ± 0.21 | 2.013 ± 0.37 |
| seeds 42–46, purged | MAE | 2 | 0.7907 ± 0.047 | 0.81 ± 0.044 |
| seeds 42–46, purged | MAE | 4 | 1.936 ± 0.028 | 1.988 ± 0.082 |
| seeds 42–46, purged | MAE | 5 | 2.377 ± 0.24 | 2.026 ± 0.098 |
| seeds 42–46, purged | RMSE | 1 | 3.709 ± 0.31 | 4.27 ± 0.57 |
| seeds 42–46, purged | RMSE | 2 | 1.833 ± 0.062 | 1.821 ± 0.082 |
| seeds 42–46, purged | RMSE | 4 | 3.005 ± 0.026 | 2.967 ± 0.089 |
| seeds 42–46, purged | RMSE | 5 | 4.496 ± 0.33 | 3.906 ± 0.14 |
| seeds 42–46, purged | R2 | 1 | 0.9294 ± 0.012 | 0.8993 ± 0.035 |
| seeds 42–46, purged | R2 | 2 | 0.9757 ± 0.0018 | 0.9754 ± 0.0031 |
| seeds 42–46, purged | R2 | 4 | 0.9109 ± 0.0034 | 0.9132 ± 0.0074 |
| seeds 42–46, purged | R2 | 5 | 0.958 ± 0.0092 | 0.9703 ± 0.0025 |
| seeds 42–46, purged | F1_macro | 1 | 0.9558 ± 0.002 | 0.9299 ± 0.025 |
| seeds 42–46, purged | F1_macro | 2 | 0.8461 ± 0.02 | 0.8639 ± 0.02 |
| seeds 42–46, purged | F1_macro | 4 | 0.6103 ± 0.0069 | 0.5884 ± 0.013 |
| seeds 42–46, purged | F1_macro | 5 | 0.8779 ± 0.0087 | 0.906 ± 0.013 |
| seeds 42–46, purged | Accuracy | 1 | 0.9568 ± 0.002 | 0.9312 ± 0.023 |
| seeds 42–46, purged | Accuracy | 2 | 0.9257 ± 0.0045 | 0.9296 ± 0.0042 |
| seeds 42–46, purged | Accuracy | 4 | 0.8145 ± 0.0051 | 0.8 ± 0.022 |
| seeds 42–46, purged | Accuracy | 5 | 0.8805 ± 0.0063 | 0.9048 ± 0.013 |
