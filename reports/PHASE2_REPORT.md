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

---

# Checkpoint 2.5: Stage C after the Checkpoint-2 review (R-24 … R-28; validation only)

Every Stage C detail was written in DECISIONS D-22 … D-28 and ASSUMPTIONS A-23 … A-25 and committed (`b30ffcd`) **before** any Stage C code ran. The Stage C rows are `p2C-*` in results.csv (level `P2-C`, 210 rows). **The test set was not loaded.** `reports/test_log.csv` still holds only the 12 Phase-1 rows.

## 8. Measured water response by lag (D-23) [phase2_water_lags; figure phase2_response_curve.png]

**Definition.** Rise of the readings after the episode end relative to the pre-episode level, per litre. Median over episodes, with a bootstrap 95 % CI. Train + validation period:

| Sector | Lag 0–12 h: effect per L [95 % CI] | n | Lag 12–24 h: effect per L [95 % CI] | n |
|---|---|---|---|---|
| S1 | 0.044 [0.014, 0.091] | 33 | 0.010 [−0.012, 0.021] | 22 |
| S2 | 0.014 [0.005, 0.057] | 32 | 0.009 [0.000, 0.017] | 24 |
| S3 | 0.063 [0.004, 0.199] | 24 | 0.031 [−0.020, 0.198] | 23 |
| S4 | 0.026 [0.006, 0.071] | 78 | −0.003 [−0.057, 0.023] | 49 |
| S5 | −0.156 [−0.469, −0.039] | 51 | −0.141 [−0.206, 0.000] | 42 |

What this shows:
- **Water applied in the second half of the 24-h window** (lag 0–12 h before the target) has a measurable positive effect in S1–S4.
- **Water applied in the first half** (lag 12–24 h) has none that is significant in any sector. By the time of the target, the soil has largely returned to its baseline.
- This is the physical reason a 24-h water total is a weak input.
- Per D-27, `water_vol_0_12h` is therefore "cannot be checked" in every sector. `water_vol_12_24h` is checkable in S1–S4.

**Response curve** (training period, for hybrid v2), fitted as r(x) = r0·exp(−x/T) [phase2_response_fit]:

| Sector | r0 | T | Shape used |
|---|---|---|---|
| S1 | 0.31 % VWC/L | 0.8 h | own fit |
| S3 | 0.21 | 3.7 h | own fit |
| S4 | 0.18 | 6.4 h | own fit |
| S2, S5 | — | 2.5 h | pooled fit (no detectable own effect; D-23) |

In S5 the binned curve dips to about −1 % VWC per litre 5–15 h after the end. This is the daily drying cycle, not a water effect: S5 episodes are tiny and the baseline is a level, not a trend (A-23).

## 9. Stage C results (R-24) [phase2_stageC]

| Configuration | Label | Score ± seed std | Sectors > 0 | MAE S1 / S2 / S3 / S4 / S5 (% VWC) | Counterpart (score) | Change | Water check |
|---|---|---|---|---|---|---|---|
| lasso, Δ, F0_wt | C1 | 0.037 ± 0.000 | 2 | 7.294 / 4.821 / 9.294 / 1.722 / 2.168 | lasso Δ F0 (0.037) | 0.000 | fail |
| lasso, Δ, F1_wt | C1 | 0.029 ± 0.000 | 2 | 7.351 / 4.819 / 9.581 / 1.722 / 2.168 | lasso Δ F1 (0.035) | −0.006 | fail |
| xgb_mono, Δ, F0_wt | C1 | −0.002 ± 0.004 | 3 | 7.195 / 5.772 / 10.359 / 1.704 / 2.026 | xgb_mono Δ F0 (−0.046) | +0.044 | fail |
| xgb, Δ, F1 | C4, added after Checkpoint 2 review | −0.025 ± 0.014 | 3 | 6.979 / 6.482 / 10.714 / 1.654 / 2.037 | xgb Δ F0 (−0.037) | +0.011 | fail |
| xgb_mono, Δ, F1_wt | C1 | −0.048 ± 0.007 | 3 | 7.003 / 6.234 / 11.913 / 1.645 / 2.100 | xgb_mono Δ F0 (−0.046) | −0.002 | fail |
| hybrid_v2, Δ, F0_h | C2 | −0.059 ± 0.000 | 3 | 7.166 / 6.937 / 11.061 / 1.615 / 2.144 | hybrid v1 (−0.581) | +0.522 | **pass** |
| xgb_mono, level, F0_wt | C1, best Adamo with timing | −0.228 ± 0.025 | 2 | 7.210 / 6.497 / 16.452 / 2.237 / 2.077 | xgb_mono level F0 (−0.270) | +0.042 | fail |
| mlp_ts, level, F0 | C3 | −0.362 ± 0.098 | 0 | 8.649 / 6.954 / 17.528 / 2.273 / 2.654 | mlp level, bug B-01 (−2.622) | +2.260 | **pass** |
| mlp_ts, Δ, F0 | C3 | −0.396 ± 0.034 | 0 | 9.638 / 8.164 / 15.651 / 2.417 / 2.538 | mlp Δ, bug B-01 (−0.187) | −0.209 | fail |
| hybrid_wt, Δ, F0_wt | C1 | −0.551 ± 0.000 | 2 | 8.453 / 20.434 / 9.211 / 1.777 / 2.111 | hybrid v1 (−0.581) | +0.029 | **pass** |

Persistence MAE for comparison: 7.803 / 5.583 / 9.240 / 1.715 / 2.151.

What Stage C shows:
- **Water timing helps the tree models but not the winner.**
  - XGBoost-Δ improves by 0.044, the Adamo-type XGBoost by 0.042.
  - The lasso sets both windows to zero, exactly as it zeroed the 24-h total. F0_wt is therefore the same model as F0.
  - No Stage C model reaches a score above 0.037.
- **Hybrid v2 fixes the v1 failure.** It scores −0.059 against −0.581.
  - Tuned `a` is 0.17 / 0.04 / 0.13 / 0.05 / 0.41 per sector. In S1, S3 and S4 this is 0.3–0.6 of the measured lag-0 response r0.
  - It has the lowest S4 MAE of any configuration (1.615, persistence 1.715).
  - It is still worse than persistence in S2 and S3.
- **hybrid_wt repeats the v1 failure in S2** (MAE 20.4). Its fixed S2 coefficient (0.227 % VWC/L for the 12–24 h window) comes from 17 noisy training episodes and overshoots. This is the same design weakness as D-18.
- **MLP after the fix (B-01).**
  - The level variant is no longer divergent: −0.362, against −2.622.
  - It is still the weakest family: 0 of 5 sectors above persistence.
  - The Δ variant got worse with target scaling (−0.396 vs −0.187).
- **C4** (XGBoost-Δ on F1) gains 0.011 over F0 and stays below persistence.

## 10. R-25 water check for every configuration (D-27) [phase2_water_check, phase2_water_check_long, phase2_water_checkable]

**Checkable pairs** (measured CI lower bound > 0):

| Input | Checkable in | Cannot be checked |
|---|---|---|
| `water_vol_to_24h` | S1, S3, S4 | S2, S5 |
| `water_vol_12_24h` | S1, S2, S3, S4 | S5 |
| `water_vol_0_12h` | none | all sectors |

**Configurations that pass (6 of 59):**

| Configuration | Score |
|---|---|
| lgbm_mono, Δ, F0 | −0.051 |
| hybrid_v2, Δ, F0_h | −0.059 |
| hgb_mono, Δ, F0 | −0.083 |
| mlp_ts, level, F0 | −0.362 |
| hybrid_wt, Δ, F0_wt | −0.551 |
| hybrid v1, Δ, F0 | −0.581 |

**Every configuration with a score ≥ 0 fails.** Their water response is zero or below the threshold in at least one checkable sector. That includes all lasso, ridge, kNN and SVR variants, persistence and the winner.

PDP details of the Phase 3 models, as slope (% VWC per L) and rise over the median episode (% VWC):

| Model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| lasso Δ F0 | 0 / 0.00, **fail** | 0 / 0.00, cannot be checked | 0 / 0.00, **fail** | 0 / 0.00, **fail** | 0 / 0.00, cannot be checked |
| lasso Δ F2 | 0.0032 / 0.21, **fail** | 0 / 0.00, cannot be checked | 0 / 0.00, **fail** | 0 / 0.00, **fail** | 0 / 0.00, cannot be checked |
| lgbm_mono Δ F0 | 0.0033 / 1.02, pass | 0.0031 / 0.42, cannot be checked | 0.0092 / 0.58, pass | 0.0054 / 2.50, pass | 0 / 0.00, cannot be checked |

- **xgb_mono level F0_wt**, `water_vol_12_24h`: S1 0.0001 / 0.09 **fail**; S2 1.52 pass; S3 0.66 pass; S4 1.76 pass. `water_vol_0_12h` cannot be checked in any sector.
- **Adamo reproduction:** S1 0.49 **fail** (threshold 0.5, borderline); S3 0.32 **fail**; S4 1.47 pass.

**Caveat on the passing single-total models.** lgbm_mono and hgb_mono pass with the 24-h total `water_vol_to_24h`. Their monotone constraint guarantees a non-negative slope. Section 8, however, shows the real effect depends on *when* the water is applied, so a positive slope on the 24-h total is necessary but not sufficient for good irrigation decisions.

**Possible causes of S5's missing effect** (R-25; listed, not analysed):
1. **Flow rate.** 0.4 L/min (R-10) gives a median episode of 6.4 L, about 6 times less than S3/S4 (25.3 L). The expected rise is then below the probe's 1 % VWC resolution.
2. **Sensor placement.** The probe may sit outside the wetted bulb of the emitter, or deeper than the water front reaches in a short episode. The paper does not state the probe position (not stated in the paper).
3. **Faulty-reading rows.** S5 has the sawtooth pattern and below-floor readings flagged by the fault rule (A-19). The remaining readings may still hold drift that masks a small rise.
4. **Daily cycle.** S5's moisture has a strong daily swing (the dip in Fig. `phase2_response_curve`), which is larger than the expected rise of a 6-L episode. The level baseline does not remove it (A-23).

## 11. Roles after the replacement rule and the Phase 3 list (D-28, D-29) [phase2_phase3_list]

| Role | Incumbent (A/B) | Best Stage C | Decision | Selected |
|---|---|---|---|---|
| Overall winner | lasso Δ F0 (0.037) | lasso Δ F0_wt (0.037) | kept, +0.000 < 0.01 | **lasso Δ F0, per sector** |
| Best MILP-embeddable | lasso Δ F0 (0.037) | lasso Δ F0_wt (0.037) | kept | **lasso Δ F0, per sector** |
| Best deployable | lasso Δ F2 (0.004) | none | kept | **lasso Δ F2, per sector** |
| Best decision-usable (R-25) | lgbm_mono Δ F0 (−0.051) | hybrid_v2 (−0.059) | kept, −0.009 | **lgbm_mono Δ F0, per sector**: *not better than persistence* |
| Best Adamo (R-18) | xgb_mono level F0 (−0.270) | xgb_mono level F0_wt (−0.228) | **replaced**, +0.042 ≥ 0.01 | **xgb_mono level F0_wt, per sector** |

**Phase 3 models.** Each is evaluated once in-season and once on the dry-down test (R-28):
1. lasso Δ F0: overall winner and best MILP-embeddable.
2. lasso Δ F2: best deployable.
3. lgbm_mono Δ F0: best decision-usable.
4. xgb_mono level F0_wt: best Adamo.
5. persistence.

The Adamo reproduction is reported with its Phase 1 test numbers. It gets no new run.

## 12. Fairness note (R-26) and in-season R² at L3

Adamo's model has real skill **on the paper's target**. On the L0 target (published 24-h row-window mean, paper CV, in-season rows), persistence's R² is far below Adamo's [results.csv L0, cv_oof_pooled, in_season, mean of 5 seeds]:

| R² | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| Persistence | −3.008 | −0.687 | −1.317 | −0.572 | −1.365 |
| Adamo | 0.111 | 0.501 | 0.575 | 0.480 | 0.548 |

Adamo beats persistence in every sector. It loses to persistence only on the **true 24-h point target** (Track M). Our verdict is about that target, which is the quantity the MILP needs (R-01). It is not a claim that the paper's model is poor at the task it was trained for.

At L3 (Track M target, option-C split, validation, in-season) [results.csv L3, val]:

| R² | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| Persistence | −0.421 | −0.711 | 0.413 | 0.353 | 0.514 |
| Adamo reproduction | 0.137 | −1.166 | −0.141 | 0.269 | 0.587 |

On R², Adamo is ahead in S1 and S5 and behind in S2, S3 and S4. On MAE (the primary metric), it is behind persistence in every sector except S1 (7.014 vs 7.803).

## 13. Limitations of Stage C
- Stage C was one bounded round (R-24). The water-timing inputs were tried only with the configurations the reviewer listed, not with every algorithm.
- The lag-window effects use a level baseline (A-23). It is biased by the daily cycle, which makes the late lags look weaker than they may be.
- The decision-usable model's water response is checkable in only 3 sectors (S1, S3, S4); in S2 and S5 its use for decisions is untested.
