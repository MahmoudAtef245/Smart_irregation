# Water response: predicted change in soil moisture when planned water is added

Refits of recorded fold models from their recorded hyperparameters; a cell is used only if every refit behind it reproduces its record exactly (max |refit − record| = 0 here). Water added: +10, +30, +60, +120, +180 min × 1.1 L/min to `water_vol_to_24h`. Share negative = test rows in which more water lowers the prediction. Grouped-CV refits: seed 42; purged refits: seed 47 (ET-Eng-M-Res24, ET-Eng-M; Kaggle) and seed 42 (Ridge; laptop).


The monotone constraint guarantees the direction of the response; the magnitude is not validated (see the comparison with observed post-irrigation changes).


| protocol | model | record_id | refit_seed | refits | refit_platform | max_share_negative | cells | monotone in water | median rise +180 min, S1 | median rise +180 min, S2 | median rise +180 min, S3 | median rise +180 min, S4 | median rise +180 min, S5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grouped CV | ENS (ET-Eng-M + XGB-Eng-M) | ENS | 42 | 50/50 | Kaggle | 0 | 25 | yes (0 % negative in every cell) | 2.811 | 0.708 | 1.816 | 0.211 | 1.278 |
| grouped CV | ET-Base | C | 42 | 25/25 | Kaggle | 49.82 | 25 | no | 12.993 | 2.469 | 1.26 | 1.032 | 3.303 |
| grouped CV | ET-Eng | D | 42 | 25/25 | Kaggle | 53.81 | 25 | no | 3.678 | 1.09 | 0.19 | 0.029 | 1.01 |
| grouped CV | ET-Eng-F1sel | D-f1sel | 42 | 25/25 | Kaggle | 51.49 | 25 | no | 3.399 | 1.106 | 0.391 | 0.07 | 1.097 |
| grouped CV | ET-Eng-M | E | 42 | 25/25 | Kaggle | 0 | 25 | yes (0 % negative in every cell) | 3.434 | 1.05 | 1.128 | 0.301 | 1.222 |
| grouped CV | ET-Eng-M-F1sel | E-f1sel | 42 | 25/25 | Kaggle | 0 | 25 | yes (0 % negative in every cell) | 3.892 | 1.035 | 1.109 | 0.338 | 1.103 |
| grouped CV | ET-Eng-M-Res24 | E-res | 42 | 25/25 | Kaggle | 0 | 25 | yes (0 % negative in every cell) | 7.247 | 0.562 | 1.578 | 0.192 | 0.596 |
| grouped CV | ET-Eng-M-ResLast | E-RL | 42 | 25/25 | Kaggle | 0 | 25 | yes (0 % negative in every cell) | 4.872 | 0.559 | 1.214 | 0.343 | 0.76 |
| grouped CV | ET-Eng-M-W | E-w | 42 | 25/25 | Kaggle | 0 | 25 | yes (0 % negative in every cell) | 3.064 | 1.465 | 0.939 | 0.208 | 1.312 |
| grouped CV | ET-Eng-W | D-w | 42 | 25/25 | Kaggle | 53.77 | 25 | no | 3.056 | 1.418 | 0.443 | 0.047 | 1.038 |
| grouped CV | Ridge-Base | Ridge-Base-ext | 42 | 25/25 | laptop | 100 | 25 | no | 2.823 | 0.823 | -7.034 | 1.409 | 2.503 |
| grouped CV | Ridge-Eng | Ridge-Eng-ext | 42 | 25/25 | laptop | 62.67 | 25 | no | 1.239 | 1.616 | 3.514 | -0.203 | -0.052 |
| grouped CV | XGB-Base-M | A | 42 | 25/25 | Kaggle | 0 | 25 | yes (0 % negative in every cell) | 3.218 | 0.186 | 2.153 | 0.481 | 2.915 |
| grouped CV | XGB-Eng | F | 42 | 25/25 | Kaggle | 52.01 | 25 | no | 0.845 | 0.1 | 1.57 | 0.032 | 0.31 |
| grouped CV | XGB-Eng-M | B | 42 | 25/25 | Kaggle | 0 | 25 | yes (0 % negative in every cell) | 0.693 | 0.161 | 1.794 | 0.133 | 0.515 |
| purged CV | ET-Eng-M | E-pg | 47 | 20/20 | Kaggle | 0 | 20 | yes (0 % negative in every cell) | 0.147 | 0.168 | — | 0.307 | 0.292 |
| purged CV | ET-Eng-M-Res24 | E-res-pg | 47 | 20/20 | Kaggle | 0 | 20 | yes (0 % negative in every cell) | 0.494 | 0.089 | — | 0.035 | 0.133 |
| purged CV | Ridge-Base | Ridge-Base-ext-pg | 42 | 20/20 | laptop | 20.46 | 20 | no | 1.121 | 1.285 | — | 1.351 | 3.574 |
| purged CV | Ridge-Eng | Ridge-Eng-ext-pg | 42 | 20/20 | laptop | 58.31 | 20 | no | 0.318 | 2.001 | — | -0.121 | 2.0 |
| both | Persist-24h | — | — | — | — | — | — | no water input (response zero by construction; not a pass) | — | — | — | — | — |
| both | Persist-Last | — | — | — | — | — | — | no water input (response zero by construction; not a pass) | — | — | — | — | — |
