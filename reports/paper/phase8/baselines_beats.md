# Baselines: the "beats" rule (lower mean MAE and better in ≥ 20 of 25 seed–fold pairs)


| protocol | model | sectors where the model beats Persist-24h |
|---|---|---|
| grouped CV, seeds 42–46 | ENS (ET-Eng-M + XGB-Eng-M) | S1, S2, S3, S4, S5 |
| grouped CV, seeds 42–46 | ET-Base | S1, S2, S3, S4 |
| grouped CV, seeds 42–46 | ET-Eng | S1, S2, S3, S4, S5 |
| grouped CV, seeds 42–46 | ET-Eng-M | S1, S2, S3, S4, S5 |
| grouped CV, seeds 42–46 | ET-Eng-M-Res24 | S1, S2, S3, S4, S5 |
| grouped CV, seeds 42–46 | ET-Eng-M-ResLast | S1, S2, S3, S4, S5 |
| grouped CV, seeds 42–46 | XGB-Base-M | S1, S2, S3, S5 |
| grouped CV, seeds 42–46 | XGB-Eng | S1, S2, S3, S4, S5 |
| grouped CV, seeds 42–46 | XGB-Eng-M | S1, S2, S3, S4, S5 |
| grouped CV, seeds 47–51 (confirmation) | ENS (ET-Eng-M + XGB-Eng-M) | S1, S2, S3, S4, S5 |
| grouped CV, seeds 47–51 (confirmation) | ET-Eng-M | S1, S2, S3, S4, S5 |
| grouped CV, seeds 47–51 (confirmation) | XGB-Base-M | S1, S2, S3, S5 |
| grouped CV, seeds 47–51 (confirmation) | XGB-Eng-M | S1, S2, S3, S4, S5 |
| purged CV, seeds 42–46 | ENS (ET-Eng-M + XGB-Eng-M) | S2 |
| purged CV, seeds 42–46 | ET-Eng-M | S2 |
| purged CV, seeds 42–46 | ET-Eng-M-Res24 | S2, S5 |
| purged CV, seeds 42–46 | ET-Eng-M-ResLast | S5 |
| purged CV, seeds 42–46 | XGB-Base-M | none |
| purged CV, seeds 42–46 | XGB-Eng-M | none |
| purged CV, seeds 47–51 (confirmation) | ET-Eng-M | S2 |
| purged CV, seeds 47–51 (confirmation) | ET-Eng-M-Res24 | S5 |


Full pairwise table: `baselines_beats.csv`.
