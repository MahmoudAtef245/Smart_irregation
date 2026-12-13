# Phase 8: extended Ridge grid (P8-D18) and step 8.1b arms R24 and RL (P8-D19, P8-D23)

**E-res (arm R24) and E-RL (arm RL) are EXPLORATORY (step 8.1b, proposed after the step 8.1 results; P8-D19, P8-D23).** Neither replaces E (ET-Eng-M) unless the member decides so.

Recorded predictions only. "Ridge-Base" / "Ridge-Eng" = extended grid (1e-3 … 1e5), the reported baseline from P8-D18; the step 8.1 runs are labelled "13-value grid". Purged = 143-row purge, outer and inner, sectors 1, 2, 4, 5; persistence has no training, so its purged numbers are its seeds 42–46 numbers.

## Amendment a: Ridge, 13-value vs extended grid

| protocol | baseline | sector | MAE 13-value grid | MAE extended grid | MAE change (extended − 13-value) | F1-macro 13-value grid | F1-macro extended grid | pairs extended better | pairs equal | pairs | 13-value: alpha = 1e3 (upper edge) | 13-value: alpha = 1e-3 (lower edge) | extended: alpha > 1e3 | extended: alpha = 1e5 (upper edge) | extended: alpha = 1e-3 (lower edge) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| unpurged, seeds 42–46 | Ridge-Base | 1 | 2.897 | 2.897 | 0 | 0.634 | 0.634 | 0 | 25 | 25 | 0 | 0 | 0 | 0 | 0 |
| unpurged, seeds 42–46 | Ridge-Base | 2 | 1.863 | 1.863 | 0 | 0.666 | 0.666 | 0 | 25 | 25 | 0 | 4 | 0 | 0 | 4 |
| unpurged, seeds 42–46 | Ridge-Base | 3 | 9.301 | 9.428 | 0.1275 | 0.351 | 0.3474 | 0 | 23 | 25 | 1 | 5 | 2 | 2 | 5 |
| unpurged, seeds 42–46 | Ridge-Base | 4 | 3.215 | 3.215 | 0 | 0.4578 | 0.4578 | 0 | 25 | 25 | 0 | 0 | 0 | 0 | 0 |
| unpurged, seeds 42–46 | Ridge-Base | 5 | 3.788 | 3.788 | 0 | 0.5997 | 0.5997 | 0 | 25 | 25 | 0 | 10 | 0 | 0 | 10 |
| unpurged, seeds 42–46 | Ridge-Eng | 1 | 1.924 | 1.924 | 0 | 0.918 | 0.918 | 0 | 25 | 25 | 4 | 0 | 0 | 0 | 0 |
| unpurged, seeds 42–46 | Ridge-Eng | 2 | 0.9652 | 0.9652 | 0 | 0.8701 | 0.8701 | 0 | 25 | 25 | 0 | 0 | 0 | 0 | 0 |
| unpurged, seeds 42–46 | Ridge-Eng | 3 | 5.754 | 5.754 | 0 | 0.6428 | 0.6428 | 0 | 25 | 25 | 0 | 3 | 0 | 0 | 3 |
| unpurged, seeds 42–46 | Ridge-Eng | 4 | 1.998 | 1.998 | 0 | 0.5751 | 0.5751 | 0 | 25 | 25 | 10 | 0 | 0 | 0 | 0 |
| unpurged, seeds 42–46 | Ridge-Eng | 5 | 2.477 | 2.477 | 0 | 0.8572 | 0.8572 | 0 | 25 | 25 | 0 | 4 | 0 | 0 | 4 |
| purged, seeds 42–46 | Ridge-Base | 1 | 3.977 | 3.977 | 0 | 0.6544 | 0.6544 | 0 | 25 | 25 | 0 | 1 | 0 | 0 | 1 |
| purged, seeds 42–46 | Ridge-Base | 2 | 2.22 | 2.22 | 0 | 0.6257 | 0.6257 | 0 | 25 | 25 | 0 | 0 | 0 | 0 | 0 |
| purged, seeds 42–46 | Ridge-Base | 4 | 3.34 | 3.34 | 0 | 0.4362 | 0.4362 | 0 | 25 | 25 | 0 | 0 | 0 | 0 | 0 |
| purged, seeds 42–46 | Ridge-Base | 5 | 4.269 | 4.269 | 0 | 0.5413 | 0.5413 | 0 | 25 | 25 | 0 | 5 | 0 | 0 | 5 |
| purged, seeds 42–46 | Ridge-Eng | 1 | 2.714 | 2.728 | 0.0144 | 0.8572 | 0.8575 | 0 | 24 | 25 | 1 | 3 | 1 | 0 | 3 |
| purged, seeds 42–46 | Ridge-Eng | 2 | 1.359 | 1.359 | 0 | 0.8714 | 0.8714 | 0 | 25 | 25 | 0 | 4 | 0 | 0 | 4 |
| purged, seeds 42–46 | Ridge-Eng | 4 | 2.071 | 2.075 | 0.0044 | 0.5877 | 0.586 | 0 | 24 | 25 | 18 | 0 | 1 | 0 | 0 |
| purged, seeds 42–46 | Ridge-Eng | 5 | 2.98 | 2.98 | 0 | 0.836 | 0.836 | 0 | 25 | 25 | 0 | 0 | 0 | 0 | 0 |

## Metrics per sector (mean ± SD over seeds)

| protocol | metric | config | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|
| confirmation, seeds 47–51 | Accuracy | E | 0.9636 ± 0.0011 | 0.9591 ± 0.004 | 0.8306 ± 0.02 | 0.9118 ± 0.0056 | 0.9706 ± 0.0011 |
| confirmation, seeds 47–51 | Accuracy | ENS | 0.9654 ± 0.0041 | 0.9649 ± 0.0041 | 0.8184 ± 0.023 | 0.9096 ± 0.0035 | 0.9726 ± 0.0018 |
| confirmation, seeds 47–51 | Accuracy | Persist-24h | 0.9521 ± 9.8e-06 | 0.937 ± 1.2e-05 | 0.3794 ± 0.0056 | 0.8743 ± 0.00013 | 0.9392 ± 7e-05 |
| confirmation, seeds 47–51 | Accuracy | Persist-Last | 0.7798 ± 2.1e-05 | 0.8784 ± 0.0012 | 0.3886 ± 0.0047 | 0.6786 ± 0.00095 | 0.8018 ± 7.4e-05 |
| confirmation, seeds 47–51 | F1_macro | E | 0.9614 ± 0.0014 | 0.9161 ± 0.011 | 0.726 ± 0.02 | 0.8212 ± 0.0046 | 0.9728 ± 0.0011 |
| confirmation, seeds 47–51 | F1_macro | ENS | 0.9632 ± 0.0039 | 0.9277 ± 0.0099 | 0.7088 ± 0.02 | 0.8232 ± 0.004 | 0.975 ± 0.0017 |
| confirmation, seeds 47–51 | F1_macro | Persist-24h | 0.8963 ± 0.0042 | 0.8453 ± 3.9e-05 | 0.2612 ± 0.005 | 0.5959 ± 0.00048 | 0.9427 ± 8.5e-07 |
| confirmation, seeds 47–51 | F1_macro | Persist-Last | 0.5274 ± 0.0013 | 0.5968 ± 0.0012 | 0.2822 ± 0.002 | 0.3898 ± 0.00069 | 0.4945 ± 5e-05 |
| confirmation, seeds 47–51 | MAE | E | 0.839 ± 0.092 | 0.5209 ± 0.0043 | 2.981 ± 0.16 | 1.321 ± 0.048 | 1.253 ± 0.097 |
| confirmation, seeds 47–51 | MAE | ENS | 0.7536 ± 0.11 | 0.5203 ± 0.018 | 3.099 ± 0.19 | 1.251 ± 0.066 | 1.175 ± 0.078 |
| confirmation, seeds 47–51 | MAE | Persist-24h | 1.378 ± 0.00031 | 1.049 ± 0.0023 | 12.49 ± 0.099 | 1.791 ± 0.012 | 2.193 ± 0.0019 |
| confirmation, seeds 47–51 | MAE | Persist-Last | 3.307 ± 0.00026 | 1.953 ± 0.0021 | 13.28 ± 0.1 | 3.197 ± 0.0094 | 4.075 ± 0.00093 |
| confirmation, seeds 47–51 | R2 | E | 0.9776 ± 0.0029 | 0.9853 ± 0.00065 | 0.8573 ± 0.025 | 0.9207 ± 0.032 | 0.9891 ± 0.0035 |
| confirmation, seeds 47–51 | R2 | ENS | 0.9862 ± 0.0032 | 0.9861 ± 0.0022 | 0.8396 ± 0.028 | 0.9325 ± 0.029 | 0.9926 ± 0.0018 |
| confirmation, seeds 47–51 | R2 | Persist-24h | 0.9386 ± 0.00056 | 0.9554 ± 0.00047 | -1.395 ± 0.066 | 0.8073 ± 0.091 | 0.9626 ± 0.00097 |
| confirmation, seeds 47–51 | R2 | Persist-Last | 0.8164 ± 0.001 | 0.8957 ± 0.00057 | -1.621 ± 0.054 | 0.6454 ± 0.15 | 0.9322 ± 0.001 |
| confirmation, seeds 47–51 | RMSE | E | 1.91 ± 0.15 | 1.302 ± 0.019 | 3.745 ± 0.19 | 2.296 ± 0.035 | 2.233 ± 0.13 |
| confirmation, seeds 47–51 | RMSE | ENS | 1.586 ± 0.19 | 1.294 ± 0.064 | 3.898 ± 0.2 | 2.126 ± 0.033 | 2.031 ± 0.22 |
| confirmation, seeds 47–51 | RMSE | Persist-24h | 3.419 ± 0.02 | 2.626 ± 0.00099 | 15.12 ± 0.093 | 3.581 ± 0.025 | 4.414 ± 0.026 |
| confirmation, seeds 47–51 | RMSE | Persist-Last | 6.138 ± 0.0059 | 4.191 ± 0.0005 | 16.27 ± 0.088 | 5.098 ± 0.0046 | 6.368 ± 0.0073 |
| purged, seeds 42–46 | Accuracy | E | 0.9568 ± 0.002 | 0.9257 ± 0.0045 |  | 0.8145 ± 0.0051 | 0.8805 ± 0.0063 |
| purged, seeds 42–46 | Accuracy | E-RL | 0.9387 ± 0.0029 | 0.9327 ± 0.0013 |  | 0.8157 ± 0.0099 | 0.915 ± 0.0032 |
| purged, seeds 42–46 | Accuracy | E-res | 0.9412 ± 0.00067 | 0.9199 ± 0.0039 |  | 0.8659 ± 0.0028 | 0.9412 ± 0.0021 |
| purged, seeds 42–46 | Accuracy | ENS | 0.9312 ± 0.023 | 0.9296 ± 0.0042 |  | 0.8 ± 0.022 | 0.9048 ± 0.013 |
| purged, seeds 42–46 | Accuracy | Persist-24h | 0.9521 ± 1.1e-05 | 0.937 ± 1.5e-05 |  | 0.8742 ± 0.00013 | 0.9392 ± 7e-05 |
| purged, seeds 42–46 | Accuracy | Persist-Last | 0.7799 ± 5.3e-05 | 0.8787 ± 0.00097 |  | 0.6786 ± 0.00097 | 0.8018 ± 3.8e-05 |
| purged, seeds 42–46 | Accuracy | Ridge-Base | 0.8227 ± 0.031 | 0.8638 ± 0.0018 |  | 0.7104 ± 0.0047 | 0.8234 ± 0.0051 |
| purged, seeds 42–46 | Accuracy | Ridge-Eng | 0.8907 ± 0.023 | 0.905 ± 0.015 |  | 0.83 ± 0.0084 | 0.8758 ± 0.017 |
| purged, seeds 42–46 | F1_macro | E | 0.9558 ± 0.002 | 0.8461 ± 0.02 |  | 0.6103 ± 0.0069 | 0.8779 ± 0.0087 |
| purged, seeds 42–46 | F1_macro | E-RL | 0.9295 ± 0.0035 | 0.8072 ± 0.021 |  | 0.6318 ± 0.018 | 0.9182 ± 0.0029 |
| purged, seeds 42–46 | F1_macro | E-res | 0.9322 ± 0.00062 | 0.819 ± 0.0097 |  | 0.5281 ± 0.0058 | 0.9447 ± 0.0021 |
| purged, seeds 42–46 | F1_macro | ENS | 0.9299 ± 0.025 | 0.8639 ± 0.02 |  | 0.5884 ± 0.013 | 0.906 ± 0.013 |
| purged, seeds 42–46 | F1_macro | Persist-24h | 0.8938 ± 0.0031 | 0.8453 ± 3.8e-05 |  | 0.5955 ± 0.00055 | 0.9427 ± 8.5e-07 |
| purged, seeds 42–46 | F1_macro | Persist-Last | 0.5243 ± 0.00051 | 0.5968 ± 0.0013 |  | 0.3892 ± 0.00051 | 0.4945 ± 6.3e-05 |
| purged, seeds 42–46 | F1_macro | Ridge-Base | 0.6544 ± 0.025 | 0.6257 ± 0.0035 |  | 0.4362 ± 0.0039 | 0.5413 ± 0.016 |
| purged, seeds 42–46 | F1_macro | Ridge-Eng | 0.8575 ± 0.052 | 0.8714 ± 0.02 |  | 0.586 ± 0.032 | 0.836 ± 0.018 |
| purged, seeds 42–46 | MAE | E | 1.689 ± 0.21 | 0.7907 ± 0.047 |  | 1.936 ± 0.028 | 2.377 ± 0.24 |
| purged, seeds 42–46 | MAE | E-RL | 1.547 ± 0.045 | 1.046 ± 0.018 |  | 1.836 ± 0.025 | 1.949 ± 0.088 |
| purged, seeds 42–46 | MAE | E-res | 1.334 ± 0.043 | 1.003 ± 0.093 |  | 1.811 ± 0.021 | 1.98 ± 0.054 |
| purged, seeds 42–46 | MAE | ENS | 2.013 ± 0.37 | 0.81 ± 0.044 |  | 1.988 ± 0.082 | 2.026 ± 0.098 |
| purged, seeds 42–46 | MAE | Persist-24h | 1.379 ± 0.00038 | 1.053 ± 0.002 |  | 1.791 ± 0.01 | 2.192 ± 0.003 |
| purged, seeds 42–46 | MAE | Persist-Last | 3.307 ± 0.00022 | 1.953 ± 0.001 |  | 3.198 ± 0.0079 | 4.074 ± 0.0015 |
| purged, seeds 42–46 | MAE | Ridge-Base | 3.977 ± 0.35 | 2.22 ± 0.1 |  | 3.34 ± 0.048 | 4.27 ± 0.048 |
| purged, seeds 42–46 | MAE | Ridge-Eng | 2.728 ± 0.51 | 1.359 ± 0.1 |  | 2.075 ± 0.013 | 2.98 ± 0.21 |
| purged, seeds 42–46 | R2 | E | 0.9294 ± 0.012 | 0.9757 ± 0.0018 |  | 0.9109 ± 0.0034 | 0.958 ± 0.0092 |
| purged, seeds 42–46 | R2 | E-RL | 0.9322 ± 0.0032 | 0.9603 ± 0.0013 |  | 0.9017 ± 0.0015 | 0.9662 ± 0.0024 |
| purged, seeds 42–46 | R2 | E-res | 0.939 ± 0.0022 | 0.9597 ± 0.0078 |  | 0.8725 ± 0.0053 | 0.9623 ± 0.0023 |
| purged, seeds 42–46 | R2 | ENS | 0.8993 ± 0.035 | 0.9754 ± 0.0031 |  | 0.9132 ± 0.0074 | 0.9703 ± 0.0025 |
| purged, seeds 42–46 | R2 | Persist-24h | 0.939 ± 0.0005 | 0.9557 ± 0.00042 |  | 0.871 ± 0.0049 | 0.9618 ± 0.0011 |
| purged, seeds 42–46 | R2 | Persist-Last | 0.8172 ± 0.00087 | 0.8962 ± 0.00055 |  | 0.7499 ± 0.0051 | 0.933 ± 0.0013 |
| purged, seeds 42–46 | R2 | Ridge-Base | 0.7602 ± 0.053 | 0.9166 ± 0.0099 |  | 0.7808 ± 0.011 | 0.8561 ± 0.0095 |
| purged, seeds 42–46 | R2 | Ridge-Eng | 0.8086 ± 0.074 | 0.9615 ± 0.0046 |  | 0.903 ± 0.0018 | 0.8068 ± 0.1 |
| purged, seeds 42–46 | RMSE | E | 3.709 ± 0.31 | 1.833 ± 0.062 |  | 3.005 ± 0.026 | 4.496 ± 0.33 |
| purged, seeds 42–46 | RMSE | E-RL | 3.554 ± 0.12 | 2.32 ± 0.028 |  | 3.193 ± 0.029 | 3.966 ± 0.096 |
| purged, seeds 42–46 | RMSE | E-res | 3.452 ± 0.074 | 2.425 ± 0.17 |  | 3.559 ± 0.024 | 4.268 ± 0.058 |
| purged, seeds 42–46 | RMSE | ENS | 4.27 ± 0.57 | 1.821 ± 0.082 |  | 2.967 ± 0.089 | 3.906 ± 0.14 |
| purged, seeds 42–46 | RMSE | Persist-24h | 3.43 ± 0.013 | 2.627 ± 0.0011 |  | 3.582 ± 0.024 | 4.413 ± 0.032 |
| purged, seeds 42–46 | RMSE | Persist-Last | 6.143 ± 0.0056 | 4.192 ± 0.00073 |  | 5.099 ± 0.005 | 6.372 ± 0.0092 |
| purged, seeds 42–46 | RMSE | Ridge-Base | 6.705 ± 0.61 | 3.624 ± 0.15 |  | 4.802 ± 0.058 | 8.138 ± 0.12 |
| purged, seeds 42–46 | RMSE | Ridge-Eng | 5.404 ± 0.83 | 2.438 ± 0.14 |  | 3.192 ± 0.0063 | 7.489 ± 1.4 |
| unpurged, seeds 42–46 | Accuracy | E | 0.9641 ± 0.0039 | 0.9604 ± 0.0032 | 0.8178 ± 0.0073 | 0.916 ± 0.0039 | 0.9686 ± 0.0049 |
| unpurged, seeds 42–46 | Accuracy | E-RL | 0.9464 ± 0.0021 | 0.9304 ± 0.0016 | 0.7224 ± 0.023 | 0.8752 ± 0.0034 | 0.9589 ± 0.0052 |
| unpurged, seeds 42–46 | Accuracy | E-res | 0.9488 ± 0.0066 | 0.9279 ± 0.0026 | 0.6669 ± 0.026 | 0.8824 ± 0.0019 | 0.9568 ± 0.0041 |
| unpurged, seeds 42–46 | Accuracy | ENS | 0.9661 ± 0.0062 | 0.9633 ± 0.0042 | 0.807 ± 0.012 | 0.9104 ± 0.0029 | 0.9734 ± 0.00049 |
| unpurged, seeds 42–46 | Accuracy | Persist-24h | 0.9521 ± 1.1e-05 | 0.937 ± 1.5e-05 | 0.3814 ± 0.0049 | 0.8742 ± 0.00013 | 0.9392 ± 7e-05 |
| unpurged, seeds 42–46 | Accuracy | Persist-Last | 0.7799 ± 5.3e-05 | 0.8787 ± 0.00097 | 0.3903 ± 0.0037 | 0.6786 ± 0.00097 | 0.8018 ± 3.8e-05 |
| unpurged, seeds 42–46 | Accuracy | Ridge-Base | 0.8709 ± 0.03 | 0.8438 ± 0.00058 | 0.5474 ± 0.017 | 0.7311 ± 0.001 | 0.842 ± 0.00091 |
| unpurged, seeds 42–46 | Accuracy | Ridge-Eng | 0.9254 ± 0.01 | 0.9112 ± 0.0023 | 0.7743 ± 0.0061 | 0.8548 ± 0.0025 | 0.9214 ± 0.0008 |
| unpurged, seeds 42–46 | F1_macro | E | 0.9615 ± 0.0039 | 0.9216 ± 0.0077 | 0.7104 ± 0.0097 | 0.8242 ± 0.0053 | 0.9704 ± 0.0052 |
| unpurged, seeds 42–46 | F1_macro | E-RL | 0.9376 ± 0.0026 | 0.8242 ± 0.0024 | 0.5959 ± 0.012 | 0.7196 ± 0.0053 | 0.9612 ± 0.0054 |
| unpurged, seeds 42–46 | F1_macro | E-res | 0.9439 ± 0.0078 | 0.8165 ± 0.0049 | 0.5317 ± 0.0066 | 0.5939 ± 0.0039 | 0.8782 ± 0.037 |
| unpurged, seeds 42–46 | F1_macro | ENS | 0.9635 ± 0.0057 | 0.9255 ± 0.011 | 0.695 ± 0.012 | 0.8241 ± 0.0044 | 0.9757 ± 0.00047 |
| unpurged, seeds 42–46 | F1_macro | Persist-24h | 0.8938 ± 0.0031 | 0.8453 ± 3.8e-05 | 0.2603 ± 0.0052 | 0.5955 ± 0.00055 | 0.9427 ± 8.5e-07 |
| unpurged, seeds 42–46 | F1_macro | Persist-Last | 0.5243 ± 0.00051 | 0.5968 ± 0.0013 | 0.2819 ± 0.0022 | 0.3892 ± 0.00051 | 0.4945 ± 6.3e-05 |
| unpurged, seeds 42–46 | F1_macro | Ridge-Base | 0.634 ± 0.015 | 0.666 ± 0.0032 | 0.3474 ± 0.023 | 0.4578 ± 0.0023 | 0.5997 ± 0.014 |
| unpurged, seeds 42–46 | F1_macro | Ridge-Eng | 0.918 ± 0.01 | 0.8701 ± 0.0036 | 0.6428 ± 0.031 | 0.5751 ± 0.017 | 0.8572 ± 0.00062 |
| unpurged, seeds 42–46 | MAE | E | 0.7512 ± 0.11 | 0.503 ± 0.015 | 3.091 ± 0.16 | 1.309 ± 0.044 | 1.384 ± 0.13 |
| unpurged, seeds 42–46 | MAE | E-RL | 1.083 ± 0.15 | 0.7612 ± 0.011 | 5.107 ± 0.33 | 1.501 ± 0.036 | 1.549 ± 0.15 |
| unpurged, seeds 42–46 | MAE | E-res | 0.9859 ± 0.1 | 0.7858 ± 0.021 | 6.71 ± 0.44 | 1.575 ± 0.039 | 1.674 ± 0.13 |
| unpurged, seeds 42–46 | MAE | ENS | 0.7179 ± 0.11 | 0.492 ± 0.013 | 3.138 ± 0.19 | 1.225 ± 0.056 | 1.225 ± 0.089 |
| unpurged, seeds 42–46 | MAE | Persist-24h | 1.379 ± 0.00038 | 1.053 ± 0.002 | 12.46 ± 0.084 | 1.791 ± 0.01 | 2.192 ± 0.003 |
| unpurged, seeds 42–46 | MAE | Persist-Last | 3.307 ± 0.00022 | 1.953 ± 0.001 | 13.25 ± 0.078 | 3.198 ± 0.0079 | 4.074 ± 0.0015 |
| unpurged, seeds 42–46 | MAE | Ridge-Base | 2.897 ± 0.2 | 1.863 ± 0.037 | 9.428 ± 0.37 | 3.215 ± 0.0068 | 3.788 ± 0.025 |
| unpurged, seeds 42–46 | MAE | Ridge-Eng | 1.924 ± 0.17 | 0.9652 ± 0.013 | 5.754 ± 0.14 | 1.999 ± 0.04 | 2.477 ± 0.043 |
| unpurged, seeds 42–46 | R2 | E | 0.9831 ± 0.0066 | 0.9856 ± 0.00056 | 0.8469 ± 0.02 | 0.9461 ± 0.0024 | 0.9843 ± 0.0058 |
| unpurged, seeds 42–46 | R2 | E-RL | 0.9644 ± 0.008 | 0.9787 ± 0.0003 | 0.5719 ± 0.072 | 0.9373 ± 0.0016 | 0.9782 ± 0.0056 |
| unpurged, seeds 42–46 | R2 | E-res | 0.9752 ± 0.0059 | 0.9731 ± 0.00056 | 0.2719 ± 0.11 | 0.9188 ± 0.003 | 0.9723 ± 0.005 |
| unpurged, seeds 42–46 | R2 | ENS | 0.988 ± 0.004 | 0.9863 ± 0.0013 | 0.8333 ± 0.023 | 0.9553 ± 0.004 | 0.9907 ± 0.0031 |
| unpurged, seeds 42–46 | R2 | Persist-24h | 0.939 ± 0.0005 | 0.9557 ± 0.00042 | -1.469 ± 0.097 | 0.871 ± 0.0049 | 0.9618 ± 0.0011 |
| unpurged, seeds 42–46 | R2 | Persist-Last | 0.8172 ± 0.00087 | 0.8962 ± 0.00055 | -1.704 ± 0.095 | 0.7499 ± 0.0051 | 0.933 ± 0.0013 |
| unpurged, seeds 42–46 | R2 | Ridge-Base | 0.8976 ± 0.024 | 0.9492 ± 0.0013 | -0.1603 ± 0.064 | 0.8183 ± 0.0034 | 0.9529 ± 0.0033 |
| unpurged, seeds 42–46 | R2 | Ridge-Eng | 0.9442 ± 0.015 | 0.9779 ± 0.0009 | 0.5461 ± 0.019 | 0.9126 ± 0.0039 | 0.9321 ± 0.0042 |
| unpurged, seeds 42–46 | RMSE | E | 1.679 ± 0.28 | 1.269 ± 0.035 | 3.847 ± 0.18 | 2.272 ± 0.012 | 2.408 ± 0.19 |
| unpurged, seeds 42–46 | RMSE | E-RL | 2.42 ± 0.28 | 1.714 ± 0.014 | 6.523 ± 0.44 | 2.51 ± 0.028 | 2.999 ± 0.25 |
| unpurged, seeds 42–46 | RMSE | E-res | 2.192 ± 0.24 | 1.94 ± 0.028 | 8.393 ± 0.5 | 2.781 ± 0.022 | 3.349 ± 0.21 |
| unpurged, seeds 42–46 | RMSE | ENS | 1.489 ± 0.22 | 1.257 ± 0.03 | 3.943 ± 0.19 | 2.091 ± 0.049 | 2.174 ± 0.25 |
| unpurged, seeds 42–46 | RMSE | Persist-24h | 3.43 ± 0.013 | 2.627 ± 0.0011 | 15.07 ± 0.074 | 3.582 ± 0.024 | 4.413 ± 0.032 |
| unpurged, seeds 42–46 | RMSE | Persist-Last | 6.143 ± 0.0056 | 4.192 ± 0.00073 | 16.27 ± 0.073 | 5.099 ± 0.005 | 6.372 ± 0.0092 |
| unpurged, seeds 42–46 | RMSE | Ridge-Base | 4.466 ± 0.34 | 2.798 ± 0.021 | 10.95 ± 0.36 | 4.374 ± 0.0086 | 5.422 ± 0.15 |
| unpurged, seeds 42–46 | RMSE | Ridge-Eng | 3.248 ± 0.32 | 1.839 ± 0.034 | 7.117 ± 0.13 | 2.961 ± 0.035 | 5.152 ± 0.12 |

## Beats (lower mean MAE AND better in ≥ 20 of 25 seed–fold pairs): sectors beaten

| comparison | protocol | model | baseline | sectors | beaten | not_beaten |
|---|---|---|---|---|---|---|
| E vs arm | purged, seeds 42–46 | E | E-RL | 4 | 1 | 1, 4, 5 |
| E vs arm | purged, seeds 42–46 | E | E-res | 4 | 1 | 1, 4, 5 |
| E vs arm | unpurged, seeds 42–46 | E | E-RL | 5 | 5 | — |
| E vs arm | unpurged, seeds 42–46 | E | E-res | 5 | 5 | — |
| Persist-24h vs model | purged, seeds 42–46 | Persist-24h | A | 4 | 3 | 2 |
| Persist-24h vs model | purged, seeds 42–46 | Persist-24h | B | 4 | 3 | 2 |
| Persist-24h vs model | purged, seeds 42–46 | Persist-24h | E | 4 | 0 | 1, 2, 4, 5 |
| Persist-24h vs model | purged, seeds 42–46 | Persist-24h | E-RL | 4 | 0 | 1, 2, 4, 5 |
| Persist-24h vs model | purged, seeds 42–46 | Persist-24h | E-res | 4 | 0 | 1, 2, 4, 5 |
| Persist-24h vs model | purged, seeds 42–46 | Persist-24h | ENS | 4 | 1 | 2, 4, 5 |
| Persist-24h vs model | unpurged, seeds 42–46 | Persist-24h | E-RL | 5 | 0 | 1, 2, 3, 4, 5 |
| Persist-24h vs model | unpurged, seeds 42–46 | Persist-24h | E-res | 5 | 0 | 1, 2, 3, 4, 5 |
| arm vs E | purged, seeds 42–46 | E-RL | E | 4 | 1 | 1, 2, 4 |
| arm vs E | purged, seeds 42–46 | E-res | E | 4 | 1 | 2, 4, 5 |
| arm vs E | unpurged, seeds 42–46 | E-RL | E | 5 | 0 | 1, 2, 3, 4, 5 |
| arm vs E | unpurged, seeds 42–46 | E-res | E | 5 | 0 | 1, 2, 3, 4, 5 |
| arm vs arm | purged, seeds 42–46 | E-RL | E-res | 4 | 0 | 1, 2, 4, 5 |
| arm vs arm | purged, seeds 42–46 | E-res | E-RL | 4 | 1 | 2, 4, 5 |
| arm vs arm | unpurged, seeds 42–46 | E-RL | E-res | 5 | 1 | 1, 2, 4, 5 |
| arm vs arm | unpurged, seeds 42–46 | E-res | E-RL | 5 | 0 | 1, 2, 3, 4, 5 |
| model vs baseline | confirmation, seeds 47–51 | A | Persist-24h | 5 | 4 | 4 |
| model vs baseline | confirmation, seeds 47–51 | A | Persist-Last | 5 | 5 | — |
| model vs baseline | confirmation, seeds 47–51 | B | Persist-24h | 5 | 5 | — |
| model vs baseline | confirmation, seeds 47–51 | B | Persist-Last | 5 | 5 | — |
| model vs baseline | confirmation, seeds 47–51 | E | Persist-24h | 5 | 5 | — |
| model vs baseline | confirmation, seeds 47–51 | E | Persist-Last | 5 | 5 | — |
| model vs baseline | confirmation, seeds 47–51 | ENS | Persist-24h | 5 | 5 | — |
| model vs baseline | confirmation, seeds 47–51 | ENS | Persist-Last | 5 | 5 | — |
| model vs baseline | purged, seeds 42–46 | A | Persist-24h | 4 | 0 | 1, 2, 4, 5 |
| model vs baseline | purged, seeds 42–46 | A | Persist-Last | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | A | Ridge-Base | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | A | Ridge-Eng | 4 | 1 | 1, 4, 5 |
| model vs baseline | purged, seeds 42–46 | B | Persist-24h | 4 | 0 | 1, 2, 4, 5 |
| model vs baseline | purged, seeds 42–46 | B | Persist-Last | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | B | Ridge-Base | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | B | Ridge-Eng | 4 | 1 | 1, 4, 5 |
| model vs baseline | purged, seeds 42–46 | E | Persist-24h | 4 | 1 | 1, 4, 5 |
| model vs baseline | purged, seeds 42–46 | E | Persist-Last | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | E | Ridge-Base | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | E | Ridge-Eng | 4 | 3 | 4 |
| model vs baseline | purged, seeds 42–46 | E-RL | Persist-24h | 4 | 1 | 1, 2, 4 |
| model vs baseline | purged, seeds 42–46 | E-RL | Persist-Last | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | E-RL | Ridge-Base | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | E-RL | Ridge-Eng | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | E-res | Persist-24h | 4 | 2 | 1, 4 |
| model vs baseline | purged, seeds 42–46 | E-res | Persist-Last | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | E-res | Ridge-Base | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | E-res | Ridge-Eng | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | ENS | Persist-24h | 4 | 1 | 1, 4, 5 |
| model vs baseline | purged, seeds 42–46 | ENS | Persist-Last | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | ENS | Ridge-Base | 4 | 4 | — |
| model vs baseline | purged, seeds 42–46 | ENS | Ridge-Eng | 4 | 2 | 1, 4 |
| model vs baseline | unpurged, seeds 42–46 | A | Persist-24h | 5 | 4 | 4 |
| model vs baseline | unpurged, seeds 42–46 | A | Persist-Last | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | A | Ridge-Base | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | A | Ridge-Eng | 5 | 3 | 3, 4 |
| model vs baseline | unpurged, seeds 42–46 | B | Persist-24h | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | B | Persist-Last | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | B | Ridge-Base | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | B | Ridge-Eng | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | C | Persist-24h | 5 | 4 | 5 |
| model vs baseline | unpurged, seeds 42–46 | C | Persist-Last | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | C | Ridge-Base | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | C | Ridge-Eng | 5 | 4 | 3 |
| model vs baseline | unpurged, seeds 42–46 | D | Persist-24h | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | D | Persist-Last | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | D | Ridge-Base | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | D | Ridge-Eng | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E | Persist-24h | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E | Persist-Last | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E | Ridge-Base | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E | Ridge-Eng | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E-RL | Persist-24h | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E-RL | Persist-Last | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E-RL | Ridge-Base | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E-RL | Ridge-Eng | 5 | 4 | 3 |
| model vs baseline | unpurged, seeds 42–46 | E-res | Persist-24h | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E-res | Persist-Last | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E-res | Ridge-Base | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | E-res | Ridge-Eng | 5 | 4 | 3 |
| model vs baseline | unpurged, seeds 42–46 | ENS | Persist-24h | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | ENS | Persist-Last | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | ENS | Ridge-Base | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | ENS | Ridge-Eng | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | F | Persist-24h | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | F | Persist-Last | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | F | Ridge-Base | 5 | 5 | — |
| model vs baseline | unpurged, seeds 42–46 | F | Ridge-Eng | 5 | 5 | — |

## Beats, per sector

| protocol | sector | model | baseline | MAE model | MAE baseline | pairs better | pairs | lower mean MAE | better in >= 20 | beats | comparison |
|---|---|---|---|---|---|---|---|---|---|---|---|
| unpurged, seeds 42–46 | 1 | A | Persist-Last | 1.137 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | A | Persist-24h | 1.137 | 1.379 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | A | Ridge-Base | 1.137 | 2.897 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | A | Ridge-Eng | 1.137 | 1.924 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | B | Persist-Last | 0.7924 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | B | Persist-24h | 0.7924 | 1.379 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | B | Ridge-Base | 0.7924 | 2.897 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | B | Ridge-Eng | 0.7924 | 1.924 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | C | Persist-Last | 1.041 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | C | Persist-24h | 1.041 | 1.379 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | C | Ridge-Base | 1.041 | 2.897 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | C | Ridge-Eng | 1.041 | 1.924 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | D | Persist-Last | 0.8054 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | D | Persist-24h | 0.8054 | 1.379 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | D | Ridge-Base | 0.8054 | 2.897 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | D | Ridge-Eng | 0.8054 | 1.924 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E | Persist-Last | 0.7512 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E | Persist-24h | 0.7512 | 1.379 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E | Ridge-Base | 0.7512 | 2.897 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E | Ridge-Eng | 0.7512 | 1.924 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | F | Persist-Last | 0.7641 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | F | Persist-24h | 0.7641 | 1.379 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | F | Ridge-Base | 0.7641 | 2.897 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | F | Ridge-Eng | 0.7641 | 1.924 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | ENS | Persist-Last | 0.7179 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | ENS | Persist-24h | 0.7179 | 1.379 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | ENS | Ridge-Base | 0.7179 | 2.897 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | ENS | Ridge-Eng | 0.7179 | 1.924 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E-res | Persist-Last | 0.9859 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E-res | Persist-24h | 0.9859 | 1.379 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E-res | Ridge-Base | 0.9859 | 2.897 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E-res | Ridge-Eng | 0.9859 | 1.924 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E-RL | Persist-Last | 1.083 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E-RL | Persist-24h | 1.083 | 1.379 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E-RL | Ridge-Base | 1.083 | 2.897 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E-RL | Ridge-Eng | 1.083 | 1.924 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | A | Persist-Last | 0.7507 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | A | Persist-24h | 0.7507 | 1.053 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | A | Ridge-Base | 0.7507 | 1.863 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | A | Ridge-Eng | 0.7507 | 0.9652 | 20 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | B | Persist-Last | 0.5383 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | B | Persist-24h | 0.5383 | 1.053 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | B | Ridge-Base | 0.5383 | 1.863 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | B | Ridge-Eng | 0.5383 | 0.9652 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | C | Persist-Last | 0.6622 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | C | Persist-24h | 0.6622 | 1.053 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | C | Ridge-Base | 0.6622 | 1.863 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | C | Ridge-Eng | 0.6622 | 0.9652 | 20 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | D | Persist-Last | 0.5148 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | D | Persist-24h | 0.5148 | 1.053 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | D | Ridge-Base | 0.5148 | 1.863 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | D | Ridge-Eng | 0.5148 | 0.9652 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E | Persist-Last | 0.503 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E | Persist-24h | 0.503 | 1.053 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E | Ridge-Base | 0.503 | 1.863 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E | Ridge-Eng | 0.503 | 0.9652 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | F | Persist-Last | 0.5464 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | F | Persist-24h | 0.5464 | 1.053 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | F | Ridge-Base | 0.5464 | 1.863 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | F | Ridge-Eng | 0.5464 | 0.9652 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | ENS | Persist-Last | 0.492 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | ENS | Persist-24h | 0.492 | 1.053 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | ENS | Ridge-Base | 0.492 | 1.863 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | ENS | Ridge-Eng | 0.492 | 0.9652 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E-res | Persist-Last | 0.7858 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E-res | Persist-24h | 0.7858 | 1.053 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E-res | Ridge-Base | 0.7858 | 1.863 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E-res | Ridge-Eng | 0.7858 | 0.9652 | 20 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E-RL | Persist-Last | 0.7612 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E-RL | Persist-24h | 0.7612 | 1.053 | 23 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E-RL | Ridge-Base | 0.7612 | 1.863 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 2 | E-RL | Ridge-Eng | 0.7612 | 0.9652 | 20 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | A | Persist-Last | 5.183 | 13.25 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | A | Persist-24h | 5.183 | 12.46 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | A | Ridge-Base | 5.183 | 9.428 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | A | Ridge-Eng | 5.183 | 5.754 | 18 | 25 | True | False | False | model vs baseline |
| unpurged, seeds 42–46 | 3 | B | Persist-Last | 3.562 | 13.25 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | B | Persist-24h | 3.562 | 12.46 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | B | Ridge-Base | 3.562 | 9.428 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | B | Ridge-Eng | 3.562 | 5.754 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | C | Persist-Last | 4.64 | 13.25 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | C | Persist-24h | 4.64 | 12.46 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | C | Ridge-Base | 4.64 | 9.428 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | C | Ridge-Eng | 4.64 | 5.754 | 18 | 25 | True | False | False | model vs baseline |
| unpurged, seeds 42–46 | 3 | D | Persist-Last | 2.764 | 13.25 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | D | Persist-24h | 2.764 | 12.46 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | D | Ridge-Base | 2.764 | 9.428 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | D | Ridge-Eng | 2.764 | 5.754 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E | Persist-Last | 3.091 | 13.25 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E | Persist-24h | 3.091 | 12.46 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E | Ridge-Base | 3.091 | 9.428 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E | Ridge-Eng | 3.091 | 5.754 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | F | Persist-Last | 3.548 | 13.25 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | F | Persist-24h | 3.548 | 12.46 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | F | Ridge-Base | 3.548 | 9.428 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | F | Ridge-Eng | 3.548 | 5.754 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | ENS | Persist-Last | 3.138 | 13.25 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | ENS | Persist-24h | 3.138 | 12.46 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | ENS | Ridge-Base | 3.138 | 9.428 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | ENS | Ridge-Eng | 3.138 | 5.754 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E-res | Persist-Last | 6.71 | 13.25 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E-res | Persist-24h | 6.71 | 12.46 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E-res | Ridge-Base | 6.71 | 9.428 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E-res | Ridge-Eng | 6.71 | 5.754 | 8 | 25 | False | False | False | model vs baseline |
| unpurged, seeds 42–46 | 3 | E-RL | Persist-Last | 5.107 | 13.25 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E-RL | Persist-24h | 5.107 | 12.46 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E-RL | Ridge-Base | 5.107 | 9.428 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 3 | E-RL | Ridge-Eng | 5.107 | 5.754 | 18 | 25 | True | False | False | model vs baseline |
| unpurged, seeds 42–46 | 4 | A | Persist-Last | 1.842 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | A | Persist-24h | 1.842 | 1.79 | 9 | 25 | False | False | False | model vs baseline |
| unpurged, seeds 42–46 | 4 | A | Ridge-Base | 1.842 | 3.215 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | A | Ridge-Eng | 1.842 | 1.998 | 16 | 25 | True | False | False | model vs baseline |
| unpurged, seeds 42–46 | 4 | B | Persist-Last | 1.26 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | B | Persist-24h | 1.26 | 1.79 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | B | Ridge-Base | 1.26 | 3.215 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | B | Ridge-Eng | 1.26 | 1.998 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | C | Persist-Last | 1.583 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | C | Persist-24h | 1.583 | 1.79 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | C | Ridge-Base | 1.583 | 3.215 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | C | Ridge-Eng | 1.583 | 1.998 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | D | Persist-Last | 1.319 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | D | Persist-24h | 1.319 | 1.79 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | D | Ridge-Base | 1.319 | 3.215 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | D | Ridge-Eng | 1.319 | 1.998 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E | Persist-Last | 1.309 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E | Persist-24h | 1.309 | 1.79 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E | Ridge-Base | 1.309 | 3.215 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E | Ridge-Eng | 1.309 | 1.998 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | F | Persist-Last | 1.266 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | F | Persist-24h | 1.266 | 1.79 | 23 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | F | Ridge-Base | 1.266 | 3.215 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | F | Ridge-Eng | 1.266 | 1.998 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | ENS | Persist-Last | 1.225 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | ENS | Persist-24h | 1.225 | 1.79 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | ENS | Ridge-Base | 1.225 | 3.215 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | ENS | Ridge-Eng | 1.225 | 1.998 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E-res | Persist-Last | 1.575 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E-res | Persist-24h | 1.575 | 1.79 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E-res | Ridge-Base | 1.575 | 3.215 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E-res | Ridge-Eng | 1.575 | 1.998 | 23 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E-RL | Persist-Last | 1.501 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E-RL | Persist-24h | 1.501 | 1.79 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E-RL | Ridge-Base | 1.501 | 3.215 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 4 | E-RL | Ridge-Eng | 1.501 | 1.998 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | A | Persist-Last | 1.856 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | A | Persist-24h | 1.856 | 2.192 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | A | Ridge-Base | 1.856 | 3.788 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | A | Ridge-Eng | 1.856 | 2.477 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | B | Persist-Last | 1.478 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | B | Persist-24h | 1.478 | 2.192 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | B | Ridge-Base | 1.478 | 3.788 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | B | Ridge-Eng | 1.478 | 2.477 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | C | Persist-Last | 1.862 | 4.074 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | C | Persist-24h | 1.862 | 2.192 | 19 | 25 | True | False | False | model vs baseline |
| unpurged, seeds 42–46 | 5 | C | Ridge-Base | 1.862 | 3.788 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | C | Ridge-Eng | 1.862 | 2.477 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | D | Persist-Last | 1.346 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | D | Persist-24h | 1.346 | 2.192 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | D | Ridge-Base | 1.346 | 3.788 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | D | Ridge-Eng | 1.346 | 2.477 | 23 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E | Persist-Last | 1.384 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E | Persist-24h | 1.384 | 2.192 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E | Ridge-Base | 1.384 | 3.788 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E | Ridge-Eng | 1.384 | 2.477 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | F | Persist-Last | 1.504 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | F | Persist-24h | 1.504 | 2.192 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | F | Ridge-Base | 1.504 | 3.788 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | F | Ridge-Eng | 1.504 | 2.477 | 24 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | ENS | Persist-Last | 1.225 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | ENS | Persist-24h | 1.225 | 2.192 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | ENS | Ridge-Base | 1.225 | 3.788 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | ENS | Ridge-Eng | 1.225 | 2.477 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E-res | Persist-Last | 1.674 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E-res | Persist-24h | 1.674 | 2.192 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E-res | Ridge-Base | 1.674 | 3.788 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E-res | Ridge-Eng | 1.674 | 2.477 | 20 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E-RL | Persist-Last | 1.549 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E-RL | Persist-24h | 1.549 | 2.192 | 22 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E-RL | Ridge-Base | 1.549 | 3.788 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 5 | E-RL | Ridge-Eng | 1.549 | 2.477 | 22 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | A | Persist-Last | 2.621 | 3.307 | 21 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | A | Persist-24h | 2.621 | 1.379 | 1 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 1 | A | Ridge-Base | 2.621 | 3.977 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | A | Ridge-Eng | 2.621 | 2.728 | 13 | 25 | True | False | False | model vs baseline |
| purged, seeds 42–46 | 1 | B | Persist-Last | 2.465 | 3.307 | 21 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | B | Persist-24h | 2.465 | 1.379 | 1 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 1 | B | Ridge-Base | 2.465 | 3.977 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | B | Ridge-Eng | 2.465 | 2.728 | 13 | 25 | True | False | False | model vs baseline |
| purged, seeds 42–46 | 1 | E | Persist-Last | 1.689 | 3.307 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | E | Persist-24h | 1.689 | 1.379 | 10 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 1 | E | Ridge-Base | 1.689 | 3.977 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | E | Ridge-Eng | 1.689 | 2.728 | 22 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | ENS | Persist-Last | 2.013 | 3.307 | 23 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | ENS | Persist-24h | 2.013 | 1.379 | 2 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 1 | ENS | Ridge-Base | 2.013 | 3.977 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | ENS | Ridge-Eng | 2.013 | 2.728 | 19 | 25 | True | False | False | model vs baseline |
| purged, seeds 42–46 | 1 | E-res | Persist-Last | 1.334 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | E-res | Persist-24h | 1.334 | 1.379 | 19 | 25 | True | False | False | model vs baseline |
| purged, seeds 42–46 | 1 | E-res | Ridge-Base | 1.334 | 3.977 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | E-res | Ridge-Eng | 1.334 | 2.728 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | E-RL | Persist-Last | 1.547 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | E-RL | Persist-24h | 1.547 | 1.379 | 8 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 1 | E-RL | Ridge-Base | 1.547 | 3.977 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 1 | E-RL | Ridge-Eng | 1.547 | 2.728 | 20 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | A | Persist-Last | 1.1 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | A | Persist-24h | 1.1 | 1.053 | 10 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 2 | A | Ridge-Base | 1.1 | 2.22 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | A | Ridge-Eng | 1.1 | 1.359 | 21 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | B | Persist-Last | 0.9659 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | B | Persist-24h | 0.9659 | 1.053 | 18 | 25 | True | False | False | model vs baseline |
| purged, seeds 42–46 | 2 | B | Ridge-Base | 0.9659 | 2.22 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | B | Ridge-Eng | 0.9659 | 1.359 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E | Persist-Last | 0.7907 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E | Persist-24h | 0.7907 | 1.053 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E | Ridge-Base | 0.7907 | 2.22 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E | Ridge-Eng | 0.7907 | 1.359 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | ENS | Persist-Last | 0.81 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | ENS | Persist-24h | 0.81 | 1.053 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | ENS | Ridge-Base | 0.81 | 2.22 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | ENS | Ridge-Eng | 0.81 | 1.359 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E-res | Persist-Last | 1.003 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E-res | Persist-24h | 1.003 | 1.053 | 20 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E-res | Ridge-Base | 1.003 | 2.22 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E-res | Ridge-Eng | 1.003 | 1.359 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E-RL | Persist-Last | 1.046 | 1.953 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E-RL | Persist-24h | 1.046 | 1.053 | 15 | 25 | True | False | False | model vs baseline |
| purged, seeds 42–46 | 2 | E-RL | Ridge-Base | 1.046 | 2.22 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 2 | E-RL | Ridge-Eng | 1.046 | 1.359 | 22 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | A | Persist-Last | 2.595 | 3.198 | 21 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | A | Persist-24h | 2.595 | 1.79 | 1 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 4 | A | Ridge-Base | 2.595 | 3.34 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | A | Ridge-Eng | 2.595 | 2.075 | 2 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 4 | B | Persist-Last | 2.233 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | B | Persist-24h | 2.233 | 1.79 | 4 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 4 | B | Ridge-Base | 2.233 | 3.34 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | B | Ridge-Eng | 2.233 | 2.075 | 11 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 4 | E | Persist-Last | 1.936 | 3.198 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | E | Persist-24h | 1.936 | 1.79 | 11 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 4 | E | Ridge-Base | 1.936 | 3.34 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | E | Ridge-Eng | 1.936 | 2.075 | 18 | 25 | True | False | False | model vs baseline |
| purged, seeds 42–46 | 4 | ENS | Persist-Last | 1.988 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | ENS | Persist-24h | 1.988 | 1.79 | 9 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 4 | ENS | Ridge-Base | 1.988 | 3.34 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | ENS | Ridge-Eng | 1.988 | 2.075 | 14 | 25 | True | False | False | model vs baseline |
| purged, seeds 42–46 | 4 | E-res | Persist-Last | 1.81 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | E-res | Persist-24h | 1.81 | 1.79 | 11 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 4 | E-res | Ridge-Base | 1.81 | 3.34 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | E-res | Ridge-Eng | 1.81 | 2.075 | 21 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | E-RL | Persist-Last | 1.835 | 3.198 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | E-RL | Persist-24h | 1.835 | 1.79 | 8 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 4 | E-RL | Ridge-Base | 1.835 | 3.34 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 4 | E-RL | Ridge-Eng | 1.835 | 2.075 | 22 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | A | Persist-Last | 3.096 | 4.074 | 21 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | A | Persist-24h | 3.096 | 2.192 | 2 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 5 | A | Ridge-Base | 3.096 | 4.269 | 22 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | A | Ridge-Eng | 3.096 | 2.98 | 13 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 5 | B | Persist-Last | 2.609 | 4.074 | 22 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | B | Persist-24h | 2.609 | 2.192 | 5 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 5 | B | Ridge-Base | 2.609 | 4.269 | 22 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | B | Ridge-Eng | 2.609 | 2.98 | 17 | 25 | True | False | False | model vs baseline |
| purged, seeds 42–46 | 5 | E | Persist-Last | 2.377 | 4.074 | 23 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | E | Persist-24h | 2.377 | 2.192 | 12 | 25 | False | False | False | model vs baseline |
| purged, seeds 42–46 | 5 | E | Ridge-Base | 2.377 | 4.269 | 23 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | E | Ridge-Eng | 2.377 | 2.98 | 20 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | ENS | Persist-Last | 2.026 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | ENS | Persist-24h | 2.026 | 2.192 | 15 | 25 | True | False | False | model vs baseline |
| purged, seeds 42–46 | 5 | ENS | Ridge-Base | 2.026 | 4.269 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | ENS | Ridge-Eng | 2.026 | 2.98 | 24 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | E-res | Persist-Last | 1.98 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | E-res | Persist-24h | 1.98 | 2.192 | 22 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | E-res | Ridge-Base | 1.98 | 4.269 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | E-res | Ridge-Eng | 1.98 | 2.98 | 20 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | E-RL | Persist-Last | 1.949 | 4.074 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | E-RL | Persist-24h | 1.949 | 2.192 | 21 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | E-RL | Ridge-Base | 1.949 | 4.269 | 25 | 25 | True | True | True | model vs baseline |
| purged, seeds 42–46 | 5 | E-RL | Ridge-Eng | 1.949 | 2.98 | 22 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 1 | A | Persist-Last | 1.158 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 1 | A | Persist-24h | 1.158 | 1.378 | 22 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 1 | B | Persist-Last | 0.8043 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 1 | B | Persist-24h | 0.8043 | 1.378 | 23 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 1 | E | Persist-Last | 0.839 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 1 | E | Persist-24h | 0.839 | 1.378 | 23 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 1 | ENS | Persist-Last | 0.7536 | 3.307 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 1 | ENS | Persist-24h | 0.7536 | 1.378 | 23 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 2 | A | Persist-Last | 0.758 | 1.952 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 2 | A | Persist-24h | 0.758 | 1.049 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 2 | B | Persist-Last | 0.5571 | 1.952 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 2 | B | Persist-24h | 0.5571 | 1.049 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 2 | E | Persist-Last | 0.5209 | 1.952 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 2 | E | Persist-24h | 0.5209 | 1.049 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 2 | ENS | Persist-Last | 0.5203 | 1.952 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 2 | ENS | Persist-24h | 0.5203 | 1.049 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 3 | A | Persist-Last | 4.909 | 13.28 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 3 | A | Persist-24h | 4.909 | 12.49 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 3 | B | Persist-Last | 3.563 | 13.28 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 3 | B | Persist-24h | 3.563 | 12.49 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 3 | E | Persist-Last | 2.981 | 13.28 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 3 | E | Persist-24h | 2.981 | 12.49 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 3 | ENS | Persist-Last | 3.099 | 13.28 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 3 | ENS | Persist-24h | 3.099 | 12.49 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 4 | A | Persist-Last | 1.809 | 3.197 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 4 | A | Persist-24h | 1.809 | 1.791 | 13 | 25 | False | False | False | model vs baseline |
| confirmation, seeds 47–51 | 4 | B | Persist-Last | 1.265 | 3.197 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 4 | B | Persist-24h | 1.265 | 1.791 | 24 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 4 | E | Persist-Last | 1.321 | 3.197 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 4 | E | Persist-24h | 1.321 | 1.791 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 4 | ENS | Persist-Last | 1.251 | 3.197 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 4 | ENS | Persist-24h | 1.251 | 1.791 | 24 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 5 | A | Persist-Last | 1.956 | 4.075 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 5 | A | Persist-24h | 1.956 | 2.193 | 21 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 5 | B | Persist-Last | 1.399 | 4.075 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 5 | B | Persist-24h | 1.399 | 2.193 | 24 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 5 | E | Persist-Last | 1.253 | 4.075 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 5 | E | Persist-24h | 1.253 | 2.193 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 5 | ENS | Persist-Last | 1.175 | 4.075 | 25 | 25 | True | True | True | model vs baseline |
| confirmation, seeds 47–51 | 5 | ENS | Persist-24h | 1.175 | 2.193 | 25 | 25 | True | True | True | model vs baseline |
| unpurged, seeds 42–46 | 1 | E-res | E | 0.9859 | 0.7512 | 1 | 25 | False | False | False | arm vs E |
| unpurged, seeds 42–46 | 1 | E-RL | E | 1.083 | 0.7512 | 0 | 25 | False | False | False | arm vs E |
| unpurged, seeds 42–46 | 2 | E-res | E | 0.7858 | 0.503 | 0 | 25 | False | False | False | arm vs E |
| unpurged, seeds 42–46 | 2 | E-RL | E | 0.7612 | 0.503 | 0 | 25 | False | False | False | arm vs E |
| unpurged, seeds 42–46 | 3 | E-res | E | 6.71 | 3.091 | 0 | 25 | False | False | False | arm vs E |
| unpurged, seeds 42–46 | 3 | E-RL | E | 5.107 | 3.091 | 0 | 25 | False | False | False | arm vs E |
| unpurged, seeds 42–46 | 4 | E-res | E | 1.575 | 1.309 | 0 | 25 | False | False | False | arm vs E |
| unpurged, seeds 42–46 | 4 | E-RL | E | 1.501 | 1.309 | 0 | 25 | False | False | False | arm vs E |
| unpurged, seeds 42–46 | 5 | E-res | E | 1.674 | 1.384 | 4 | 25 | False | False | False | arm vs E |
| unpurged, seeds 42–46 | 5 | E-RL | E | 1.549 | 1.384 | 5 | 25 | False | False | False | arm vs E |
| purged, seeds 42–46 | 1 | E-res | E | 1.334 | 1.689 | 20 | 25 | True | True | True | arm vs E |
| purged, seeds 42–46 | 1 | E-RL | E | 1.547 | 1.689 | 11 | 25 | True | False | False | arm vs E |
| purged, seeds 42–46 | 2 | E-res | E | 1.003 | 0.7907 | 1 | 25 | False | False | False | arm vs E |
| purged, seeds 42–46 | 2 | E-RL | E | 1.046 | 0.7907 | 0 | 25 | False | False | False | arm vs E |
| purged, seeds 42–46 | 4 | E-res | E | 1.81 | 1.936 | 15 | 25 | True | False | False | arm vs E |
| purged, seeds 42–46 | 4 | E-RL | E | 1.835 | 1.936 | 16 | 25 | True | False | False | arm vs E |
| purged, seeds 42–46 | 5 | E-res | E | 1.98 | 2.377 | 15 | 25 | True | False | False | arm vs E |
| purged, seeds 42–46 | 5 | E-RL | E | 1.949 | 2.377 | 20 | 25 | True | True | True | arm vs E |
| unpurged, seeds 42–46 | 1 | E | E-res | 0.7512 | 0.9859 | 24 | 25 | True | True | True | E vs arm |
| unpurged, seeds 42–46 | 1 | E | E-RL | 0.7512 | 1.083 | 25 | 25 | True | True | True | E vs arm |
| unpurged, seeds 42–46 | 2 | E | E-res | 0.503 | 0.7858 | 25 | 25 | True | True | True | E vs arm |
| unpurged, seeds 42–46 | 2 | E | E-RL | 0.503 | 0.7612 | 25 | 25 | True | True | True | E vs arm |
| unpurged, seeds 42–46 | 3 | E | E-res | 3.091 | 6.71 | 25 | 25 | True | True | True | E vs arm |
| unpurged, seeds 42–46 | 3 | E | E-RL | 3.091 | 5.107 | 25 | 25 | True | True | True | E vs arm |
| unpurged, seeds 42–46 | 4 | E | E-res | 1.309 | 1.575 | 25 | 25 | True | True | True | E vs arm |
| unpurged, seeds 42–46 | 4 | E | E-RL | 1.309 | 1.501 | 25 | 25 | True | True | True | E vs arm |
| unpurged, seeds 42–46 | 5 | E | E-res | 1.384 | 1.674 | 21 | 25 | True | True | True | E vs arm |
| unpurged, seeds 42–46 | 5 | E | E-RL | 1.384 | 1.549 | 20 | 25 | True | True | True | E vs arm |
| purged, seeds 42–46 | 1 | E | E-res | 1.689 | 1.334 | 5 | 25 | False | False | False | E vs arm |
| purged, seeds 42–46 | 1 | E | E-RL | 1.689 | 1.547 | 14 | 25 | False | False | False | E vs arm |
| purged, seeds 42–46 | 2 | E | E-res | 0.7907 | 1.003 | 24 | 25 | True | True | True | E vs arm |
| purged, seeds 42–46 | 2 | E | E-RL | 0.7907 | 1.046 | 25 | 25 | True | True | True | E vs arm |
| purged, seeds 42–46 | 4 | E | E-res | 1.936 | 1.81 | 10 | 25 | False | False | False | E vs arm |
| purged, seeds 42–46 | 4 | E | E-RL | 1.936 | 1.835 | 9 | 25 | False | False | False | E vs arm |
| purged, seeds 42–46 | 5 | E | E-res | 2.377 | 1.98 | 10 | 25 | False | False | False | E vs arm |
| purged, seeds 42–46 | 5 | E | E-RL | 2.377 | 1.949 | 5 | 25 | False | False | False | E vs arm |
| unpurged, seeds 42–46 | 1 | E-res | E-RL | 0.9859 | 1.083 | 15 | 25 | True | False | False | arm vs arm |
| unpurged, seeds 42–46 | 2 | E-res | E-RL | 0.7858 | 0.7612 | 8 | 25 | False | False | False | arm vs arm |
| unpurged, seeds 42–46 | 3 | E-res | E-RL | 6.71 | 5.107 | 1 | 25 | False | False | False | arm vs arm |
| unpurged, seeds 42–46 | 4 | E-res | E-RL | 1.575 | 1.501 | 7 | 25 | False | False | False | arm vs arm |
| unpurged, seeds 42–46 | 5 | E-res | E-RL | 1.674 | 1.549 | 7 | 25 | False | False | False | arm vs arm |
| purged, seeds 42–46 | 1 | E-res | E-RL | 1.334 | 1.547 | 21 | 25 | True | True | True | arm vs arm |
| purged, seeds 42–46 | 2 | E-res | E-RL | 1.003 | 1.046 | 13 | 25 | True | False | False | arm vs arm |
| purged, seeds 42–46 | 4 | E-res | E-RL | 1.81 | 1.835 | 14 | 25 | True | False | False | arm vs arm |
| purged, seeds 42–46 | 5 | E-res | E-RL | 1.98 | 1.949 | 6 | 25 | False | False | False | arm vs arm |
| unpurged, seeds 42–46 | 1 | E-RL | E-res | 1.083 | 0.9859 | 10 | 25 | False | False | False | arm vs arm |
| unpurged, seeds 42–46 | 2 | E-RL | E-res | 0.7612 | 0.7858 | 17 | 25 | True | False | False | arm vs arm |
| unpurged, seeds 42–46 | 3 | E-RL | E-res | 5.107 | 6.71 | 24 | 25 | True | True | True | arm vs arm |
| unpurged, seeds 42–46 | 4 | E-RL | E-res | 1.501 | 1.575 | 18 | 25 | True | False | False | arm vs arm |
| unpurged, seeds 42–46 | 5 | E-RL | E-res | 1.549 | 1.674 | 18 | 25 | True | False | False | arm vs arm |
| purged, seeds 42–46 | 1 | E-RL | E-res | 1.547 | 1.334 | 4 | 25 | False | False | False | arm vs arm |
| purged, seeds 42–46 | 2 | E-RL | E-res | 1.046 | 1.003 | 12 | 25 | False | False | False | arm vs arm |
| purged, seeds 42–46 | 4 | E-RL | E-res | 1.835 | 1.81 | 11 | 25 | False | False | False | arm vs arm |
| purged, seeds 42–46 | 5 | E-RL | E-res | 1.949 | 1.98 | 19 | 25 | True | False | False | arm vs arm |
| purged, seeds 42–46 | 1 | Persist-24h | A | 1.379 | 2.621 | 24 | 25 | True | True | True | Persist-24h vs model |
| purged, seeds 42–46 | 1 | Persist-24h | B | 1.379 | 2.465 | 24 | 25 | True | True | True | Persist-24h vs model |
| purged, seeds 42–46 | 1 | Persist-24h | E | 1.379 | 1.689 | 15 | 25 | True | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 1 | Persist-24h | ENS | 1.379 | 2.013 | 23 | 25 | True | True | True | Persist-24h vs model |
| purged, seeds 42–46 | 1 | Persist-24h | E-res | 1.379 | 1.334 | 6 | 25 | False | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 1 | Persist-24h | E-RL | 1.379 | 1.547 | 17 | 25 | True | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 2 | Persist-24h | A | 1.053 | 1.1 | 15 | 25 | True | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 2 | Persist-24h | B | 1.053 | 0.9659 | 7 | 25 | False | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 2 | Persist-24h | E | 1.053 | 0.7907 | 1 | 25 | False | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 2 | Persist-24h | ENS | 1.053 | 0.81 | 1 | 25 | False | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 2 | Persist-24h | E-res | 1.053 | 1.003 | 5 | 25 | False | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 2 | Persist-24h | E-RL | 1.053 | 1.046 | 10 | 25 | False | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 4 | Persist-24h | A | 1.79 | 2.595 | 24 | 25 | True | True | True | Persist-24h vs model |
| purged, seeds 42–46 | 4 | Persist-24h | B | 1.79 | 2.233 | 21 | 25 | True | True | True | Persist-24h vs model |
| purged, seeds 42–46 | 4 | Persist-24h | E | 1.79 | 1.936 | 14 | 25 | True | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 4 | Persist-24h | ENS | 1.79 | 1.988 | 16 | 25 | True | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 4 | Persist-24h | E-res | 1.79 | 1.81 | 14 | 25 | True | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 4 | Persist-24h | E-RL | 1.79 | 1.835 | 17 | 25 | True | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 5 | Persist-24h | A | 2.192 | 3.096 | 23 | 25 | True | True | True | Persist-24h vs model |
| purged, seeds 42–46 | 5 | Persist-24h | B | 2.192 | 2.609 | 20 | 25 | True | True | True | Persist-24h vs model |
| purged, seeds 42–46 | 5 | Persist-24h | E | 2.192 | 2.377 | 13 | 25 | True | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 5 | Persist-24h | ENS | 2.192 | 2.026 | 10 | 25 | False | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 5 | Persist-24h | E-res | 2.192 | 1.98 | 3 | 25 | False | False | False | Persist-24h vs model |
| purged, seeds 42–46 | 5 | Persist-24h | E-RL | 2.192 | 1.949 | 4 | 25 | False | False | False | Persist-24h vs model |
| unpurged, seeds 42–46 | 1 | Persist-24h | E-res | 1.379 | 0.9859 | 1 | 25 | False | False | False | Persist-24h vs model |
| unpurged, seeds 42–46 | 1 | Persist-24h | E-RL | 1.379 | 1.083 | 1 | 25 | False | False | False | Persist-24h vs model |
| unpurged, seeds 42–46 | 2 | Persist-24h | E-res | 1.053 | 0.7858 | 0 | 25 | False | False | False | Persist-24h vs model |
| unpurged, seeds 42–46 | 2 | Persist-24h | E-RL | 1.053 | 0.7612 | 2 | 25 | False | False | False | Persist-24h vs model |
| unpurged, seeds 42–46 | 3 | Persist-24h | E-res | 12.46 | 6.71 | 0 | 25 | False | False | False | Persist-24h vs model |
| unpurged, seeds 42–46 | 3 | Persist-24h | E-RL | 12.46 | 5.107 | 0 | 25 | False | False | False | Persist-24h vs model |
| unpurged, seeds 42–46 | 4 | Persist-24h | E-res | 1.79 | 1.575 | 1 | 25 | False | False | False | Persist-24h vs model |
| unpurged, seeds 42–46 | 4 | Persist-24h | E-RL | 1.79 | 1.501 | 1 | 25 | False | False | False | Persist-24h vs model |
| unpurged, seeds 42–46 | 5 | Persist-24h | E-res | 2.192 | 1.674 | 3 | 25 | False | False | False | Persist-24h vs model |
| unpurged, seeds 42–46 | 5 | Persist-24h | E-RL | 2.192 | 1.549 | 3 | 25 | False | False | False | Persist-24h vs model |

## MAE skill against Persist-Last

| protocol | config | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| confirmation, seeds 47–51 | A | 0.65 | 0.612 | 0.63 | 0.434 | 0.52 |
| confirmation, seeds 47–51 | B | 0.757 | 0.715 | 0.732 | 0.604 | 0.657 |
| confirmation, seeds 47–51 | E | 0.746 | 0.733 | 0.776 | 0.587 | 0.693 |
| confirmation, seeds 47–51 | ENS | 0.772 | 0.734 | 0.767 | 0.609 | 0.712 |
| confirmation, seeds 47–51 | Persist-24h | 0.583 | 0.463 | 0.06 | 0.44 | 0.462 |
| purged, seeds 42–46 | A | 0.207 | 0.437 |  | 0.189 | 0.24 |
| purged, seeds 42–46 | B | 0.255 | 0.505 |  | 0.302 | 0.36 |
| purged, seeds 42–46 | E | 0.489 | 0.595 |  | 0.395 | 0.416 |
| purged, seeds 42–46 | E-RL | 0.532 | 0.464 |  | 0.426 | 0.522 |
| purged, seeds 42–46 | E-res | 0.597 | 0.486 |  | 0.434 | 0.514 |
| purged, seeds 42–46 | ENS | 0.391 | 0.585 |  | 0.378 | 0.503 |
| purged, seeds 42–46 | Persist-24h | 0.583 | 0.461 |  | 0.44 | 0.462 |
| purged, seeds 42–46 | Ridge-Base | -0.203 | -0.137 |  | -0.044 | -0.048 |
| purged, seeds 42–46 | Ridge-Eng | 0.175 | 0.304 |  | 0.351 | 0.269 |
| unpurged, seeds 42–46 | A | 0.656 | 0.616 | 0.609 | 0.424 | 0.544 |
| unpurged, seeds 42–46 | B | 0.76 | 0.724 | 0.731 | 0.606 | 0.637 |
| unpurged, seeds 42–46 | C | 0.685 | 0.661 | 0.65 | 0.505 | 0.543 |
| unpurged, seeds 42–46 | D | 0.756 | 0.736 | 0.791 | 0.588 | 0.67 |
| unpurged, seeds 42–46 | E | 0.773 | 0.742 | 0.767 | 0.591 | 0.66 |
| unpurged, seeds 42–46 | E-RL | 0.672 | 0.61 | 0.615 | 0.531 | 0.62 |
| unpurged, seeds 42–46 | E-res | 0.702 | 0.598 | 0.494 | 0.507 | 0.589 |
| unpurged, seeds 42–46 | ENS | 0.783 | 0.748 | 0.763 | 0.617 | 0.699 |
| unpurged, seeds 42–46 | F | 0.769 | 0.72 | 0.732 | 0.604 | 0.631 |
| unpurged, seeds 42–46 | Persist-24h | 0.583 | 0.461 | 0.06 | 0.44 | 0.462 |
| unpurged, seeds 42–46 | Ridge-Base | 0.124 | 0.046 | 0.288 | -0.005 | 0.07 |
| unpurged, seeds 42–46 | Ridge-Eng | 0.418 | 0.506 | 0.566 | 0.375 | 0.392 |

## Water check of both arms (seed-42 refits on Kaggle) next to E (step 7.2)

Refits reproduce their records: **yes** (50/50; max |Δ| = 0).


| config | max_share_negative_pct | mean_share_zero_pct | cells | passed (no negative response) |
|---|---|---|---|---|
| E | 0 | 9.292 | 25 | True |
| E-RL | 0 | 11.13 | 25 | True |
| E-res | 0 | 9.502 | 25 | True |



| config | minutes | median | share_negative_pct | share_zero_pct |
|---|---|---|---|---|
| E | 10 | 0.186 | 0 | 17.06 |
| E | 30 | 0.5799 | 0 | 11.53 |
| E | 60 | 0.9334 | 0 | 8.72 |
| E | 120 | 1.21 | 0 | 4.917 |
| E | 180 | 1.427 | 0 | 4.228 |
| E-RL | 10 | 0.0986 | 0 | 28.45 |
| E-RL | 30 | 0.3875 | 0 | 11.4 |
| E-RL | 60 | 0.6585 | 0 | 6.897 |
| E-RL | 120 | 1.059 | 0 | 4.74 |
| E-RL | 180 | 1.549 | 0 | 4.177 |
| E-res | 10 | 0.0903 | 0 | 24.97 |
| E-res | 30 | 0.1783 | 0 | 10.52 |
| E-res | 60 | 0.3396 | 0 | 5.535 |
| E-res | 120 | 0.9731 | 0 | 3.887 |
| E-res | 180 | 2.035 | 0 | 2.6 |

## Numbers behind the six key messages (P8-D17)

| message | quantity | value | source |
|---|---|---|---|
| 1 | A: MAE rise under the purge, mean of sectors 1, 2, 4, 5 (%) | 68.47 | phase8_81b_fold_metrics.csv |
| 1 | A: MAE rise under the purge, per-sector range (%) | 40.8 to 130.5 | phase8_81b_fold_metrics.csv |
| 1 | B: MAE rise under the purge, mean of sectors 1, 2, 4, 5 (%) | 103.4 | phase8_81b_fold_metrics.csv |
| 1 | B: MAE rise under the purge, per-sector range (%) | 76.6 to 211.1 | phase8_81b_fold_metrics.csv |
| 1 | E: MAE rise under the purge, mean of sectors 1, 2, 4, 5 (%) | 72.11 | phase8_81b_fold_metrics.csv |
| 1 | E: MAE rise under the purge, per-sector range (%) | 47.9 to 124.9 | phase8_81b_fold_metrics.csv |
| 1 | ENS: MAE rise under the purge, mean of sectors 1, 2, 4, 5 (%) | 86.8 | phase8_81b_fold_metrics.csv |
| 1 | ENS: MAE rise under the purge, per-sector range (%) | 62.3 to 180.4 | phase8_81b_fold_metrics.csv |
| 1 | E-res: MAE rise under the purge, mean of sectors 1, 2, 4, 5 (%) | 22.05 | phase8_81b_fold_metrics.csv |
| 1 | E-res: MAE rise under the purge, per-sector range (%) | 14.9 to 35.3 | phase8_81b_fold_metrics.csv |
| 1 | E-RL: MAE rise under the purge, mean of sectors 1, 2, 4, 5 (%) | 30.29 | phase8_81b_fold_metrics.csv |
| 1 | E-RL: MAE rise under the purge, per-sector range (%) | 22.3 to 42.8 | phase8_81b_fold_metrics.csv |
| 1 | purged runs: share of the outer training rows kept after the purge (%), mean [min, max] over tasks | 72.9 [62.5, 82.5] | Phase 7 purge records |
| 2 | purged, seeds 42–46: E vs A (total), MAE reduction, mean of sectors 1, 2, 4, 5 (%) | 27.82 | phase8_81b_fold_metrics.csv |
| 2 | purged, seeds 42–46: E vs A (total), MAE reduction, per-sector range (%) | 23.2 to 35.6 | phase8_81b_fold_metrics.csv |
| 2 | purged, seeds 42–46: B vs A (feature effect, XGB-M), MAE reduction, mean of sectors 1, 2, 4, 5 (%) | 12.11 | phase8_81b_fold_metrics.csv |
| 2 | purged, seeds 42–46: B vs A (feature effect, XGB-M), MAE reduction, per-sector range (%) | 6.0 to 15.7 | phase8_81b_fold_metrics.csv |
| 2 | purged, seeds 42–46: E vs B (algorithm effect on F1, both monotone), MAE reduction, mean of sectors 1, 2, 4, 5 (%) | 17.88 | phase8_81b_fold_metrics.csv |
| 2 | purged, seeds 42–46: E vs B (algorithm effect on F1, both monotone), MAE reduction, per-sector range (%) | 8.9 to 31.5 | phase8_81b_fold_metrics.csv |
| 2 | unpurged, seeds 42–46: E vs A (total), MAE reduction, mean of sectors 1, 2, 4, 5 (%) | 29.34 | phase8_81b_fold_metrics.csv |
| 2 | unpurged, seeds 42–46: E vs A (total), MAE reduction, per-sector range (%) | 25.4 to 33.9 | phase8_81b_fold_metrics.csv |
| 2 | unpurged, seeds 42–46: B vs A (feature effect, XGB-M), MAE reduction, mean of sectors 1, 2, 4, 5 (%) | 27.19 | phase8_81b_fold_metrics.csv |
| 2 | unpurged, seeds 42–46: B vs A (feature effect, XGB-M), MAE reduction, per-sector range (%) | 20.4 to 31.6 | phase8_81b_fold_metrics.csv |
| 2 | unpurged, seeds 42–46: E vs B (algorithm effect on F1, both monotone), MAE reduction, mean of sectors 1, 2, 4, 5 (%) | 2.964 | phase8_81b_fold_metrics.csv |
| 2 | unpurged, seeds 42–46: E vs B (algorithm effect on F1, both monotone), MAE reduction, per-sector range (%) | -3.9 to 6.6 | phase8_81b_fold_metrics.csv |
| 3 | purged S1: models whose mean MAE is NOT below Persist-24h | A, B, E, ENS, E-RL | phase8_81b_beats.csv |
| 3 | purged S1: models that beat Persist-24h (rule) | none | phase8_81b_beats.csv |
| 3 | purged S2: models whose mean MAE is NOT below Persist-24h | A | phase8_81b_beats.csv |
| 3 | purged S2: models that beat Persist-24h (rule) | E, ENS, E-res | phase8_81b_beats.csv |
| 3 | purged S4: models whose mean MAE is NOT below Persist-24h | A, B, E, ENS, E-res, E-RL | phase8_81b_beats.csv |
| 3 | purged S4: models that beat Persist-24h (rule) | none | phase8_81b_beats.csv |
| 3 | purged S5: models whose mean MAE is NOT below Persist-24h | A, B, E | phase8_81b_beats.csv |
| 3 | purged S5: models that beat Persist-24h (rule) | E-res, E-RL | phase8_81b_beats.csv |
| 4 | unpurged: constraint effect, ET (E − D), MAE difference, mean over sectors [per-sector range] | +0.0581 [-0.0542, +0.3276] | phase7_ablation_decomposition.csv |
| 4 | unpurged: constraint effect, ET (E − D), F1_macro difference, mean over sectors [per-sector range] | +0.0043 [-0.0148, +0.0285] | phase7_ablation_decomposition.csv |
| 4 | unpurged: constraint effect, XGB (B − F), MAE difference, mean over sectors [per-sector range] | +0.0003 [-0.0263, +0.0282] | phase7_ablation_decomposition.csv |
| 4 | unpurged: constraint effect, XGB (B − F), F1_macro difference, mean over sectors [per-sector range] | +0.0046 [-0.0014, +0.0206] | phase7_ablation_decomposition.csv |
| 4 | A: largest share of rows with a NEGATIVE predicted response to added water (%), step 7.2 | 0 | phase7_water_boxstats.csv |
| 4 | B: largest share of rows with a NEGATIVE predicted response to added water (%), step 7.2 | 0 | phase7_water_boxstats.csv |
| 4 | C: largest share of rows with a NEGATIVE predicted response to added water (%), step 7.2 | 49.82 | phase7_water_boxstats.csv |
| 4 | D: largest share of rows with a NEGATIVE predicted response to added water (%), step 7.2 | 53.81 | phase7_water_boxstats.csv |
| 4 | E: largest share of rows with a NEGATIVE predicted response to added water (%), step 7.2 | 0 | phase7_water_boxstats.csv |
| 4 | F: largest share of rows with a NEGATIVE predicted response to added water (%), step 7.2 | 52.01 | phase7_water_boxstats.csv |
| 4 | purged runs of unconstrained models (D, F) | none: the constraint cost under the purge is not measured | PHASE7_PLAN §11-12 |
| 5 | E (step 7.2): median predicted rise for +10 min of water, mean over sectors (% VWC) | 0.186 | phase7_water_boxstats.csv |
| 5 | E (step 7.2): median predicted rise for +30 min of water, mean over sectors (% VWC) | 0.5799 | phase7_water_boxstats.csv |
| 5 | E (step 7.2): median predicted rise for +60 min of water, mean over sectors (% VWC) | 0.9334 | phase7_water_boxstats.csv |
| 5 | E (step 7.2): median predicted rise for +120 min of water, mean over sectors (% VWC) | 1.21 | phase7_water_boxstats.csv |
| 5 | E (step 7.2): median predicted rise for +180 min of water, mean over sectors (% VWC) | 1.427 | phase7_water_boxstats.csv |
| 5 | Persist-24h response to planned water | none by construction (no water input) | P8-D03 |
| 6 | E S3 Stress: F1 of the class; test rows in the affected folds; training rows of the class there | F1 0.000; test rows 40 over 5 seed-folds; training rows 0 | phase7_3a_*.csv |
| 6 | E S4 Saturation: F1 of the class; test rows in the affected folds; training rows of the class there | F1 0.000; test rows 65 over 5 seed-folds; training rows 0 | phase7_3a_*.csv |