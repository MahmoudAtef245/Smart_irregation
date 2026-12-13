# Phase 8 results

**Sources.** Every number below is copied from a table in `reports/tables/` (named next to it). The tables are computed from the Phase 8 baseline records (`data/interim/phase8/{persist,ridge,ridge_pg}/L0/tasks.jsonl`) and the Phase 7 record files. The plan is `reports/PHASE8_PLAN.md` (decisions P8-D01 … P8-D16).

**Model names.** Models are named by their Phase 7 IDs here; the paper names come in step 8.2:
- A = monotone XGBoost on F0; B = monotone XGBoost on F1;
- C = Extra Trees on F0; D = Extra Trees on F1;
- **E = monotone Extra Trees on F1, the recommended model (P7-D29, post hoc)**;
- F = XGBoost on F1;
- ENS = 0.5 B + 0.5 E, the candidate chosen by the pre-registered rule.

## Step 8.1: baselines (2026-12-13)

### What ran
- **Code**, committed before any run:
  - `f2bcc94`: `src/models/phase8_baselines.py`, `configs/phase8.yaml`, `tests/test_phase8_baselines.py`.
  - `0e4919a`, committed before any result was read: `src/evaluation/phase8_baselines.py`, `tests/test_phase8_tables.py`.
  - Plan amendments P8-D13 … P8-D16 before any run: `677ba4e`.
- **Runs**, on the laptop (Python 3.11.7; package versions stored in every record, P8-D16):

| run | configurations | sectors | seeds | records | file |
|---|---|---|---|---|---|
| persist | Persist-Last, Persist-24h | 1–5 | 42–51 | 500 | 17.2 MiB |
| ridge | Ridge-Base, Ridge-Eng | 1–5 | 42–46 | 250 | 11.8 MiB |
| ridge_pg | Ridge-Base, Ridge-Eng, purged outer and inner | 1, 2, 4, 5 | 42–46 | 200 | 11.5 MiB |

  Total task time: about 10 minutes (persist 0.1, ridge 6.3, ridge_pg 3.9 min).
- **Commit in the records:** the persist and ridge records carry `f2bcc94`. The ridge_pg records carry `0e4919a`, because the analysis code was committed while the runs were going and the third run started after that commit. `git diff f2bcc94 0e4919a` contains only the two new analysis files (`src/evaluation/phase8_baselines.py`, `tests/test_phase8_tables.py`); the baseline code and configs are identical.
- **Fold check (P8-D02):** each of the 950 tasks had exactly the test rows of the Phase 7 record for the same sector, seed and fold. No task stopped.
- **Persist-Last vs the Phase 4 L0 persistence records** (`phase8_persist_check.csv`): identical in 125/125 folds; every metric difference is 0.
- **Persist-24h fallback** (`phase8_81.md`): `sm_mean_24h` is missing in 39 / 32 / 48 / 27 / 32 rows of sectors 1–5: 0.41 / 0.27 / **4.29** / 0.21 / 0.27 % of the rows (sector 3 has only 1118 rows). These rows use `soil_moisture(t)`.
- **Ridge:** no column was dropped by the imputer.
  - The chosen alpha reached the edge of the pre-registered grid in some tasks (`phase8_ridge_alpha.csv`).
  - Ridge-Eng chose alpha = 10³, the upper edge, in 18 of 25 purged and 10 of 25 unpurged tasks of sector 4, and 4 of 25 unpurged tasks of sector 1.
  - The lower edge 10⁻³ was chosen in a few tasks of several sectors.
  - The grid stays as pre-registered. A wider grid might lower Ridge's error slightly in sector 4.

### Baselines, MAE and F1-macro per sector (`phase8_baselines_metrics.csv`; mean over seeds; every metric with SD in `phase8_81.md`)
| baseline | protocol | MAE S1 | S2 | S3 | S4 | S5 | F1 S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Persist-Last | seeds 42–46 | 3.307 | 1.953 | 13.250 | 3.198 | 4.074 | 0.524 | 0.597 | 0.282 | 0.389 | 0.494 |
| Persist-24h | seeds 42–46 | 1.379 | 1.053 | 12.457 | 1.791 | 2.192 | 0.894 | 0.845 | 0.260 | 0.595 | 0.943 |
| Ridge-Base | unpurged | 2.897 | 1.863 | 9.301 | 3.215 | 3.788 | 0.634 | 0.666 | 0.351 | 0.458 | 0.600 |
| Ridge-Eng | unpurged | 1.924 | 0.965 | 5.754 | 1.999 | 2.477 | 0.918 | 0.870 | 0.643 | 0.575 | 0.857 |
| Ridge-Base | purged | 3.977 | 2.220 | — | 3.340 | 4.270 | 0.654 | 0.626 | — | 0.436 | 0.541 |
| Ridge-Eng | purged | 2.714 | 1.359 | — | 2.071 | 2.980 | 0.857 | 0.871 | — | 0.588 | 0.836 |

- **Persistence and the purge:** the persistence baselines have no training step. Their purged numbers are their seeds 42–46 numbers.
- **Seeds 47–51:** they give Persist-Last 3.307 / 1.953 / 13.281 / 3.197 / 4.075 and Persist-24h 1.378 / 1.049 / 12.491 / 1.791 / 2.193.
- **Sector 3:** both persistence baselines are poor there (MAE 12.5–13.3). The target, the mean of rows t … t+143 of the file, often spans far more than 24 h in that sector (REPORT.md §11).

### MAE skill against Persist-Last (`phase8_skill.csv`; skill = 1 − MAE / MAE Persist-Last)
| model | protocol | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|---|
| E | unpurged | 0.773 | 0.742 | 0.767 | 0.591 | 0.660 |
| ENS | unpurged | 0.783 | 0.748 | 0.763 | 0.617 | 0.699 |
| E | seeds 47–51 | 0.746 | 0.733 | 0.776 | 0.587 | 0.693 |
| ENS | seeds 47–51 | 0.772 | 0.734 | 0.767 | 0.609 | 0.712 |
| E | purged | 0.489 | 0.595 | — | 0.395 | 0.416 |
| ENS | purged | 0.391 | 0.585 | — | 0.378 | 0.503 |
| Persist-24h | (all) | 0.583 | 0.461 | 0.060 | 0.440 | 0.462 |
| Ridge-Eng | unpurged | 0.418 | 0.506 | 0.566 | 0.375 | 0.392 |
| Ridge-Eng | purged | 0.179 | 0.304 | — | 0.352 | 0.269 |

A–D, F and Ridge-Base are in the table file.

### Pre-registered "beats" (`phase8_beats.csv`, `phase8_beats_summary.csv`)
The rule: lower mean MAE **and** lower fold MAE in at least 20 of the 25 seed–fold pairs.

**Unpurged, seeds 42–46** (5 sectors):

| model | Persist-Last | Persist-24h | Ridge-Base | Ridge-Eng |
|---|---|---|---|---|
| A | 5/5 | 4/5 (not S4) | 5/5 | 3/5 (not S3, S4) |
| B | 5/5 | 5/5 | 5/5 | 5/5 |
| C | 5/5 | 4/5 (not S5) | 5/5 | 4/5 (not S3) |
| D | 5/5 | 5/5 | 5/5 | 5/5 |
| **E** | 5/5 | 5/5 | 5/5 | 5/5 |
| **ENS** | 5/5 | 5/5 | 5/5 | 5/5 |
| F | 5/5 | 5/5 | 5/5 | 5/5 |

**Confirmation, seeds 47–51:**
- B, E and ENS beat both persistence baselines in 5/5 sectors.
- A beats Persist-Last in 5/5, and Persist-24h in 4/5 (not S4).

**Purged, seeds 42–46** (sectors 1, 2, 4, 5; persistence unchanged, Ridge purged):

| model | Persist-Last | Persist-24h | Ridge-Base (purged) | Ridge-Eng (purged) |
|---|---|---|---|---|
| A | 4/4 | **0/4** | 4/4 | 1/4 (S2 only) |
| B | 4/4 | **0/4** | 4/4 | 1/4 (S2 only) |
| **E** | 4/4 | **1/4 (S2 only)** | 4/4 | 3/4 (not S4) |
| **ENS** | 4/4 | **1/4 (S2 only)** | 4/4 | 2/4 (S2, S5) |

**Where E and ENS do not beat a baseline under the purge** (mean MAE of the model vs the baseline; pairs where the model is better):

| model | baseline | sector | MAE model | MAE baseline | pairs better | which has the lower mean MAE |
|---|---|---|---|---|---|---|
| E | Persist-24h | 1 | 1.689 | 1.379 | 10/25 | **Persist-24h** |
| E | Persist-24h | 4 | 1.936 | 1.791 | 11/25 | **Persist-24h** |
| E | Persist-24h | 5 | 2.377 | 2.192 | 12/25 | **Persist-24h** |
| E | Ridge-Eng (purged) | 4 | 1.936 | 2.071 | 18/25 | E (fewer than 20 pairs) |
| ENS | Persist-24h | 1 | 2.013 | 1.379 | 2/25 | **Persist-24h** |
| ENS | Persist-24h | 4 | 1.988 | 1.791 | 9/25 | **Persist-24h** |
| ENS | Persist-24h | 5 | 2.026 | 2.192 | 15/25 | ENS (fewer than 20 pairs) |
| ENS | Ridge-Eng (purged) | 1 | 2.013 | 2.714 | 19/25 | ENS (fewer than 20 pairs) |
| ENS | Ridge-Eng (purged) | 4 | 1.988 | 2.071 | 13/25 | ENS (fewer than 20 pairs) |

### The earlier clock-time experiment (`phase8_clocktime_summary.md`; REPORT.md §6, existing records only)
- **Setup:** the true clock-time 24-h target and a chronological split, with held-out test sets.
- **Result:** the winner was **not distinguishable from persistence** on the in-season test set: MAE difference +0.154 % VWC, 95 % CI [−0.230, +0.312], Wilcoxon p = 0.625, 1 of 5 sectors won.
- Every model was worse than persistence on the dry-down test set (the winner by +8.107, CI [+8.061, +8.224]).

### Reading
1. **Under the grouped CV (unpurged), the trained F1 models beat every simple baseline in every sector.** This holds for B, D, E, F and ENS, and again for B, E and ENS on fresh seeds 47–51. Their skill against Persist-Last is 0.59–0.79 (seeds 47–51, B, E and ENS: 0.59–0.78).
2. **The 24-h moving average (Persist-24h) is a strong baseline.** It needs no training and has skill 0.44–0.58 against Persist-Last in sectors 1, 2, 4 and 5.
3. **Under the purged CV, no trained model beats Persist-24h except in sector 2.**
   - In sectors 1, 4 and 5, Persist-24h has a lower mean MAE than E. In sectors 1 and 4 it is also lower than ENS. In sector 5 ENS is lower on the mean but better in only 15 of 25 pairs.
   - The trained models' advantage over a 24-h mean therefore depends on training rows that lie next to the test blocks.
   - This matches the clock-time experiment, where no model beat persistence.
4. **E and ENS still beat Persist-Last and Ridge-Base in every estimable sector under the purge.** E beats purged Ridge-Eng in 3 of 4 sectors, and ENS in 2.
5. **E vs ENS:** the "beats" outcomes against the baselines are the same or better for E than for ENS in every protocol. This agrees with the post-hoc recommendation P7-D29.

**Consequence for the paper framing (the member's decision):**
- The honest claim is narrower than "the models beat simple baselines".
- Under the stricter evaluation, a training-free 24-h moving average matches or beats every trained model in 3 of 4 estimable sectors.
- The models' clear advantage holds against last-value persistence and linear models, and against the 24-h mean only under the standard grouped CV.

---

## Amendment a (extended Ridge grid) and step 8.1b (two exploratory arms), 2026-12-13

**Framing (P8-D17, P8-D22).** The purged CV is the primary protocol; grouped-CV ("unpurged") numbers are shown next to it as standard but optimistic. Sector 3 appears under the grouped CV only (not estimable under the purge). This is a self-contained study of our own models; nothing here is compared with another study's results.

**Sources.** `reports/tables/phase8_81b*.csv` and `phase8_81b.md`, built by `python -m src.evaluation.phase8_81b` from the record files `data/interim/phase8/{ridge_ext,ridge_ext_pg,res}/L0/tasks.jsonl`, the step 8.1 records and the Phase 7 records. Water check: `reports/tables/phase8_res_water_{identity,boxstats}.csv` (copied unchanged from the Kaggle output).

**Names.** "Ridge-Base" / "Ridge-Eng" now mean the extended grid (P8-D18); the step 8.1 runs are "13-value grid". **E-res = arm R24** (residual over the 24-h mean, P8-D19); **E-RL = arm RL** (Δ over the last value, P8-D23). Both arms are **EXPLORATORY**: proposed after the step 8.1 results were seen. Neither replaces E (ET-Eng-M).

### What ran
| run | where | configurations | sectors | seeds | records | commit in records |
|---|---|---|---|---|---|---|
| ridge_ext | laptop | Ridge-Base, Ridge-Eng, alpha 10⁻³ … 10⁵ (17 values) | 1–5 | 42–46 | 250 | `5132f0b` |
| ridge_ext_pg | laptop | same, purged outer and inner | 1, 2, 4, 5 | 42–46 | 200 | `5132f0b` |
| res | Kaggle, 6 sessions | E-res-pg, E-RL-pg (purged); E-res, E-RL (unpurged) | 1, 2, 4, 5 / 1–5 | 42–46 | 200 + 250 | `b47d790` |
| res_water | Kaggle | water check, E-res and E-RL, seed 42 (unpurged refits) | 1–5 | 42 | — | `b47d790` |

- **Code** was committed before every run: `5132f0b` (extended grid), `b47d790` (both arms, analysis code and tests; before any 8.1b or extended-grid result was read).
- **Arm RL reuses existing code:** the Phase 4 Δ target (`target: delta`), already inherited by `MonoETCandidate`. Only two configurations were added.
- **Fold check:** every task had exactly the Phase 7 test rows; no task stopped.
- **Kaggle wall time:** purged sessions 2.09 and 2.29 h; unpurged 2.48–2.91 h; water check 0.06 h.

### Amendment a: Ridge, 13-value vs extended grid (`phase8_81b_ridge_grids.csv`)
- **The extended grid changes almost nothing.** In 15 of 18 protocol × baseline × sector cells the mean MAE is identical, because the inner CV chose the same alpha in every task.
- **Differences:** unpurged Ridge-Base S3 9.301 → 9.428 (2 of 25 tasks moved, both to 10⁵); purged Ridge-Eng S1 2.714 → 2.728 and S4 2.071 → 2.075 (1 of 25 tasks each). No task got a lower MAE with the extended grid.
- **Edges:** the new upper edge 10⁵ was chosen in 2 tasks (unpurged Ridge-Base, S3). The lower edge 10⁻³ is unchanged (it is the same in both grids).
- **The 13-value grid's upper-edge choices (10³) were not a binding limit for Ridge's accuracy**: given a wider range, the inner CV almost always picked the same value. The extended grid is the reported baseline (P8-D18), although in S3 it is slightly worse.

### Step 8.1b: mean MAE (`phase8_81b_metrics.csv`; mean over seeds; SD in `phase8_81b.md`)
**Purged (primary), seeds 42–46**

| model | S1 | S2 | S4 | S5 | mean of 4 |
|---|---|---|---|---|---|
| E (ET-Eng-M) | 1.689 | **0.791** | 1.936 | 2.377 | 1.698 |
| ENS | 2.013 | 0.810 | 1.988 | 2.026 | 1.709 |
| **E-res (R24)** | **1.334** | 1.003 | 1.811 | 1.980 | **1.532** |
| **E-RL (RL)** | 1.547 | 1.046 | 1.836 | **1.949** | 1.594 |
| Persist-24h | 1.379 | 1.053 | **1.791** | 2.192 | 1.603 |
| Persist-Last | 3.307 | 1.953 | 3.198 | 4.074 | 3.133 |
| Ridge-Eng | 2.728 | 1.359 | 2.075 | 2.980 | 2.286 |

**Unpurged (grouped CV, standard but optimistic), seeds 42–46**

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| E | 0.751 | 0.503 | **3.091** | 1.309 | 1.384 |
| ENS | **0.718** | **0.492** | 3.138 | **1.225** | **1.225** |
| E-res | 0.986 | 0.786 | 6.710 | 1.575 | 1.674 |
| E-RL | 1.083 | 0.761 | 5.107 | 1.501 | 1.549 |
| Persist-24h | 1.379 | 1.053 | 12.46 | 1.791 | 2.192 |
| Persist-Last | 3.307 | 1.953 | 13.25 | 3.198 | 4.074 |
| Ridge-Eng | 1.924 | 0.965 | 5.754 | 1.999 | 2.477 |

"Mean of 4" is the unweighted mean of the four sector MAEs (computed from `phase8_81b_fold_metrics.csv`).

### "Beats" (lower mean MAE AND better in ≥ 20 of 25 seed–fold pairs; `phase8_81b_beats.csv`)
**Purged, sectors 1, 2, 4, 5**

| model | vs Persist-Last | vs Persist-24h | vs Ridge-Eng | vs E | E beats it |
|---|---|---|---|---|---|
| E-res | 4/4 | **2/4** (S2 20/25, S5 22/25) | 4/4 | 1/4 (S1, 20/25) | 1/4 (S2, 24/25) |
| E-RL | 4/4 | **1/4** (S5 21/25) | 4/4 | 1/4 (S5, 20/25) | 1/4 (S2, 25/25) |
| E | 4/4 | 1/4 (S2) | 3/4 | — | — |
| ENS | 4/4 | 1/4 (S2) | 2/4 | — | — |

- **Near misses:** E-res vs Persist-24h in S1: lower mean MAE (1.334 vs 1.379) but better in only 19/25 pairs. In S4 no model beats Persist-24h; E-res is the closest (1.811 vs 1.791, 11/25).
- **Arm vs arm:** purged, E-res beats E-RL in S1 (21/25) and E-RL beats E-res nowhere. Unpurged, E-RL beats E-res in S3 only (24/25); E-res beats E-RL nowhere.
- **Persist-24h beats neither arm in any sector** (purged or unpurged).

**Unpurged, all 5 sectors:** both arms beat Persist-Last, Persist-24h and Ridge-Base in 5/5 sectors and Ridge-Eng in 4/5 (not S3). **E beats both arms in 5/5 sectors; neither arm beats E anywhere.**

### MAE rise under the purge (`phase8_81b_messages.csv`, message 1)
| model | mean of S1, S2, S4, S5 | per-sector range |
|---|---|---|
| E | +72.1 % | +47.9 … +124.9 % |
| ENS | +86.8 % | +62.3 … +180.4 % |
| E-res | **+22.0 %** | +14.9 … +35.3 % |
| E-RL | **+30.3 %** | +22.3 … +42.8 % |

The arms lose much less accuracy under the purge than E. Reading (an interpretation, not a test): a model that only predicts the departure from a past reading relies less on training rows next to the test block, so it gains less from them in the grouped CV and loses less when they are removed. The purge also keeps only 72.9 % of the outer training rows on average [62.5, 82.5], so part of every rise is less training data.

### Skill against Persist-Last (`phase8_81b_skill.csv`)
| model | purged (S1, S2, S4, S5) | unpurged (S1–S5) |
|---|---|---|
| E | 0.39–0.60 | 0.59–0.77 |
| E-res | 0.43–0.60 | 0.49–0.70 |
| E-RL | 0.43–0.53 | 0.53–0.67 |
| Persist-24h | 0.44–0.58 | 0.06–0.58 |

### F1-macro (classes of the paper's Fig. 5; `phase8_81b_metrics.csv`)
- **Purged:** E-res 0.932 / 0.819 / 0.528 / 0.945 (S1 / S2 / S4 / S5); E-RL 0.930 / 0.807 / 0.632 / 0.918; E 0.956 / 0.846 / 0.610 / 0.878; Persist-24h 0.894 / 0.845 / 0.596 / 0.943.
- **Unpurged:** both arms have lower F1-macro than E in every sector (largest gaps: E-res S4 0.594 vs 0.824; E-res S3 0.532 vs 0.710).
- The arms' MAE gains under the purge do not always carry over to the class labels: in S4, E-res has the lowest purged F1-macro of the tree models (0.528; Ridge-Base 0.436 is lower).

### Water check (step 7.2 method; seed-42 unpurged refits; `phase8_81b_water.csv`)
- **Every refit reproduced its record exactly** (50/50 tasks; max |refit − record| = 0).
- **Neither arm ever predicts lower moisture when water is added** (share of negative responses 0 % in all 25 sector × amount cells of each arm). Zero responses: mean 9.5 % (E-res), 11.1 % (E-RL), 9.3 % (E).
- **Median predicted rise, mean over the five sectors (% VWC):**

| added water | E | E-res | E-RL |
|---|---|---|---|
| +10 min | 0.186 | 0.090 | 0.099 |
| +30 min | 0.580 | 0.178 | 0.388 |
| +60 min | 0.933 | 0.340 | 0.659 |
| +120 min | 1.210 | 0.973 | 1.059 |
| +180 min | 1.427 | 2.035 | 1.549 |

- **Per sector at +180 min** (median, % VWC): E-res 7.25 / 0.56 / 1.58 / 0.19 / 0.60 (S1–S5); E-RL 4.87 / 0.56 / 1.21 / 0.34 / 0.76; E 3.43 / 1.05 / 1.13 / 0.30 / 1.22. **E-res's +180-min mean is driven by sector 1** (7.25 % VWC, about twice E's). On the five-sector mean, both arms respond less than E to +10, +30 and +60 min.
- The purged arms (E-res-pg, E-RL-pg) were not refitted; their monotonicity is covered by the unit test (`tests/test_phase8_residual.py`), as pre-registered (P8-D19).
- As for E: this response is learned from observational data and is not validated as causal.

### Reading
1. **Under the primary (purged) protocol, the arms improve on E in 3 of 4 sectors on the mean** (S1, S4, S5), and E-res has the lowest four-sector mean MAE of all models (1.532, vs 1.603 for Persist-24h and 1.698 for E). **Under the pre-registered "beats" rule the picture is weaker:** against Persist-24h, E-res wins 2 sectors (S2, S5), E-RL 1 (S5), E 1 (S2) and ENS 1 (S2). Against E, E-res wins S1 and E-RL wins S5, while E beats both arms in S2.
2. **Under the grouped CV, E beats both arms in every sector**, by a wide margin in S3.
3. **The choice between the arms and E therefore depends on the protocol.** Neither arm dominates E under both. The arms are much less sensitive to the purge (+22 % and +30 % vs +72 %).
4. **No model beats Persist-24h in S1 or S4 under the purge.** E-res comes close in S1 (19/25 pairs) and in S4 is 0.02 % VWC behind.
5. **Both arms pass the water check** (no negative responses), but their dose response differs from E's: smaller for short irrigations, and in sector 1 much larger for long ones.
6. **These are exploratory results.** The arms were defined after the step 8.1 results were seen. Neither replaces E unless the member decides so (P8-D19, P8-D23).
