# Defense notes: soil-moisture prediction (FarmGuard-IS)

These are plain-English notes for the oral defense. The numbers come from `reports/REPORT.md`, which gives a source table for each one. MAE is the mean absolute error in % volumetric water content (% VWC).

## The story in five sentences

1. Adamo et al. (2026) predict each greenhouse sector's soil moisture 24 h ahead with XGBoost, and an optimiser (a MILP) uses that prediction to share out a limited water supply.
2. We reproduced their published accuracy approximately, using their data and their evaluation method (REPORT §3).
3. Their evaluation used a target that averages the next 144 rows and a shuffled cross-validation. When we used the true moisture 24 h later and a time-ordered split, simply predicting "no change" (persistence) became very hard to beat (REPORT §4).
4. Our best model is significantly more accurate than the strongest Adamo-type model (MAE −2.23 % VWC, 95 % CI [−2.61, −1.76], 4 of 5 sectors). It is not distinguishable from persistence (+0.16, CI [−0.23, +0.31]). The pre-set success criterion (beat both) is therefore not met (REPORT §6.3).
5. The most accurate models ignore the water input. The models that react correctly to water are slightly less accurate than persistence. So no model here is both more accurate than "no change" and usable for deciding irrigation (REPORT §7).

## Why each main choice was made

| Choice | Why |
|---|---|
| Reproduce first, under the paper's own protocol (Track R) | The supervisor's rule. It also shows that our code and data handling are right before we change anything. |
| True 24-h target and corrected data (Track M) | The optimiser needs the moisture 24 h after its decision. The published target is a mean over the next 144 rows, and when data are missing that window can stretch far beyond 24 h. The corrections are: the fault rule, the S5 flow rate, and pH/EC error codes set to missing. |
| Chronological split per sector, with 24-h gaps | Moisture series are autocorrelated. A shuffled split lets the model see rows from almost the same moment in training and in test. The 24-h gap stops a target from reaching into the next split. |
| A second, dry-down test set kept separate | After irrigation ends, moisture is flat and easy to predict. Mixing those rows in would inflate the scores. |
| MAE as the primary metric, R² secondary | R² mostly rewards telling the irrigated season apart from the dry plateau. Inside the season, Adamo's R² falls to 0.111–0.575. MAE is in the units an agronomist uses. |
| Persistence as the floor | For a 24-h point target, "no change" is the natural naive forecast. |
| Selection score = mean per-sector skill against persistence | Every sector counts equally, so the large S4/S5 sectors cannot hide failure in S1–S3. |
| Staged tuning (A: 20 trials, B: 50, C: 20 or 50), same budget per stage | Every algorithm gets the same tuning effort, so nothing wins just because it was tuned more. |
| Δ target (predict the change) | With strong persistence, learning the change is easier and safer than learning the level. Δ models won (REPORT §6.1). |
| Water check | The optimiser asks "what if I give more water?" A model that does not respond, or responds the wrong way, would mislead it, however accurate it is. |
| One test run with saved predictions | Every test number comes from one logged run. The analysis reads the saved file, so nothing can be quietly re-run until it looks better. |

## Committee questions with short answers

**1. Why is your winner almost persistence?**
Because 24 h ahead, "no change" really is close to the truth most of the time. The lasso is free to use every input, and on validation it chose to keep almost none:
- In S3, S4 and S5 every weight is zero. The model is persistence plus a constant drift (+0.934, +0.080 and −0.093 % VWC).
- In S1 and S2 it adds a pull towards the sector's usual level.

That is an honest result, not a bug. The data contain little signal beyond the current moisture that holds up from one part of the season to the next. On the test set it is not distinguishable from persistence: +0.155 % VWC, 95 % CI [−0.230, +0.312].

**2. Why no LSTM, when the proposal planned one?**
The reviewer decided against it (R-16) after the data audit, for three reasons:
- The in-season training sets are small: 267–4,389 rows per sector.
- They are full of gaps: the fault rule removes many readings, and S3 keeps only 1,413 of 10,100.
- They cover a single season.

Sequence models need long, continuous series, and on data like this they would overfit. The learning curve also shows the linear winner flat after 40 % of the training data. Sequence models stay in the plan for AquaGuard's own continuous field logs (REPORT §10).

**3. Is it fair to criticise the paper?**
We are careful not to (R-26). On the paper's own target, Adamo's model clearly beats persistence. Inside the season, its R² is 0.111–0.575 against persistence's −3.008 to −0.572. We also reproduced their Table 3 approximately.

Our point is narrower. The quantity the optimiser needs is the moisture exactly 24 h later, scored on later data. On that target and protocol, the advantage disappears. That is a finding about the target and the evaluation method, not about how well the authors built their model. We also gave their method its best chance: we tuned XGBoost with the same budget and added our water-timing inputs (M4).

**4. How do we know you didn't tune on the test set?**
Three independent pieces of evidence:
1. **Git history.** The decision rules were committed before the runs they govern. The Stage C design is in `b30ffcd`, before any Stage C run. The Phase 3 rules are in `c1afa05` and `657adc2`, before the single test run `454ef8a` (REPORT §5 has the table). For Phases 1 and 2 the rules were written first but committed together with the results. We say so openly.
2. **The test guard.** `src/models/phase3.py` refuses to run if `test_log.csv` already contains a `phase3` row. A unit test checks this.
3. **`reports/test_log.csv`.** It has exactly two blocks: one Phase 1 run of the fixed Adamo model, and one Phase 3 run. Every metric and figure was computed afterwards from the saved prediction file.

The one rule change made after writing the rules, D-34 (bootstrap blocks measured in hours rather than rows), was found on validation data and committed before the test run. And the result we report is unflattering: we did not beat persistence. Tuning on the test set would have tried to hide that.

**5. Can this model decide irrigation?**
No.
- The winner (M1) has a water weight of zero, so it predicts the same moisture whatever water you plan. Its model card lists deciding irrigation amounts as out of scope.
- The models that do pass the water check are M3 (LightGBM with monotone constraints) and M6 (hybrid v2). Both are a little less accurate than persistence: M3 by +0.381 % VWC, which is significant; M6 by +0.262, which is not. M6's water response in S5 is also suspect: S5's own events show no effect, and the size of its water scale there is unexplained (REPORT §7).
- For a real controller we recommend persistence plus a water-response term measured from irrigation events, and new field data that separates cause from effect (REPORT §10).

**6. Your Wilcoxon p-values are never below 0.05. Is anything significant?**
With 5 sectors, the two-sided Wilcoxon signed-rank test cannot reach p < 0.05 (smallest possible p = 0.0625); it is reported for completeness, and the verdict rests on the block bootstrap. We knew that before the test and wrote it down (D-31). Significance therefore rests on the moving-block bootstrap of the MAE difference. Its blocks are 24-h time blocks, so the dependence between nearby rows is kept within each block.

For the winner against the best Adamo model, the 95 % CI is [−2.611, −1.762], entirely below zero. Against persistence it is [−0.230, +0.312], which contains zero.

Be ready for the follow-up: the in-season test spans only 7–30 independent days per sector, 78 days in total (REPORT §5). The CIs account for that, which is why they are fairly wide. Weighting every row equally instead of every sector equally gives the same verdict (REPORT §6.4).

**7. Your model beats Adamo only because persistence does?**
Yes, and we say so openly. On the true 24-h target, persistence already beats the paper's method by a wide margin: Adamo reproduction − persistence = +2.938 % VWC, CI [+2.159, +3.337]. Our winner is essentially persistence: in S3–S5 it *is* persistence plus a constant drift. It inherits that margin.

So the contribution of this work is the **corrected evaluation**, not the model:
- showing, step by step (the ladder), that the published accuracy depends on the target definition and the shuffled CV;
- giving the honest baseline any future soil-moisture model for this MILP must beat;
- measuring how quickly irrigation water fades from the soil (REPORT §7).

**8. Does your model meet the proposal's KPI (RMSE < 3 % VWC)?**
No, and neither does persistence. In season, the winner's mean sector RMSE is 5.954 and persistence's is 5.946, and no sector is below 3 for either. On the flat post-season dry-down, persistence meets it (1.748) while the winner does not (9.652). At 24 h on this data the KPI depends on the period evaluated, not on the model. We therefore only credit a model with it if the model also beats persistence (REPORT §6.5).

**9. Why are your test errors so much larger than the paper's?**
The target and the protocol are different. The paper averages the next 144 rows and shuffles time windows into its folds. We predict the single reading 24 h later, on a later part of the season. Our ladder shows each step's effect on Adamo's pooled MAE:

| Step | What changes | Adamo pooled MAE |
|---|---|---|
| L0 | The paper's setup | 1.516 |
| L1 | Purged CV | 2.149 |
| L2 | True 24-h target | 2.666 |
| L3 | Chronological split (validation) | 3.863 |

The comparison with Table 3 is labelled "indicative" for this reason.

**10. Why did a simple lasso beat XGBoost?**
The signal is weak and the training sets are small, and the test period is later in the season than training. A flexible model fits patterns that do not carry over to that later period. The lasso shrinks almost everything to zero, which is what this data supports.

Tree models also struggle with level shifts. S3's mean moisture is 84.72 % VWC in training, 59.29 in validation and 87.92 in test. Level-predicting models therefore had biases of about −11 % VWC there.

**11. What did you find about the timing of irrigation?**
Moisture rises right after an irrigation and the rise decays with a time constant of 0.8–6.4 h, depending on the sector.
- Water applied 12–24 h after the decision, that is in the last 12 h before the target reading, has a measurable effect in S1–S4.
- Water applied 0–12 h after the decision, that is more than 12 h before the reading, has no detectable effect in any sector.

So the paper's single input "litres in the next 24 h" mixes useful and useless water. For AquaGuard, the decision should be planned in shorter windows or with a shorter horizon.

**12. Can AquaGuard's own sensor node run this?**
Yes, in a reduced form. M2 uses only inputs the node supplies: moisture, soil and air temperature, humidity, rain, radiation, the controller's water volumes, and the clock. It needs no pH or EC. Its in-season test MAE is 4.450 against M1's 4.112. It inherits M1's limitations. It fails the water check: in S1, S3 and S4 on the Phase 2 fit, and still in S1 and S4 after the refit, where S3 now passes.

**13. What are the biggest limitations?**
- One greenhouse and one season.
- Few in-season samples in S1–S3.
- A water effect confounded by the hysteresis controller.
- Integer moisture readings, so the resolution is 1 % VWC.
- The paper does not state its hyperparameters.
- No transfer test to open fields in Egypt.

**14. If you started again, what would you do differently?**
Collect a few weeks of deliberately varied irrigation, with randomised pulse times and volumes within safe agronomic limits. That gives an unconfounded water response. We would also define the decision in shorter time windows from the start.

## Numbers to remember

| Item | Value |
|---|---|
| In-season test MAE, unweighted mean over the 5 sectors | M1 4.112 · persistence 3.958 · best Adamo M4 6.346 · reproduction R0 6.895 |
| Winner − best Adamo | −2.234, 95 % CI [−2.611, −1.762]; 4 of 5 sectors won |
| Winner − persistence | +0.155, 95 % CI [−0.230, +0.312]; 1 of 5 sectors won |
| Pooled-row sensitivity (every row equal): winner − best Adamo; winner − persistence | −0.793 [−1.066, −0.488]; +0.007 [−0.128, +0.068] |
| KPI RMSE < 3 (in-season mean sector RMSE) | winner 5.954, persistence 5.946: neither meets it |
| Paper Table 3 MAE (p. 11), S1–S5 | 1.71 / 0.60 / 3.69 / 2.07 / 2.08 |
| Our reproduction under the paper's protocol, S1–S5 | 1.192 / 0.765 / 5.231 / 1.764 / 1.958 |
