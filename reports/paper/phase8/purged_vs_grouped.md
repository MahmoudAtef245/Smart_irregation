# Purged vs grouped CV: MAE (% VWC), seeds 42–46, sectors 1, 2, 4, 5

Share of the outer training rows kept after the purge: 72.9 [62.5, 82.5] % (mean [min, max] over purged tasks). Part of every rise may therefore come from less training data. The residual models lose the same share of training rows but their error rises much less, which suggests (it does not prove) that most of ET-Eng-M's rise comes from leakage rather than from less training data. Persistence has no training step, so its MAE is the same under both protocols. ET-Eng-M-ResLast is exploratory.


| model | sector | MAE grouped | MAE purged | rise under the purge (%) |
|---|---|---|---|---|
| ET-Eng-M-Res24 | 1 | 0.986 | 1.334 | 35.29 |
| ET-Eng-M-Res24 | 2 | 0.786 | 1.003 | 27.66 |
| ET-Eng-M-Res24 | 4 | 1.575 | 1.811 | 14.93 |
| ET-Eng-M-Res24 | 5 | 1.674 | 1.98 | 18.31 |
| ET-Eng-M-Res24 | 1,2,4,5 | 1.255 | 1.532 | 22.05 |
| ET-Eng-M | 1 | 0.751 | 1.689 | 124.9 |
| ET-Eng-M | 2 | 0.503 | 0.791 | 57.22 |
| ET-Eng-M | 4 | 1.309 | 1.936 | 47.92 |
| ET-Eng-M | 5 | 1.384 | 2.377 | 71.75 |
| ET-Eng-M | 1,2,4,5 | 0.987 | 1.698 | 72.11 |
| ENS (ET-Eng-M + XGB-Eng-M) | 1 | 0.718 | 2.013 | 180.4 |
| ENS (ET-Eng-M + XGB-Eng-M) | 2 | 0.492 | 0.81 | 64.62 |
| ENS (ET-Eng-M + XGB-Eng-M) | 4 | 1.225 | 1.988 | 62.29 |
| ENS (ET-Eng-M + XGB-Eng-M) | 5 | 1.225 | 2.026 | 65.37 |
| ENS (ET-Eng-M + XGB-Eng-M) | 1,2,4,5 | 0.915 | 1.709 | 86.8 |
| XGB-Eng-M | 1 | 0.792 | 2.465 | 211.1 |
| XGB-Eng-M | 2 | 0.538 | 0.966 | 79.44 |
| XGB-Eng-M | 4 | 1.26 | 2.233 | 77.28 |
| XGB-Eng-M | 5 | 1.478 | 2.609 | 76.56 |
| XGB-Eng-M | 1,2,4,5 | 1.017 | 2.068 | 103.4 |
| XGB-Base-M | 1 | 1.137 | 2.621 | 130.5 |
| XGB-Base-M | 2 | 0.751 | 1.1 | 46.55 |
| XGB-Base-M | 4 | 1.842 | 2.595 | 40.83 |
| XGB-Base-M | 5 | 1.856 | 3.096 | 66.78 |
| XGB-Base-M | 1,2,4,5 | 1.397 | 2.353 | 68.47 |
| Ridge-Eng | 1 | 1.924 | 2.728 | 41.77 |
| Ridge-Eng | 2 | 0.965 | 1.359 | 40.85 |
| Ridge-Eng | 4 | 1.999 | 2.075 | 3.85 |
| Ridge-Eng | 5 | 2.477 | 2.98 | 20.32 |
| Ridge-Eng | 1,2,4,5 | 1.841 | 2.286 | 24.15 |
| Ridge-Base | 1 | 2.897 | 3.977 | 37.27 |
| Ridge-Base | 2 | 1.863 | 2.22 | 19.22 |
| Ridge-Base | 4 | 3.215 | 3.34 | 3.872 |
| Ridge-Base | 5 | 3.788 | 4.27 | 12.7 |
| Ridge-Base | 1,2,4,5 | 2.941 | 3.452 | 17.37 |
| ET-Eng-M-ResLast | 1 | 1.083 | 1.547 | 42.84 |
| ET-Eng-M-ResLast | 2 | 0.761 | 1.046 | 37.44 |
| ET-Eng-M-ResLast | 4 | 1.501 | 1.836 | 22.29 |
| ET-Eng-M-ResLast | 5 | 1.549 | 1.949 | 25.76 |
| ET-Eng-M-ResLast | 1,2,4,5 | 1.224 | 1.594 | 30.29 |
| Persist-24h | 1 | 1.379 | 1.379 | 0 |
| Persist-24h | 2 | 1.053 | 1.053 | 0 |
| Persist-24h | 4 | 1.791 | 1.791 | 0 |
| Persist-24h | 5 | 2.192 | 2.192 | 0 |
| Persist-24h | 1,2,4,5 | 1.603 | 1.603 | 0 |
| Persist-Last | 1 | 3.307 | 3.307 | 0 |
| Persist-Last | 2 | 1.953 | 1.953 | 0 |
| Persist-Last | 4 | 3.198 | 3.198 | 0 |
| Persist-Last | 5 | 4.074 | 4.074 | 0 |
| Persist-Last | 1,2,4,5 | 3.133 | 3.133 | 0 |
