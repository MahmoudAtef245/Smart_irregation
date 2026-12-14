# Per-class F1 under the purged CV (seeds 42–46, sectors 1, 2, 4, 5)

F1 per class: fold value, mean over folds where the class is a label, then mean over seeds. Classes come from the sector thresholds of the dataset (left-closed intervals).


| sector | class | ET-Eng-M | ET-Eng-M-Res24 | support_per_fold |
|---|---|---|---|---|
| 1 | Danger | 0.955 | 0.900 | 372.2 |
| 1 | Stress | 0.952 | 0.936 | 851.8 |
| 1 | Optimal | 0.961 | 0.960 | 682.2 |
| 2 | Danger | 0.975 | 0.976 | 1442 |
| 2 | Stress | 0.644 | 0.686 | 337.8 |
| 2 | Optimal | 0.920 | 0.899 | 605.6 |
| 2 | Excess |  | 0.000 | 0 |
| 4 | Danger |  | 0.000 | 0 |
| 4 | Stress | 0.877 | 0.921 | 1474 |
| 4 | Optimal | 0.771 | 0.839 | 911 |
| 4 | Excess | 0.280 | 0.451 | 147.4 |
| 4 | Saturation | 0.000 | 0.000 | 2.6 |
| 5 | Danger | 0.963 | 0.968 | 576.4 |
| 5 | Stress | 0.879 | 0.931 | 1015 |
| 5 | Optimal | 0.791 | 0.934 | 771 |


## Rare classes: test folds whose class has no rows in the purged training rows (5 sector–seed–fold–class cases)


| sector | seed | fold | class | class rows in test fold | class rows in purged training rows | purged training rows | F1 of the class, ET-Eng-M | F1 of the class, ET-Eng-M-Res24 |
|---|---|---|---|---|---|---|---|---|
| 4 | 42 | 3 | Saturation | 13 | 0 | 7214 | 0 | 0 |
| 4 | 43 | 3 | Saturation | 13 | 0 | 7214 | 0 | 0 |
| 4 | 44 | 3 | Saturation | 13 | 0 | 7255 | 0 | 0 |
| 4 | 45 | 3 | Saturation | 13 | 0 | 7255 | 0 | 0 |
| 4 | 46 | 3 | Saturation | 13 | 0 | 7500 | 0 | 0 |
