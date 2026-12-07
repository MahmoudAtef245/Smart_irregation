# Phase 2 report: algorithm comparison on Track M (validation only)

Every number comes from `reports/results.csv` (run ids `p2A-*`, `p2B-*`) through the generated tables in `reports/tables/phase2_*`; the source is named in brackets. **The test set was not loaded.** `src/models/phase2.py` drops the test and dry-down rows when it reads the data, and a pytest test checks this. `reports/test_log.csv` still holds only the 12 Phase-1 Adamo rows.

## 1. Set-up (fixed before any Phase-2 result: D-14 … D-20)

**Target and split.**
- Track M target: moisture at t + 24 h.
- Option-C split (R-03): train on the training split, score on the validation split.

**Primary metric and selection** (R-13, D-14):
- Per sector, skill = 1 − MAE / MAE_persistence on validation.
- Score = unweighted mean of the 5 sector skills.
- Tie-break: the number of sectors with skill > 0. A configuration is eligible only if its score is > 0.

**Low-data check** (R-14) [phase2_low_data_check]:

| Sector | Train rows | Distinct days | Events seen |
|---|---|---|---|
| S1 | 845 | 74 | 59 |
| S2 | 527 | 66 | 52 |
| S3 | 267 | 51 | 42 |
| S4 | 4,339 | 130 | 230 |
| S5 | 4,389 | 138 | 122 |

- **S3 passes the 7-day rule.** Every sector is tuned and counts in the score.
- The conservative fixed hyperparameters, written beforehand in `configs/phase2.yaml`, were therefore not needed.

**Tuning** (D-15):
- Optuna TPE (seed 42) on 3 expanding inner folds inside the training split, with a 24-h gap.
- Budget: 20 trials in Stage A, 50 in Stage B, each with a 10-minute cap. The same budget applies to every model in a stage.
- Stochastic models are refitted and scored with 5 seeds (mean ± std).

**Candidates:**
- linear, ridge, lasso, polynomial ridge, decision tree, RF, ET;
- HGB, XGBoost and LightGBM, each with and without a monotone constraint on water (R-09);
- SVR (RBF), kNN, MLP (ReLU);
- every one of these with both a level target and a Δ target (R-19);
- the hybrid (R-21);
- references: persistence and the fixed Adamo reproduction.

No sequence models (R-16).

**Run times:**

| Stage | What | Estimate | Actual |
|---|---|---|---|
| A | 175 tasks | 7.8 min [phase2_stageA_pilot_timing] | 9.6 min |
| B | 64 tasks | 12–15 min | 4.9 min |

## 2. The R-20 water effect measured from irrigation events [phase2_water_effect; figure phase2_event_response_explore.png]

**How the windows were chosen.** The event-aligned curves of the training period were drawn first, and the windows were fixed from them (D-16). The figure shows:
- in S1, S2 and S4, a jump of about 10 % VWC at the end of an episode, fading within 6–12 h;
- in S3, no clear pattern;
- in S5, a small rise followed by the daily dip.

**Definition.** Rise in [end, end + 3 h] relative to the line fitted through [start − 6 h, start), divided by the litres applied.

| Sector | Period | Episodes used | Median effect (% VWC per L) | Bootstrap 95 % CI | Median episode volume (L) |
|---|---|---|---|---|---|
| 1 | train | 26 | 0.079 | [0.029, 0.308] | 91.3 |
| 2 | train | 14 | 0.091 | [−0.004, 0.551] | 40.7 |
| 3 | train | 14 | 0.179 | [0.103, 0.521] | 25.3 |
| 4 | train | 60 | 0.097 | [0.026, 0.169] | 35.2 |
| 5 | train | 42 | −0.045 | [−0.253, 0.155] | 6.4 |
| 1 | train + val | 27 | 0.080 | [0.029, 0.276] | 64.9 |
| 2 | train + val | 22 | 0.058 | [−0.012, 0.342] | 45.7 |
| 3 | train + val | 19 | 0.223 | [0.119, 0.530] | 25.3 |
| 4 | train + val | 69 | 0.070 | [0.023, 0.160] | 25.3 |
| 5 | train + val | 49 | −0.008 | [−0.205, 0.113] | 6.4 |

- **A real, positive effect** is measurable in S1, S3 and S4: the CI excludes 0.
- **S2:** the median is positive, but the CI touches 0.
- **S5:** no effect is detectable. Its episodes are tiny (median 6.4 L at 0.4 L/min).
- These are immediate rises. The models predict moisture 24 h ahead, so a physically correct model should show a smaller slope (D-16 caveat).

## 3. Stage A screen: every algorithm × {level, Δ} × F0, per sector [phase2_stageA_scores; figures phase2_stageA_score_bar.png, phase2_stageA_heatmap.png]

| Configuration | Score ± seed std | Sectors > 0 | Val MAE S1 / S2 / S3 / S4 / S5 (% VWC) |
|---|---|---|---|
| lasso, Δ | **0.037** ± 0.000 | 2 | 7.294 / 4.821 / 9.294 / 1.722 / 2.168 |
| ridge, Δ | 0.008 ± 0.000 | 3 | 7.696 / 5.370 / 9.691 / 1.784 / 1.986 |
| persistence | 0 (by definition) | 0 | 7.803 / 5.583 / 9.240 / 1.715 / 2.151 |
| kNN, Δ | −0.015 ± 0.000 | 2 | 8.006 / 5.117 / 10.335 / 1.700 / 2.201 |
| SVR, Δ | −0.030 ± 0.000 | 1 | 7.228 / 5.763 / 9.490 / 1.833 / 2.361 |
| XGBoost, Δ (best tree) | −0.037 ± 0.010 | 2 | 7.049 / 6.272 / 10.599 / 1.799 / 2.067 |
| XGBoost monotone, level = **Adamo tuned (R-18 b)** | −0.270 ± 0.014 | 2 | 7.212 / 6.634 / 15.738 / 2.652 / 2.122 |
| Adamo reproduction (R-18 a) | −0.290 ± 0.000 | 1 | 7.014 / 7.416 / 15.850 / 2.282 / 2.536 |
| hybrid (R-21) | −0.581 ± 0.000 | 1 | 11.235 / 16.824 / 11.081 / 2.179 / 2.111 |
| MLP, level | −2.622 ± 0.315 | 0 | 84.266 / 11.386 / 21.191 / 2.941 / 2.716 |

What Stage A shows:
- **The Δ target helps almost every algorithm** (R-19). The best Δ variant beats its level variant for every algorithm except linear, where the two are identical by construction. That identity is a sanity check of the Δ code: OLS with y(t) as an input absorbs the shift.
- **Only two configurations beat persistence:** lasso-Δ and ridge-Δ.
- **Every level-target tree ensemble, including both Adamo versions, is worse than persistence.** The worst sector is S3, which has the fewest training rows (267).
- **The hybrid fails in S1 and S2**, as the D-18 caveat predicted. It adds a·W with the *immediate* per-litre rise over a whole day's volume, so it overshoots when several episodes fall in 24 h.
- **The MLP with a level target diverges in S1.** Our MLP pipeline standardises the inputs but not the target. See open question Q4.

## 4. Stage B finalists: top 4 of Stage A on F1, F2, F2+EC (per sector) and pooled F1 [phase2_comparison; figures phase2_score_bar.png, phase2_heatmap.png]

The finalists are lasso-Δ, ridge-Δ, kNN-Δ and SVR-Δ: the top 4 by score, references excluded (R-17).

| Configuration | Score | Sectors > 0 | Mean MAE | MILP | Deployable |
|---|---|---|---|---|---|
| lasso, Δ, F0, per-sector (Stage A) | **0.037** | 2 | 5.060 | yes | no |
| lasso, Δ, F1, per-sector | 0.035 | 2 | 5.078 | yes | no |
| lasso, Δ, F1, pooled | 0.024 | **4** | 5.402 | yes | no |
| ridge, Δ, F0, per-sector (Stage A) | 0.008 | 3 | 5.305 | yes | no |
| lasso, Δ, **F2**, per-sector | 0.004 | 1 | 5.251 | yes | **yes** |
| lasso, Δ, **F2+EC**, per-sector | 0.001 | 1 | 5.269 | yes | yes, with an EC probe |
| persistence | 0 | 0 | 5.298 | yes | yes |
| kNN, Δ, F2+EC, per-sector | −0.000 | 4 | 5.170 | no | yes, with an EC probe |
| kNN, Δ, F1, per-sector | −0.007 | 4 | 5.220 | no | no |
| SVR, Δ, F1, per-sector | −0.047 | 2 | 5.565 | no | no |
| ridge, Δ, F1, per-sector | −0.072 | 2 | 5.633 | yes | no |

- The engineered past-only features (F1) do **not** improve the finalists on this validation split.
- The pooled lasso has the most sectors above 0 (4 of 5), but a lower score because of S3 (11.032 vs 9.240).

**What the winning lasso actually is** [phase2_linear_coefficients]:
- In S3, S4 and S5 the tuned penalty (α = 5.67) sets every coefficient to 0. The prediction is y(t) + the mean training Δ: persistence plus a constant drift.
- In S1 and S2 it keeps a negative coefficient on `soil_moisture` (mean reversion: wetter now → lower in 24 h) and a few weather inputs.
- **Its coefficient on `water_vol_to_24h` is 0 in every sector.**

## 5. Water response of the finalists (R-20, D-17) [phase2_water_response]

| Configuration | Model slope / event estimate (S1 / S2 / S3 / S4 / S5) | Flag |
|---|---|---|
| lasso, Δ, F0 (winner) | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | flat in S1–S5 |
| lasso, Δ, F2 (best deployable) | 0.04 / 0.00 / 0.00 / 0.00 / 0.00 | flat in S1–S5 |
| ridge, Δ, F0 | 0.06 / 0.02 / 0.02 / 0.04 / −2.41 | flat in S1–S5 |
| SVR, Δ, F1, pooled | 0.12 / 0.13 / 0.04 / 0.18 / −1.54 | flat in S2–S5 |
| XGBoost monotone, level (Adamo tuned) | 0.01 / 0.04 / 0.14 / 0.06 / −2.73 | flat in S1, S5 |
| Adamo reproduction | 0.04 / 0.10 / 0.05 / 0.06 / −7.87 | flat in S1, S3, S5 |

- The S5 ratios are negative only because the S5 event estimate is slightly negative, with a CI that spans 0.
- **No configuration has a usable water response in all sectors.**
- The models with the best MAE have the flattest responses. The two Adamo versions respond most, but they are 27–29 % worse than persistence on MAE.
- Why: the decision variable is the total planned volume over the next 24 h. The event curves show the effect fading within about 12 h, so 10 L at hour 1 and at hour 23 have very different effects on y(t + 24 h), and the 24-h total cannot tell them apart. See Q2.

## 6. The three selections (D-21; validation only)

| Role | Configuration | Score | Water response |
|---|---|---|---|
| Overall winner | lasso, Δ, F0, per-sector | 0.037 (2 of 5 sectors > 0) | **not usable for irrigation decisions** (zero in all sectors) |
| Best MILP-embeddable | the same model (linear); runner-up lasso, Δ, F1, per-sector (0.035) | 0.037 | **not usable** |
| Best deployable (F2 / F2+EC) | lasso, Δ, F2, per-sector | 0.004 (1 of 5 sectors > 0) | **not usable** |
| R-18 best Adamo | XGBoost monotone, level, F0, tuned | −0.270 | flat in S1, S5 |

**Plain statement.**
- On Track M validation, the best model beats persistence by a mean skill of 3.7 %, positive in only 2 sectors.
- It does so by learning a drift and mean-reversion correction to persistence, not the effect of irrigation.
- No candidate is both better than persistence and usable for irrigation decisions.
- Whether the 3.7 % is real will be tested once, in Phase 3, with the moving-block bootstrap.

## 7. Limitations of this phase
- The validation sets of S1, S2 and S3 are small: 157, 108 and 129 rows. One sector can move the score by several points.
- Stage B was restricted to the top 4 of the F0 screen (R-17). All four are linear or kernel models, so no tree ensemble was tried on F1, F2 or F2+EC.
- The MLP-level result reflects an unscaled target, not the algorithm's potential (Q4).
- The hybrid follows the R-21 design literally (a from the immediate rise, not tuned). Its failure is a property of that design.
