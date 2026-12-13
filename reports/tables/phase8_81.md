# Step 8.1: baselines (PHASE8_PLAN §2, amendments §1a)

Recorded predictions only. Models: A–F, ENS = 0.5 B + 0.5 E (Phase 7 IDs; paper names in 8.2). Purged = 143-row purge, outer and inner, sectors 1, 2, 4, 5. Persistence has no training, so its purged numbers are its seeds 42–46 numbers.

## Baselines: every metric per sector (mean ± SD over seeds)

| protocol | config | metric | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|
| confirmation, seeds 47–51 | Persist-24h | Accuracy | 0.9521 ± 9.8e-06 | 0.937 ± 1.2e-05 | 0.3794 ± 0.0056 | 0.8743 ± 0.00013 | 0.9392 ± 7e-05 |
| confirmation, seeds 47–51 | Persist-24h | F1_macro | 0.8963 ± 0.0042 | 0.8453 ± 3.9e-05 | 0.2612 ± 0.005 | 0.5959 ± 0.00048 | 0.9427 ± 8.5e-07 |
| confirmation, seeds 47–51 | Persist-24h | MAE | 1.378 ± 0.00031 | 1.049 ± 0.0023 | 12.49 ± 0.099 | 1.791 ± 0.012 | 2.193 ± 0.0019 |
| confirmation, seeds 47–51 | Persist-24h | R2 | 0.9386 ± 0.00056 | 0.9554 ± 0.00047 | -1.395 ± 0.066 | 0.8073 ± 0.091 | 0.9626 ± 0.00097 |
| confirmation, seeds 47–51 | Persist-24h | RMSE | 3.419 ± 0.02 | 2.626 ± 0.00099 | 15.12 ± 0.093 | 3.581 ± 0.025 | 4.414 ± 0.026 |
| confirmation, seeds 47–51 | Persist-24h | bias | 0.2041 ± 0.00028 | 0.1604 ± 0.0033 | -1.358 ± 0.073 | 0.2931 ± 0.009 | 0.6055 ± 0.0022 |
| confirmation, seeds 47–51 | Persist-24h | max_abs_err | 25.77 ± 1.1 | 22.06 ± 0 | 33.44 ± 0.7 | 30.41 ± 0.14 | 45.21 ± 0 |
| confirmation, seeds 47–51 | Persist-Last | Accuracy | 0.7798 ± 2.1e-05 | 0.8784 ± 0.0012 | 0.3886 ± 0.0047 | 0.6786 ± 0.00095 | 0.8018 ± 7.4e-05 |
| confirmation, seeds 47–51 | Persist-Last | F1_macro | 0.5274 ± 0.0013 | 0.5968 ± 0.0012 | 0.2822 ± 0.002 | 0.3898 ± 0.00069 | 0.4945 ± 5e-05 |
| confirmation, seeds 47–51 | Persist-Last | MAE | 3.307 ± 0.00026 | 1.953 ± 0.0021 | 13.28 ± 0.1 | 3.197 ± 0.0094 | 4.075 ± 0.00093 |
| confirmation, seeds 47–51 | Persist-Last | R2 | 0.8164 ± 0.001 | 0.8957 ± 0.00057 | -1.621 ± 0.054 | 0.6454 ± 0.15 | 0.9322 ± 0.001 |
| confirmation, seeds 47–51 | Persist-Last | RMSE | 6.138 ± 0.0059 | 4.191 ± 0.0005 | 16.27 ± 0.088 | 5.098 ± 0.0046 | 6.368 ± 0.0073 |
| confirmation, seeds 47–51 | Persist-Last | bias | 0.2165 ± 0.00025 | 0.2019 ± 0.0031 | -0.2296 ± 0.057 | 0.2115 ± 0.0064 | 0.2948 ± 0.0028 |
| confirmation, seeds 47–51 | Persist-Last | max_abs_err | 34.31 ± 0.32 | 28.39 ± 0 | 38.74 ± 1.2 | 39.49 ± 0 | 49.87 ± 0 |
| purged, seeds 42–46 | Persist-24h | Accuracy | 0.9521 ± 1.1e-05 | 0.937 ± 1.5e-05 |  | 0.8742 ± 0.00013 | 0.9392 ± 7e-05 |
| purged, seeds 42–46 | Persist-24h | F1_macro | 0.8938 ± 0.0031 | 0.8453 ± 3.8e-05 |  | 0.5955 ± 0.00055 | 0.9427 ± 8.5e-07 |
| purged, seeds 42–46 | Persist-24h | MAE | 1.379 ± 0.00038 | 1.053 ± 0.002 |  | 1.791 ± 0.01 | 2.192 ± 0.003 |
| purged, seeds 42–46 | Persist-24h | R2 | 0.939 ± 0.0005 | 0.9557 ± 0.00042 |  | 0.871 ± 0.0049 | 0.9618 ± 0.0011 |
| purged, seeds 42–46 | Persist-24h | RMSE | 3.43 ± 0.013 | 2.627 ± 0.0011 |  | 3.582 ± 0.024 | 4.413 ± 0.032 |
| purged, seeds 42–46 | Persist-24h | bias | 0.2037 ± 0.00021 | 0.1649 ± 0.0029 |  | 0.2929 ± 0.0097 | 0.6035 ± 0.0021 |
| purged, seeds 42–46 | Persist-24h | max_abs_err | 24.99 ± 0.23 | 22.06 ± 0 |  | 30.41 ± 0.14 | 45.21 ± 0 |
| purged, seeds 42–46 | Persist-Last | Accuracy | 0.7799 ± 5.3e-05 | 0.8787 ± 0.00097 |  | 0.6786 ± 0.00097 | 0.8018 ± 3.8e-05 |
| purged, seeds 42–46 | Persist-Last | F1_macro | 0.5243 ± 0.00051 | 0.5968 ± 0.0013 |  | 0.3892 ± 0.00051 | 0.4945 ± 6.3e-05 |
| purged, seeds 42–46 | Persist-Last | MAE | 3.307 ± 0.00022 | 1.953 ± 0.001 |  | 3.198 ± 0.0079 | 4.074 ± 0.0015 |
| purged, seeds 42–46 | Persist-Last | R2 | 0.8172 ± 0.00087 | 0.8962 ± 0.00055 |  | 0.7499 ± 0.0051 | 0.933 ± 0.0013 |
| purged, seeds 42–46 | Persist-Last | RMSE | 6.143 ± 0.0056 | 4.192 ± 0.00073 |  | 5.099 ± 0.005 | 6.372 ± 0.0092 |
| purged, seeds 42–46 | Persist-Last | bias | 0.2162 ± 0.00036 | 0.206 ± 0.0031 |  | 0.2116 ± 0.0061 | 0.2932 ± 0.002 |
| purged, seeds 42–46 | Persist-Last | max_abs_err | 34.14 ± 0.3 | 28.39 ± 0 |  | 39.49 ± 0 | 49.87 ± 0 |
| purged, seeds 42–46 | Ridge-Base | Accuracy | 0.8227 ± 0.031 | 0.8638 ± 0.0018 |  | 0.7104 ± 0.0047 | 0.8234 ± 0.0051 |
| purged, seeds 42–46 | Ridge-Base | F1_macro | 0.6544 ± 0.025 | 0.6257 ± 0.0035 |  | 0.4362 ± 0.0039 | 0.5413 ± 0.016 |
| purged, seeds 42–46 | Ridge-Base | MAE | 3.977 ± 0.35 | 2.22 ± 0.1 |  | 3.34 ± 0.048 | 4.27 ± 0.048 |
| purged, seeds 42–46 | Ridge-Base | R2 | 0.7602 ± 0.053 | 0.9166 ± 0.0099 |  | 0.7808 ± 0.011 | 0.8561 ± 0.0095 |
| purged, seeds 42–46 | Ridge-Base | RMSE | 6.705 ± 0.61 | 3.624 ± 0.15 |  | 4.802 ± 0.058 | 8.138 ± 0.12 |
| purged, seeds 42–46 | Ridge-Base | bias | -1.426 ± 0.38 | 0.4463 ± 0.1 |  | -0.2105 ± 0.096 | -0.3879 ± 0.05 |
| purged, seeds 42–46 | Ridge-Base | max_abs_err | 27.2 ± 1.2 | 18.39 ± 0.84 |  | 33.12 ± 0.5 | 106 ± 11 |
| purged, seeds 42–46 | Ridge-Eng | Accuracy | 0.8907 ± 0.023 | 0.905 ± 0.015 |  | 0.831 ± 0.008 | 0.8758 ± 0.017 |
| purged, seeds 42–46 | Ridge-Eng | F1_macro | 0.8572 ± 0.052 | 0.8714 ± 0.02 |  | 0.5877 ± 0.031 | 0.836 ± 0.018 |
| purged, seeds 42–46 | Ridge-Eng | MAE | 2.714 ± 0.51 | 1.359 ± 0.1 |  | 2.071 ± 0.017 | 2.98 ± 0.21 |
| purged, seeds 42–46 | Ridge-Eng | R2 | 0.8092 ± 0.074 | 0.9615 ± 0.0046 |  | 0.9031 ± 0.002 | 0.8068 ± 0.1 |
| purged, seeds 42–46 | Ridge-Eng | RMSE | 5.382 ± 0.83 | 2.438 ± 0.14 |  | 3.19 ± 0.01 | 7.489 ± 1.4 |
| purged, seeds 42–46 | Ridge-Eng | bias | -0.8675 ± 0.43 | 0.1553 ± 0.067 |  | 0.03156 ± 0.053 | -0.199 ± 0.081 |
| purged, seeds 42–46 | Ridge-Eng | max_abs_err | 23.53 ± 1.2 | 11.49 ± 0.41 |  | 21.1 ± 0.33 | 108.2 ± 14 |
| unpurged, seeds 42–46 | Persist-24h | Accuracy | 0.9521 ± 1.1e-05 | 0.937 ± 1.5e-05 | 0.3814 ± 0.0049 | 0.8742 ± 0.00013 | 0.9392 ± 7e-05 |
| unpurged, seeds 42–46 | Persist-24h | F1_macro | 0.8938 ± 0.0031 | 0.8453 ± 3.8e-05 | 0.2603 ± 0.0052 | 0.5955 ± 0.00055 | 0.9427 ± 8.5e-07 |
| unpurged, seeds 42–46 | Persist-24h | MAE | 1.379 ± 0.00038 | 1.053 ± 0.002 | 12.46 ± 0.084 | 1.791 ± 0.01 | 2.192 ± 0.003 |
| unpurged, seeds 42–46 | Persist-24h | R2 | 0.939 ± 0.0005 | 0.9557 ± 0.00042 | -1.469 ± 0.097 | 0.871 ± 0.0049 | 0.9618 ± 0.0011 |
| unpurged, seeds 42–46 | Persist-24h | RMSE | 3.43 ± 0.013 | 2.627 ± 0.0011 | 15.07 ± 0.074 | 3.582 ± 0.024 | 4.413 ± 0.032 |
| unpurged, seeds 42–46 | Persist-24h | bias | 0.2037 ± 0.00021 | 0.1649 ± 0.0029 | -1.377 ± 0.052 | 0.2929 ± 0.0097 | 0.6035 ± 0.0021 |
| unpurged, seeds 42–46 | Persist-24h | max_abs_err | 24.99 ± 0.23 | 22.06 ± 0 | 33.31 ± 0.55 | 30.41 ± 0.14 | 45.21 ± 0 |
| unpurged, seeds 42–46 | Persist-Last | Accuracy | 0.7799 ± 5.3e-05 | 0.8787 ± 0.00097 | 0.3903 ± 0.0037 | 0.6786 ± 0.00097 | 0.8018 ± 3.8e-05 |
| unpurged, seeds 42–46 | Persist-Last | F1_macro | 0.5243 ± 0.00051 | 0.5968 ± 0.0013 | 0.2819 ± 0.0022 | 0.3892 ± 0.00051 | 0.4945 ± 6.3e-05 |
| unpurged, seeds 42–46 | Persist-Last | MAE | 3.307 ± 0.00022 | 1.953 ± 0.001 | 13.25 ± 0.078 | 3.198 ± 0.0079 | 4.074 ± 0.0015 |
| unpurged, seeds 42–46 | Persist-Last | R2 | 0.8172 ± 0.00087 | 0.8962 ± 0.00055 | -1.704 ± 0.095 | 0.7499 ± 0.0051 | 0.933 ± 0.0013 |
| unpurged, seeds 42–46 | Persist-Last | RMSE | 6.143 ± 0.0056 | 4.192 ± 0.00073 | 16.27 ± 0.073 | 5.099 ± 0.005 | 6.372 ± 0.0092 |
| unpurged, seeds 42–46 | Persist-Last | bias | 0.2162 ± 0.00036 | 0.206 ± 0.0031 | -0.2392 ± 0.038 | 0.2116 ± 0.0061 | 0.2932 ± 0.002 |
| unpurged, seeds 42–46 | Persist-Last | max_abs_err | 34.14 ± 0.3 | 28.39 ± 0 | 38.36 ± 1.2 | 39.49 ± 0 | 49.87 ± 0 |
| unpurged, seeds 42–46 | Ridge-Base | Accuracy | 0.8709 ± 0.03 | 0.8438 ± 0.00058 | 0.5412 ± 0.022 | 0.7311 ± 0.001 | 0.842 ± 0.00091 |
| unpurged, seeds 42–46 | Ridge-Base | F1_macro | 0.634 ± 0.015 | 0.666 ± 0.0032 | 0.351 ± 0.025 | 0.4578 ± 0.0023 | 0.5997 ± 0.014 |
| unpurged, seeds 42–46 | Ridge-Base | MAE | 2.897 ± 0.2 | 1.863 ± 0.037 | 9.301 ± 0.21 | 3.215 ± 0.0068 | 3.788 ± 0.025 |
| unpurged, seeds 42–46 | Ridge-Base | R2 | 0.8976 ± 0.024 | 0.9492 ± 0.0013 | -0.1384 ± 0.059 | 0.8183 ± 0.0034 | 0.9529 ± 0.0033 |
| unpurged, seeds 42–46 | Ridge-Base | RMSE | 4.466 ± 0.34 | 2.798 ± 0.021 | 10.82 ± 0.23 | 4.374 ± 0.0086 | 5.422 ± 0.15 |
| unpurged, seeds 42–46 | Ridge-Base | bias | -0.2765 ± 0.22 | 0.1256 ± 0.0095 | 0.1065 ± 0.24 | -0.03982 ± 0.0092 | -0.01322 ± 0.0048 |
| unpurged, seeds 42–46 | Ridge-Base | max_abs_err | 20.6 ± 0.2 | 14.58 ± 0.46 | 21.14 ± 0.58 | 29.12 ± 0.085 | 40.36 ± 3.6 |
| unpurged, seeds 42–46 | Ridge-Eng | Accuracy | 0.9254 ± 0.01 | 0.9112 ± 0.0023 | 0.7743 ± 0.0061 | 0.8548 ± 0.0025 | 0.9214 ± 0.0008 |
| unpurged, seeds 42–46 | Ridge-Eng | F1_macro | 0.918 ± 0.01 | 0.8701 ± 0.0036 | 0.6428 ± 0.031 | 0.5751 ± 0.017 | 0.8572 ± 0.00062 |
| unpurged, seeds 42–46 | Ridge-Eng | MAE | 1.924 ± 0.17 | 0.9652 ± 0.013 | 5.754 ± 0.14 | 1.999 ± 0.04 | 2.477 ± 0.043 |
| unpurged, seeds 42–46 | Ridge-Eng | R2 | 0.9442 ± 0.015 | 0.9779 ± 0.0009 | 0.5461 ± 0.019 | 0.9126 ± 0.0039 | 0.9321 ± 0.0042 |
| unpurged, seeds 42–46 | Ridge-Eng | RMSE | 3.248 ± 0.32 | 1.839 ± 0.034 | 7.117 ± 0.13 | 2.961 ± 0.035 | 5.152 ± 0.12 |
| unpurged, seeds 42–46 | Ridge-Eng | bias | -0.1242 ± 0.22 | 0.1759 ± 0.045 | 0.7615 ± 0.15 | -0.06979 ± 0.061 | 0.3461 ± 0.048 |
| unpurged, seeds 42–46 | Ridge-Eng | max_abs_err | 18.29 ± 0.5 | 10.51 ± 0.21 | 18.58 ± 0.26 | 16.77 ± 0.38 | 52.96 ± 1.3 |

## Persist-24h fallback rows (sm_mean_24h missing → soil_moisture(t)), summed over the 5 test folds of a seed

| protocol | sector | fallback rows (min over seeds) | fallback rows (max over seeds) |
|---|---|---|---|
| confirmation, seeds 47–51 | 1 | 39 | 39 |
| confirmation, seeds 47–51 | 2 | 32 | 32 |
| confirmation, seeds 47–51 | 3 | 48 | 48 |
| confirmation, seeds 47–51 | 4 | 27 | 27 |
| confirmation, seeds 47–51 | 5 | 32 | 32 |
| unpurged, seeds 42–46 | 1 | 39 | 39 |
| unpurged, seeds 42–46 | 2 | 32 | 32 |
| unpurged, seeds 42–46 | 3 | 48 | 48 |
| unpurged, seeds 42–46 | 4 | 27 | 27 |
| unpurged, seeds 42–46 | 5 | 32 | 32 |

## MAE skill against Persist-Last (1 − MAE / MAE Persist-Last; sector means over seeds)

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
| purged, seeds 42–46 | ENS | 0.391 | 0.585 |  | 0.378 | 0.503 |
| purged, seeds 42–46 | Persist-24h | 0.583 | 0.461 |  | 0.44 | 0.462 |
| purged, seeds 42–46 | Ridge-Base | -0.203 | -0.137 |  | -0.044 | -0.048 |
| purged, seeds 42–46 | Ridge-Eng | 0.179 | 0.304 |  | 0.352 | 0.269 |
| unpurged, seeds 42–46 | A | 0.656 | 0.616 | 0.609 | 0.424 | 0.544 |
| unpurged, seeds 42–46 | B | 0.76 | 0.724 | 0.731 | 0.606 | 0.637 |
| unpurged, seeds 42–46 | C | 0.685 | 0.661 | 0.65 | 0.505 | 0.543 |
| unpurged, seeds 42–46 | D | 0.756 | 0.736 | 0.791 | 0.588 | 0.67 |
| unpurged, seeds 42–46 | E | 0.773 | 0.742 | 0.767 | 0.591 | 0.66 |
| unpurged, seeds 42–46 | ENS | 0.783 | 0.748 | 0.763 | 0.617 | 0.699 |
| unpurged, seeds 42–46 | F | 0.769 | 0.72 | 0.732 | 0.604 | 0.631 |
| unpurged, seeds 42–46 | Persist-24h | 0.583 | 0.461 | 0.06 | 0.44 | 0.462 |
| unpurged, seeds 42–46 | Ridge-Base | 0.124 | 0.046 | 0.298 | -0.005 | 0.07 |
| unpurged, seeds 42–46 | Ridge-Eng | 0.418 | 0.506 | 0.566 | 0.375 | 0.392 |

## Beats (lower mean MAE AND better in ≥ 20 of 25 seed–fold pairs): sectors beaten

| protocol | model | baseline | sectors | beaten | not_beaten |
|---|---|---|---|---|---|
| confirmation, seeds 47–51 | A | Persist-24h | 5 | 4 | 4 |
| confirmation, seeds 47–51 | A | Persist-Last | 5 | 5 | — |
| confirmation, seeds 47–51 | B | Persist-24h | 5 | 5 | — |
| confirmation, seeds 47–51 | B | Persist-Last | 5 | 5 | — |
| confirmation, seeds 47–51 | E | Persist-24h | 5 | 5 | — |
| confirmation, seeds 47–51 | E | Persist-Last | 5 | 5 | — |
| confirmation, seeds 47–51 | ENS | Persist-24h | 5 | 5 | — |
| confirmation, seeds 47–51 | ENS | Persist-Last | 5 | 5 | — |
| purged, seeds 42–46 | A | Persist-24h | 4 | 0 | 1, 2, 4, 5 |
| purged, seeds 42–46 | A | Persist-Last | 4 | 4 | — |
| purged, seeds 42–46 | A | Ridge-Base | 4 | 4 | — |
| purged, seeds 42–46 | A | Ridge-Eng | 4 | 1 | 1, 4, 5 |
| purged, seeds 42–46 | B | Persist-24h | 4 | 0 | 1, 2, 4, 5 |
| purged, seeds 42–46 | B | Persist-Last | 4 | 4 | — |
| purged, seeds 42–46 | B | Ridge-Base | 4 | 4 | — |
| purged, seeds 42–46 | B | Ridge-Eng | 4 | 1 | 1, 4, 5 |
| purged, seeds 42–46 | E | Persist-24h | 4 | 1 | 1, 4, 5 |
| purged, seeds 42–46 | E | Persist-Last | 4 | 4 | — |
| purged, seeds 42–46 | E | Ridge-Base | 4 | 4 | — |
| purged, seeds 42–46 | E | Ridge-Eng | 4 | 3 | 4 |
| purged, seeds 42–46 | ENS | Persist-24h | 4 | 1 | 1, 4, 5 |
| purged, seeds 42–46 | ENS | Persist-Last | 4 | 4 | — |
| purged, seeds 42–46 | ENS | Ridge-Base | 4 | 4 | — |
| purged, seeds 42–46 | ENS | Ridge-Eng | 4 | 2 | 1, 4 |
| unpurged, seeds 42–46 | A | Persist-24h | 5 | 4 | 4 |
| unpurged, seeds 42–46 | A | Persist-Last | 5 | 5 | — |
| unpurged, seeds 42–46 | A | Ridge-Base | 5 | 5 | — |
| unpurged, seeds 42–46 | A | Ridge-Eng | 5 | 3 | 3, 4 |
| unpurged, seeds 42–46 | B | Persist-24h | 5 | 5 | — |
| unpurged, seeds 42–46 | B | Persist-Last | 5 | 5 | — |
| unpurged, seeds 42–46 | B | Ridge-Base | 5 | 5 | — |
| unpurged, seeds 42–46 | B | Ridge-Eng | 5 | 5 | — |
| unpurged, seeds 42–46 | C | Persist-24h | 5 | 4 | 5 |
| unpurged, seeds 42–46 | C | Persist-Last | 5 | 5 | — |
| unpurged, seeds 42–46 | C | Ridge-Base | 5 | 5 | — |
| unpurged, seeds 42–46 | C | Ridge-Eng | 5 | 4 | 3 |
| unpurged, seeds 42–46 | D | Persist-24h | 5 | 5 | — |
| unpurged, seeds 42–46 | D | Persist-Last | 5 | 5 | — |
| unpurged, seeds 42–46 | D | Ridge-Base | 5 | 5 | — |
| unpurged, seeds 42–46 | D | Ridge-Eng | 5 | 5 | — |
| unpurged, seeds 42–46 | E | Persist-24h | 5 | 5 | — |
| unpurged, seeds 42–46 | E | Persist-Last | 5 | 5 | — |
| unpurged, seeds 42–46 | E | Ridge-Base | 5 | 5 | — |
| unpurged, seeds 42–46 | E | Ridge-Eng | 5 | 5 | — |
| unpurged, seeds 42–46 | ENS | Persist-24h | 5 | 5 | — |
| unpurged, seeds 42–46 | ENS | Persist-Last | 5 | 5 | — |
| unpurged, seeds 42–46 | ENS | Ridge-Base | 5 | 5 | — |
| unpurged, seeds 42–46 | ENS | Ridge-Eng | 5 | 5 | — |
| unpurged, seeds 42–46 | F | Persist-24h | 5 | 5 | — |
| unpurged, seeds 42–46 | F | Persist-Last | 5 | 5 | — |
| unpurged, seeds 42–46 | F | Ridge-Base | 5 | 5 | — |
| unpurged, seeds 42–46 | F | Ridge-Eng | 5 | 5 | — |

## Beats, per sector (k = seed–fold pairs where the model's fold MAE is lower)

| protocol | sector | model | baseline | MAE model | MAE baseline | pairs better | pairs | lower mean MAE | better in >= 20 | beats |
|---|---|---|---|---|---|---|---|---|---|---|
| unpurged, seeds 42–46 | 1 | A | Persist-Last | 1.137 | 3.307 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | A | Persist-24h | 1.137 | 1.379 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | A | Ridge-Base | 1.137 | 2.897 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | A | Ridge-Eng | 1.137 | 1.924 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | B | Persist-Last | 0.7924 | 3.307 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | B | Persist-24h | 0.7924 | 1.379 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | B | Ridge-Base | 0.7924 | 2.897 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | B | Ridge-Eng | 0.7924 | 1.924 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | C | Persist-Last | 1.041 | 3.307 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | C | Persist-24h | 1.041 | 1.379 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | C | Ridge-Base | 1.041 | 2.897 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | C | Ridge-Eng | 1.041 | 1.924 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | D | Persist-Last | 0.8054 | 3.307 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | D | Persist-24h | 0.8054 | 1.379 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | D | Ridge-Base | 0.8054 | 2.897 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | D | Ridge-Eng | 0.8054 | 1.924 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | E | Persist-Last | 0.7512 | 3.307 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | E | Persist-24h | 0.7512 | 1.379 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | E | Ridge-Base | 0.7512 | 2.897 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | E | Ridge-Eng | 0.7512 | 1.924 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | F | Persist-Last | 0.7641 | 3.307 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | F | Persist-24h | 0.7641 | 1.379 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | F | Ridge-Base | 0.7641 | 2.897 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | F | Ridge-Eng | 0.7641 | 1.924 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | ENS | Persist-Last | 0.7179 | 3.307 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | ENS | Persist-24h | 0.7179 | 1.379 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | ENS | Ridge-Base | 0.7179 | 2.897 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 1 | ENS | Ridge-Eng | 0.7179 | 1.924 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | A | Persist-Last | 0.7507 | 1.953 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | A | Persist-24h | 0.7507 | 1.053 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | A | Ridge-Base | 0.7507 | 1.863 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | A | Ridge-Eng | 0.7507 | 0.9652 | 20 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | B | Persist-Last | 0.5383 | 1.953 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | B | Persist-24h | 0.5383 | 1.053 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | B | Ridge-Base | 0.5383 | 1.863 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | B | Ridge-Eng | 0.5383 | 0.9652 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | C | Persist-Last | 0.6622 | 1.953 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | C | Persist-24h | 0.6622 | 1.053 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | C | Ridge-Base | 0.6622 | 1.863 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | C | Ridge-Eng | 0.6622 | 0.9652 | 20 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | D | Persist-Last | 0.5148 | 1.953 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | D | Persist-24h | 0.5148 | 1.053 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | D | Ridge-Base | 0.5148 | 1.863 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | D | Ridge-Eng | 0.5148 | 0.9652 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | E | Persist-Last | 0.503 | 1.953 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | E | Persist-24h | 0.503 | 1.053 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | E | Ridge-Base | 0.503 | 1.863 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | E | Ridge-Eng | 0.503 | 0.9652 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | F | Persist-Last | 0.5464 | 1.953 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | F | Persist-24h | 0.5464 | 1.053 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | F | Ridge-Base | 0.5464 | 1.863 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | F | Ridge-Eng | 0.5464 | 0.9652 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | ENS | Persist-Last | 0.492 | 1.953 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | ENS | Persist-24h | 0.492 | 1.053 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | ENS | Ridge-Base | 0.492 | 1.863 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 2 | ENS | Ridge-Eng | 0.492 | 0.9652 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | A | Persist-Last | 5.183 | 13.25 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | A | Persist-24h | 5.183 | 12.46 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | A | Ridge-Base | 5.183 | 9.301 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | A | Ridge-Eng | 5.183 | 5.754 | 18 | 25 | True | False | False |
| unpurged, seeds 42–46 | 3 | B | Persist-Last | 3.562 | 13.25 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | B | Persist-24h | 3.562 | 12.46 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | B | Ridge-Base | 3.562 | 9.301 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | B | Ridge-Eng | 3.562 | 5.754 | 22 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | C | Persist-Last | 4.64 | 13.25 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | C | Persist-24h | 4.64 | 12.46 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | C | Ridge-Base | 4.64 | 9.301 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | C | Ridge-Eng | 4.64 | 5.754 | 18 | 25 | True | False | False |
| unpurged, seeds 42–46 | 3 | D | Persist-Last | 2.764 | 13.25 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | D | Persist-24h | 2.764 | 12.46 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | D | Ridge-Base | 2.764 | 9.301 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | D | Ridge-Eng | 2.764 | 5.754 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | E | Persist-Last | 3.091 | 13.25 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | E | Persist-24h | 3.091 | 12.46 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | E | Ridge-Base | 3.091 | 9.301 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | E | Ridge-Eng | 3.091 | 5.754 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | F | Persist-Last | 3.548 | 13.25 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | F | Persist-24h | 3.548 | 12.46 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | F | Ridge-Base | 3.548 | 9.301 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | F | Ridge-Eng | 3.548 | 5.754 | 22 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | ENS | Persist-Last | 3.138 | 13.25 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | ENS | Persist-24h | 3.138 | 12.46 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | ENS | Ridge-Base | 3.138 | 9.301 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 3 | ENS | Ridge-Eng | 3.138 | 5.754 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | A | Persist-Last | 1.842 | 3.198 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | A | Persist-24h | 1.842 | 1.79 | 9 | 25 | False | False | False |
| unpurged, seeds 42–46 | 4 | A | Ridge-Base | 1.842 | 3.215 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | A | Ridge-Eng | 1.842 | 1.998 | 16 | 25 | True | False | False |
| unpurged, seeds 42–46 | 4 | B | Persist-Last | 1.26 | 3.198 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | B | Persist-24h | 1.26 | 1.79 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | B | Ridge-Base | 1.26 | 3.215 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | B | Ridge-Eng | 1.26 | 1.998 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | C | Persist-Last | 1.583 | 3.198 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | C | Persist-24h | 1.583 | 1.79 | 22 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | C | Ridge-Base | 1.583 | 3.215 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | C | Ridge-Eng | 1.583 | 1.998 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | D | Persist-Last | 1.319 | 3.198 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | D | Persist-24h | 1.319 | 1.79 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | D | Ridge-Base | 1.319 | 3.215 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | D | Ridge-Eng | 1.319 | 1.998 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | E | Persist-Last | 1.309 | 3.198 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | E | Persist-24h | 1.309 | 1.79 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | E | Ridge-Base | 1.309 | 3.215 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | E | Ridge-Eng | 1.309 | 1.998 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | F | Persist-Last | 1.266 | 3.198 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | F | Persist-24h | 1.266 | 1.79 | 23 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | F | Ridge-Base | 1.266 | 3.215 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | F | Ridge-Eng | 1.266 | 1.998 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | ENS | Persist-Last | 1.225 | 3.198 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | ENS | Persist-24h | 1.225 | 1.79 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | ENS | Ridge-Base | 1.225 | 3.215 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 4 | ENS | Ridge-Eng | 1.225 | 1.998 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | A | Persist-Last | 1.856 | 4.074 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | A | Persist-24h | 1.856 | 2.192 | 22 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | A | Ridge-Base | 1.856 | 3.788 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | A | Ridge-Eng | 1.856 | 2.477 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | B | Persist-Last | 1.478 | 4.074 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | B | Persist-24h | 1.478 | 2.192 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | B | Ridge-Base | 1.478 | 3.788 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | B | Ridge-Eng | 1.478 | 2.477 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | C | Persist-Last | 1.862 | 4.074 | 22 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | C | Persist-24h | 1.862 | 2.192 | 19 | 25 | True | False | False |
| unpurged, seeds 42–46 | 5 | C | Ridge-Base | 1.862 | 3.788 | 22 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | C | Ridge-Eng | 1.862 | 2.477 | 22 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | D | Persist-Last | 1.346 | 4.074 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | D | Persist-24h | 1.346 | 2.192 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | D | Ridge-Base | 1.346 | 3.788 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | D | Ridge-Eng | 1.346 | 2.477 | 23 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | E | Persist-Last | 1.384 | 4.074 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | E | Persist-24h | 1.384 | 2.192 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | E | Ridge-Base | 1.384 | 3.788 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | E | Ridge-Eng | 1.384 | 2.477 | 22 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | F | Persist-Last | 1.504 | 4.074 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | F | Persist-24h | 1.504 | 2.192 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | F | Ridge-Base | 1.504 | 3.788 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | F | Ridge-Eng | 1.504 | 2.477 | 24 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | ENS | Persist-Last | 1.225 | 4.074 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | ENS | Persist-24h | 1.225 | 2.192 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | ENS | Ridge-Base | 1.225 | 3.788 | 25 | 25 | True | True | True |
| unpurged, seeds 42–46 | 5 | ENS | Ridge-Eng | 1.225 | 2.477 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 1 | A | Persist-Last | 2.621 | 3.307 | 21 | 25 | True | True | True |
| purged, seeds 42–46 | 1 | A | Persist-24h | 2.621 | 1.379 | 1 | 25 | False | False | False |
| purged, seeds 42–46 | 1 | A | Ridge-Base | 2.621 | 3.977 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 1 | A | Ridge-Eng | 2.621 | 2.714 | 13 | 25 | True | False | False |
| purged, seeds 42–46 | 1 | B | Persist-Last | 2.465 | 3.307 | 21 | 25 | True | True | True |
| purged, seeds 42–46 | 1 | B | Persist-24h | 2.465 | 1.379 | 1 | 25 | False | False | False |
| purged, seeds 42–46 | 1 | B | Ridge-Base | 2.465 | 3.977 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 1 | B | Ridge-Eng | 2.465 | 2.714 | 13 | 25 | True | False | False |
| purged, seeds 42–46 | 1 | E | Persist-Last | 1.689 | 3.307 | 24 | 25 | True | True | True |
| purged, seeds 42–46 | 1 | E | Persist-24h | 1.689 | 1.379 | 10 | 25 | False | False | False |
| purged, seeds 42–46 | 1 | E | Ridge-Base | 1.689 | 3.977 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 1 | E | Ridge-Eng | 1.689 | 2.714 | 21 | 25 | True | True | True |
| purged, seeds 42–46 | 1 | ENS | Persist-Last | 2.013 | 3.307 | 23 | 25 | True | True | True |
| purged, seeds 42–46 | 1 | ENS | Persist-24h | 2.013 | 1.379 | 2 | 25 | False | False | False |
| purged, seeds 42–46 | 1 | ENS | Ridge-Base | 2.013 | 3.977 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 1 | ENS | Ridge-Eng | 2.013 | 2.714 | 19 | 25 | True | False | False |
| purged, seeds 42–46 | 2 | A | Persist-Last | 1.1 | 1.953 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | A | Persist-24h | 1.1 | 1.053 | 10 | 25 | False | False | False |
| purged, seeds 42–46 | 2 | A | Ridge-Base | 1.1 | 2.22 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | A | Ridge-Eng | 1.1 | 1.359 | 21 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | B | Persist-Last | 0.9659 | 1.953 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | B | Persist-24h | 0.9659 | 1.053 | 18 | 25 | True | False | False |
| purged, seeds 42–46 | 2 | B | Ridge-Base | 0.9659 | 2.22 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | B | Ridge-Eng | 0.9659 | 1.359 | 24 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | E | Persist-Last | 0.7907 | 1.953 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | E | Persist-24h | 0.7907 | 1.053 | 24 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | E | Ridge-Base | 0.7907 | 2.22 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | E | Ridge-Eng | 0.7907 | 1.359 | 24 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | ENS | Persist-Last | 0.81 | 1.953 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | ENS | Persist-24h | 0.81 | 1.053 | 24 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | ENS | Ridge-Base | 0.81 | 2.22 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 2 | ENS | Ridge-Eng | 0.81 | 1.359 | 24 | 25 | True | True | True |
| purged, seeds 42–46 | 4 | A | Persist-Last | 2.595 | 3.198 | 21 | 25 | True | True | True |
| purged, seeds 42–46 | 4 | A | Persist-24h | 2.595 | 1.79 | 1 | 25 | False | False | False |
| purged, seeds 42–46 | 4 | A | Ridge-Base | 2.595 | 3.34 | 24 | 25 | True | True | True |
| purged, seeds 42–46 | 4 | A | Ridge-Eng | 2.595 | 2.071 | 2 | 25 | False | False | False |
| purged, seeds 42–46 | 4 | B | Persist-Last | 2.233 | 3.198 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 4 | B | Persist-24h | 2.233 | 1.79 | 4 | 25 | False | False | False |
| purged, seeds 42–46 | 4 | B | Ridge-Base | 2.233 | 3.34 | 24 | 25 | True | True | True |
| purged, seeds 42–46 | 4 | B | Ridge-Eng | 2.233 | 2.071 | 11 | 25 | False | False | False |
| purged, seeds 42–46 | 4 | E | Persist-Last | 1.936 | 3.198 | 24 | 25 | True | True | True |
| purged, seeds 42–46 | 4 | E | Persist-24h | 1.936 | 1.79 | 11 | 25 | False | False | False |
| purged, seeds 42–46 | 4 | E | Ridge-Base | 1.936 | 3.34 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 4 | E | Ridge-Eng | 1.936 | 2.071 | 18 | 25 | True | False | False |
| purged, seeds 42–46 | 4 | ENS | Persist-Last | 1.988 | 3.198 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 4 | ENS | Persist-24h | 1.988 | 1.79 | 9 | 25 | False | False | False |
| purged, seeds 42–46 | 4 | ENS | Ridge-Base | 1.988 | 3.34 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 4 | ENS | Ridge-Eng | 1.988 | 2.071 | 13 | 25 | True | False | False |
| purged, seeds 42–46 | 5 | A | Persist-Last | 3.096 | 4.074 | 21 | 25 | True | True | True |
| purged, seeds 42–46 | 5 | A | Persist-24h | 3.096 | 2.192 | 2 | 25 | False | False | False |
| purged, seeds 42–46 | 5 | A | Ridge-Base | 3.096 | 4.269 | 22 | 25 | True | True | True |
| purged, seeds 42–46 | 5 | A | Ridge-Eng | 3.096 | 2.98 | 13 | 25 | False | False | False |
| purged, seeds 42–46 | 5 | B | Persist-Last | 2.609 | 4.074 | 22 | 25 | True | True | True |
| purged, seeds 42–46 | 5 | B | Persist-24h | 2.609 | 2.192 | 5 | 25 | False | False | False |
| purged, seeds 42–46 | 5 | B | Ridge-Base | 2.609 | 4.269 | 22 | 25 | True | True | True |
| purged, seeds 42–46 | 5 | B | Ridge-Eng | 2.609 | 2.98 | 17 | 25 | True | False | False |
| purged, seeds 42–46 | 5 | E | Persist-Last | 2.377 | 4.074 | 23 | 25 | True | True | True |
| purged, seeds 42–46 | 5 | E | Persist-24h | 2.377 | 2.192 | 12 | 25 | False | False | False |
| purged, seeds 42–46 | 5 | E | Ridge-Base | 2.377 | 4.269 | 23 | 25 | True | True | True |
| purged, seeds 42–46 | 5 | E | Ridge-Eng | 2.377 | 2.98 | 20 | 25 | True | True | True |
| purged, seeds 42–46 | 5 | ENS | Persist-Last | 2.026 | 4.074 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 5 | ENS | Persist-24h | 2.026 | 2.192 | 15 | 25 | True | False | False |
| purged, seeds 42–46 | 5 | ENS | Ridge-Base | 2.026 | 4.269 | 25 | 25 | True | True | True |
| purged, seeds 42–46 | 5 | ENS | Ridge-Eng | 2.026 | 2.98 | 24 | 25 | True | True | True |
| confirmation, seeds 47–51 | 1 | A | Persist-Last | 1.158 | 3.307 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 1 | A | Persist-24h | 1.158 | 1.378 | 22 | 25 | True | True | True |
| confirmation, seeds 47–51 | 1 | B | Persist-Last | 0.8043 | 3.307 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 1 | B | Persist-24h | 0.8043 | 1.378 | 23 | 25 | True | True | True |
| confirmation, seeds 47–51 | 1 | E | Persist-Last | 0.839 | 3.307 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 1 | E | Persist-24h | 0.839 | 1.378 | 23 | 25 | True | True | True |
| confirmation, seeds 47–51 | 1 | ENS | Persist-Last | 0.7536 | 3.307 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 1 | ENS | Persist-24h | 0.7536 | 1.378 | 23 | 25 | True | True | True |
| confirmation, seeds 47–51 | 2 | A | Persist-Last | 0.758 | 1.952 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 2 | A | Persist-24h | 0.758 | 1.049 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 2 | B | Persist-Last | 0.5571 | 1.952 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 2 | B | Persist-24h | 0.5571 | 1.049 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 2 | E | Persist-Last | 0.5209 | 1.952 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 2 | E | Persist-24h | 0.5209 | 1.049 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 2 | ENS | Persist-Last | 0.5203 | 1.952 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 2 | ENS | Persist-24h | 0.5203 | 1.049 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 3 | A | Persist-Last | 4.909 | 13.28 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 3 | A | Persist-24h | 4.909 | 12.49 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 3 | B | Persist-Last | 3.563 | 13.28 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 3 | B | Persist-24h | 3.563 | 12.49 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 3 | E | Persist-Last | 2.981 | 13.28 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 3 | E | Persist-24h | 2.981 | 12.49 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 3 | ENS | Persist-Last | 3.099 | 13.28 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 3 | ENS | Persist-24h | 3.099 | 12.49 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 4 | A | Persist-Last | 1.809 | 3.197 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 4 | A | Persist-24h | 1.809 | 1.791 | 13 | 25 | False | False | False |
| confirmation, seeds 47–51 | 4 | B | Persist-Last | 1.265 | 3.197 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 4 | B | Persist-24h | 1.265 | 1.791 | 24 | 25 | True | True | True |
| confirmation, seeds 47–51 | 4 | E | Persist-Last | 1.321 | 3.197 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 4 | E | Persist-24h | 1.321 | 1.791 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 4 | ENS | Persist-Last | 1.251 | 3.197 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 4 | ENS | Persist-24h | 1.251 | 1.791 | 24 | 25 | True | True | True |
| confirmation, seeds 47–51 | 5 | A | Persist-Last | 1.956 | 4.075 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 5 | A | Persist-24h | 1.956 | 2.193 | 21 | 25 | True | True | True |
| confirmation, seeds 47–51 | 5 | B | Persist-Last | 1.399 | 4.075 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 5 | B | Persist-24h | 1.399 | 2.193 | 24 | 25 | True | True | True |
| confirmation, seeds 47–51 | 5 | E | Persist-Last | 1.253 | 4.075 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 5 | E | Persist-24h | 1.253 | 2.193 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 5 | ENS | Persist-Last | 1.175 | 4.075 | 25 | 25 | True | True | True |
| confirmation, seeds 47–51 | 5 | ENS | Persist-24h | 1.175 | 2.193 | 25 | 25 | True | True | True |

## Ridge: chosen alpha and dropped columns

| protocol | config | sector | alpha (value×tasks) | dropped columns |
|---|---|---|---|---|
| purged, seeds 42–46 | Ridge-Base | 1 | 0.001×1; 1×1; 3.16228×2; 10×5; 31.6228×2; 100×12; 316.228×2 | none |
| purged, seeds 42–46 | Ridge-Base | 2 | 3.16228×4; 10×3; 31.6228×6; 100×8; 316.228×4 | none |
| purged, seeds 42–46 | Ridge-Base | 4 | 1×1; 3.16228×1; 10×1; 31.6228×13; 100×9 | none |
| purged, seeds 42–46 | Ridge-Base | 5 | 0.001×5; 0.1×3; 1×2; 3.16228×6; 10×9 | none |
| purged, seeds 42–46 | Ridge-Eng | 1 | 0.001×3; 0.316228×1; 10×11; 31.6228×6; 100×2; 316.228×1; 1000×1 | none |
| purged, seeds 42–46 | Ridge-Eng | 2 | 0.001×4; 0.0316228×3; 0.1×2; 0.316228×2; 3.16228×3; 10×8; 31.6228×2; 316.228×1 | none |
| purged, seeds 42–46 | Ridge-Eng | 4 | 100×3; 316.228×4; 1000×18 | none |
| purged, seeds 42–46 | Ridge-Eng | 5 | 1×5; 3.16228×1; 10×3; 31.6228×5; 100×3; 316.228×8 | none |
| unpurged, seeds 42–46 | Ridge-Base | 1 | 10×5; 31.6228×10; 100×9; 316.228×1 | none |
| unpurged, seeds 42–46 | Ridge-Base | 2 | 0.001×4; 3.16228×4; 10×4; 31.6228×2; 100×8; 316.228×3 | none |
| unpurged, seeds 42–46 | Ridge-Base | 3 | 0.001×5; 3.16228×3; 10×5; 31.6228×2; 100×9; 1000×1 | none |
| unpurged, seeds 42–46 | Ridge-Base | 4 | 10×2; 31.6228×17; 100×6 | none |
| unpurged, seeds 42–46 | Ridge-Base | 5 | 0.001×10; 3.16228×5; 10×9; 31.6228×1 | none |
| unpurged, seeds 42–46 | Ridge-Eng | 1 | 10×1; 31.6228×1; 100×2; 316.228×17; 1000×4 | none |
| unpurged, seeds 42–46 | Ridge-Eng | 2 | 10×12; 31.6228×13 | none |
| unpurged, seeds 42–46 | Ridge-Eng | 3 | 0.001×3; 0.0316228×2; 0.1×3; 0.316228×2; 1×8; 3.16228×7 | none |
| unpurged, seeds 42–46 | Ridge-Eng | 4 | 100×5; 316.228×10; 1000×10 | none |
| unpurged, seeds 42–46 | Ridge-Eng | 5 | 0.001×4; 0.316228×1; 1×2; 3.16228×3; 10×4; 31.6228×3; 100×3; 316.228×5 | none |

## Persist-Last vs the Phase 4 L0 persistence records (consistency check)

| compared folds | Phase 8 folds | Phase 4 folds | max \|Δ F1_macro\| | max \|Δ Accuracy\| | max \|Δ MAE\| | max \|Δ R2\| | max \|Δ RMSE\| | max \|Δ max_abs_err\| | max \|Δ bias\| |
|---|---|---|---|---|---|---|---|---|---|
| 125 | 125 | 125 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

# The earlier clock-time experiment (Track M; REPORT.md §6) — from existing records only

Setup: the true clock-time 24-h target, the chronological option-C split (70/15/15 within each sector's irrigation season, 24-h gaps), one held-out in-season test set and one dry-down test set, every model evaluated once on the test sets (R-28 … R-32). Source tables: `phase3_comparisons.csv`, `phase3_metrics_by_sector.csv`. Not cited as §11: §11 is the Track R study (P8-D15).

## Models vs persistence (M5) on the test sets (MAE difference = model − persistence, % VWC; moving-block bootstrap 95 % CI; Wilcoxon signed-rank on per-sector errors)

| x | model | test_set | MAE_x_mean | MAE persistence (M5) | MAE_diff | ci95_lo | ci95_hi | wilcoxon_p | sectors_won_by_x | per_sector_diff | result |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | lasso-delta-F0 | test | 4.112 | 3.958 | 0.1545 | -0.2295 | 0.3123 | 0.625 | 1 | S1 -1.665 / S2 +2.383 / S3 +0.000 / S4 +0.036 / S5 +0.019 | not distinguishable |
| M3 | lgbm-mono-delta-F0 | test | 4.338 | 3.958 | 0.3807 | 0.0225 | 0.5661 | 1 | 2 | S1 -2.151 / S2 +4.017 / S3 +0.218 / S4 -0.286 / S5 +0.105 | worse |
| M6 | hybrid-v2 | test | 4.22 | 3.958 | 0.2624 | -0.1816 | 0.4585 | 1 | 3 | S1 -2.148 / S2 +3.421 / S3 +0.185 / S4 -0.143 / S5 -0.003 | not distinguishable |
| M1 | lasso-delta-F0 | test_dry | 9.219 | 1.112 | 8.107 | 8.061 | 8.224 | 0.1875 | 1 | S1 +22.344 / S2 +17.271 / S3 +0.934 / S4 +0.079 / S5 -0.092 | worse |
| M3 | lgbm-mono-delta-F0 | test_dry | 6.888 | 1.112 | 5.776 | 5.676 | 5.893 | 0.0625 | 0 | S1 +10.109 / S2 +11.520 / S3 +0.120 / S4 +5.419 / S5 +1.714 | worse |
| M6 | hybrid-v2 | test_dry | 6.697 | 1.112 | 5.586 | 5.509 | 5.651 | 0.0625 | 0 | S1 +15.124 / S2 +7.785 / S3 +1.495 / S4 +3.127 / S5 +0.398 | worse |

## In-season test MAE per sector (% VWC)

| sector | MAE M1 (winner) | MAE persistence |
|---|---|---|
| 1 | 7.054 | 8.72 |
| 2 | 5.691 | 3.308 |
| 3 | 2.776 | 2.776 |
| 4 | 2.881 | 2.845 |
| 5 | 2.159 | 2.14 |

**Reading:** with the clock-time target and the chronological split, the winner (M1) is not distinguishable from persistence on the in-season test set, and every model is worse than persistence on the dry-down set. This is the main limitation of the cross-validated results of Phases 7 and 8.
