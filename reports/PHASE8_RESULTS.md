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

---

## Step 8.1c: confirmation of arm R24 on fresh seeds, and the observed irrigation response (2026-12-14)

**Pre-registered** before any run in `PHASE8_PLAN.md` §1c (commit `e44e7bf`):
- P8-D24: the confirmation runs and the main-model rule;
- P8-D25: the irrigation-response check;
- P8-D26: the qualifiers.

The analysis code (`src/evaluation/phase8_confirm.py`, `src/evaluation/phase8_irrigation.py`, with tests) was committed in `2ba02f4`, before any seeds 47–51 purged record, confirmation water check or observed response was read.

### What ran
| run | where | what | records / refits |
|---|---|---|---|
| conf_R1, conf_R2 | Kaggle, code `b47d790` (unchanged) | E-res-pg (arm R24), sectors 1, 2 / 4, 5, seeds 47–51, purge outer and inner | 50 + 50 |
| conf_E1, conf_E2 | Kaggle, code `b47d790` (unchanged) | E-pg (ET-Eng-M), same | 50 + 50 |
| water check (b) | laptop, then Kaggle (code `84947fb`) | seed-47 refits of E-res-pg and E-pg, strict purge on the outer training rows, +10 … +180 min of water | 20 + 20 |
| irrigation check | laptop | events and observed change (P8-D25); no training | 610 events |

- **Records:** the 200 tasks are merged into the `res` record file (650 records), committed in `84947fb`.
  - Every task had exactly the Phase 7 test rows.
  - Every task is from commit `b47d790`.
  - There are exactly 25 records per model × sector.
- **Kaggle wall time:** 0.81, 0.84, 0.98 and 0.49 h.
- **Persist-24h:** taken from its existing seeds 47–51 records (no run).

**Water check: laptop result not usable for E-pg, so it was repeated on Kaggle as P8-D24 requires.**
- On the laptop, all 20 E-res-pg refits reproduced their records exactly, but only 16 of 20 E-pg refits did (max difference 0.14; `phase8_conf_water_laptop_identity.csv`).
- The laptop refits are deterministic (same result twice). An older Phase 7 E-pg record (seed 42, S1 fold 2) shows the same kind of laptop-vs-Kaggle difference. This is a platform effect on a few ET-Eng-M folds, not a code difference.
- Following P8-D24, the check was repeated on Kaggle with the committed `phase8_confirm` code (commit `84947fb`). The kernel is the runner notebook with its run cell replaced by `python -m src.evaluation.phase8_confirm --stage water`; every other cell is unchanged (code-file check, pinned packages, dataset check).
- The first Kaggle attempt stopped before any refit: the record path goes through `data/interim/phase7/..`, which Linux resolves only if that folder exists. The second attempt creates the empty folder in the kernel cell. No repository code was changed.
- **On Kaggle all 40 refits reproduce their records exactly** (max difference 0). The Kaggle tables are the reported ones (`phase8_conf_water_*.csv`); the laptop tables are kept as `phase8_conf_water_laptop_*`.

### The rule (P8-D24; `phase8_81c_rule.csv`)
**Purged, seeds 47–51, mean MAE** (per sector: mean over seeds of the fold mean):

| sector | E-res (R24) | E (ET-Eng-M) | Persist-24h |
|---|---|---|---|
| 1 | **1.327** | 1.923 | 1.378 |
| 2 | 1.086 | **0.827** | 1.049 |
| 4 | 1.814 | 1.931 | **1.791** |
| 5 | **1.945** | 2.234 | 2.193 |
| **mean of 1, 2, 4, 5** | **1.543** | 1.729 | 1.603 |

- **(a)** 1.543 < 1.729 (E) and 1.543 < 1.603 (Persist-24h): **met**.
- **(b)** Water check on Kaggle (`phase8_81c_water_verdict.csv`): 20/20 E-res-pg refits reproduce their records (max difference 0), and the share of negative responses is 0 % in all 20 sector × amount cells: **passed**. E-pg also passes (20/20, 0 %; reported, not part of the rule).
- **Outcome: R24 (E-res) becomes the main model of the paper material.** ET-Eng-M moves to the comparison models.

**Consistent with seeds 42–46:** the four-sector means were 1.532 (E-res), 1.698 (E) and 1.603 (Persist-24h). On both seed sets E-res is lowest, Persist-24h second, E third.

### "Beats" on purged seeds 47–51 (reported; not used by the rule; `phase8_81c_beats.csv`)
| model | vs Persist-24h | vs the other model |
|---|---|---|
| E-res | **S5** (23/25); not S1 (lower mean, 19/25), S2 (17/25), S4 (11/25) | beats E in **S1** (20/25) |
| E | **S2** (23/25) | beats E-res in **S2** (22/25) |

- No model beats Persist-24h in S1 or S4 on either seed set.
- E-res's S1 result repeats exactly: lower mean MAE than Persist-24h, but better in only 19 of 25 pairs, on both seed sets.
- On seeds 42–46, E-res also beat Persist-24h in S2; on seeds 47–51 it does not (1.086 vs 1.049).

### Other metrics, purged seeds 47–51 (`phase8_81c_metrics.csv`)
- **F1-macro** (S1 / S2 / S4 / S5): E-res 0.932 / 0.813 / 0.541 / 0.936; E 0.919 / 0.842 / 0.607 / 0.884; Persist-24h 0.896 / 0.845 / 0.596 / 0.943. E-res has the lowest F1-macro of the three in S4, as on seeds 42–46.
- **Stability across seeds:** the SD of the seed MAE in S1 is 0.072 for E-res and 0.471 for E. E's S1 mean rises from 1.689 (seeds 42–46) to 1.923; E-res's stays at 1.334 → 1.327.

### Water response under the purge (seed 47, Kaggle; `phase8_conf_water_boxstats.csv`)
Median predicted rise at +180 min (% VWC), S1 / S2 / S4 / S5: E-res-pg 0.494 / 0.089 / 0.035 / 0.133; E-pg 0.147 / 0.168 / 0.307 / 0.292. These are far smaller than the unpurged seed-42 refits of step 8.1b (for example E-res S1 7.25, E S1 3.43).

### Observed irrigation response: plausibility check (P8-D25; `phase8_irrigation*.csv`, `phase8_irrigation.md`)
**A plausibility check, not a validation of a causal effect.** The observed change mixes the event with other irrigation in the same 24-h window, weather and the daily cycle.

- **Events:** 610 (77 / 162 / 58 / 213 / 94 used in sectors 1–5; 6 dropped for a missing mean).
- **Event size:** the litres in the 24 h from the event start (the model's water input). Most events are not isolated: only 0–5 per sector have no other irrigation within 24 h before and after.
- **Reference drift** (rows without planned water): −0.12 / −0.08 / — / −0.61 / −0.96 % VWC.
- **Sector 3 has no usable reference** (20 such rows, fewer than 30), so its raw medians are used and marked. They swing from +22.6 to −20.0 % VWC between bins and are not informative.

**Observed effect** (median change of the bin's events minus the reference; compared bins with at least 5 events), % VWC:

| sector | ≈ +10 min (0–22 L) | ≈ +30 min (22–49.5 L) | ≈ +60 min (49.5–99 L) | ≈ +120 min (99–165 L) | ≈ +180 min (165–231 L) |
|---|---|---|---|---|---|
| 1 | too few | 0.38 | −3.00 | −2.33 | 1.47 |
| 2 | too few | −1.12 | 1.27 | 0.58 | 0.46 |
| 4 | 0.79 | 0.85 | 0.98 | −0.05 | −1.97 |
| 5 | 1.24 | 1.33 | 1.89 | 0.29 | too few |

The observed effects do not rise with the volume in any sector, and 5–6 of the compared cells per model are not positive. This is what to expect when irrigation is scheduled in response to the soil's state. The data therefore bound the predicted response only loosely.

**Flags: predicted median > 2 × observed effect** (all test rows):

| model | cells compared | > 2 × observed | observed effect not positive |
|---|---|---|---|
| E (seed 42, unpurged) | 20 | 4: S1 +30 (3.4×), S1 +180 (2.3×), S2 +180 (2.3×), S5 +120 (4.3×) | 6 |
| E-res (seed 42, unpurged) | 20 | **1: S1 +180 (7.25 vs 1.47, 4.9×)** | 6 |
| E-RL (seed 42, unpurged) | 20 | 3: S1 +30 (3.4×), S1 +180 (3.3×), S5 +120 (2.6×) | 6 |
| E-res-pg (seed 47, purged) | 17 | 0 | 5 |
| E-pg (seed 47, purged) | 17 | 0 | 5 |

- **As suspected, R24's sector-1 response at +180 min is flagged** (4.9 × the observed effect). It is not alone: E and RL are flagged in the same cell.
- **Observation (not a pre-registered flag):** the purged models (seed 47) predict much smaller rises than the observed effects. For example, in S5 at +60 min E-res-pg predicts 0.12 and E-pg 0.29, against an observed 1.89; in S4 both predict about 0 against 0.8–1.0.
  - So the unpurged models over-predict in a few cells, and the purged models under-predict in most cells with a positive observed effect.
  - Read with the caveat above, this suggests that the water response learned under the purge is weak. The step 8.1b dose-response numbers (unpurged) should not be reported without this check.

### Reading
1. **The pre-registered rule names R24 (E-res) the main model.** It has the lowest four-sector mean MAE under the purge on both seed sets (1.532 and 1.543) and passes the water check.
2. **The margin over Persist-24h is small** (1.543 vs 1.603 on the mean). Under the "beats" rule R24 wins only S5 on the fresh seeds (S2 and S5 on seeds 42–46). In S1 and S4 nothing beats Persist-24h.
3. **R24 is more stable than ET-Eng-M across seeds** (S1 SD 0.07 vs 0.47).
4. **Under the grouped CV the order reverses:** ET-Eng-M beats R24 in every sector (step 8.1b). The paper material must state both, with the purged results primary (P8-D17).
5. **The water response of every model is only loosely supported by the observed data.** The purged models respond weakly. The qualifier of message 5 (P8-D26: observational, not causal) applies, and the dose-response should be presented as a plausibility check only.

## Step 8.2: paper material (2026-12-14)

**Pre-registered** before any 8.2 refit, table or figure in `PHASE8_PLAN.md` §1d (commit `7bb3aaf`):
- P8-D27: the exact Kaggle kernel of the step 8.1c water re-check, saved in `notebooks/`, and the Linux path fix;
- P8-D28: framing (ET-Eng-M-Res24 main model, ET-Eng-M next to it, purged results first, caveats, the member's
  wording of key message 5, limitations and future work);
- P8-D29: refit rules (exact reproduction, tolerance 1e-9; laptop first, Kaggle if a refit does not reproduce);
- P8-D30: per-class F1 and confusion of the main model.

The code (`src/evaluation/phase8_refit.py`, `phase8_paper.py`, `src/viz/phase8_figures.py`, the `paper:` block of
`configs/phase8.yaml`) was committed in `8865463` before the Kaggle SHAP refit. `src/evaluation/phase8_paper_numbers.py`
and `tests/test_phase8_paper.py` were written after it (they read the finished tables only).

### Outputs
- `reports/paper/phase8/`: 12 tables as `.md` and 19 data files as `.csv`, `PAPER_NUMBERS.md` (names, main model and caveats, key
  messages, exploratory RL section, methods, limitations, future work, evidence map) and `paper_numbers.csv`
  (48 numbers, each with source file and selection).
- `reports/paper/phase8/figures/`: 10 figures (`.png` at 300 dpi and `.pdf`), descriptive names without numbers,
  `captions.md` with a colour table (Okabe–Ito; Persist-24h grey and dashed).

### Refits (P8-D29)
| refit | where | reproduces its records | used |
|---|---|---|---|
| Ridge water response, 4 configurations (90 fold models, seed 42) | laptop | 90/90 (max diff 0) | yes |
| SHAP, ET-Eng-M-Res24 (E-res-pg, seed 42, 20 fold models) | laptop | 20/20 (max diff 0) | yes |
| SHAP, ET-Eng-M (E-pg, seed 42, 20 fold models) | laptop | **18/20** (S1 fold 2: 0.114; S2 fold 3: 0.016) | **no** |
| SHAP, ET-Eng-M (same 20 fold models) | Kaggle, code `8865463` | 20/20 (max diff 0) | yes |

- The Kaggle session (`farmguard-phase8-shap82`, private; code dataset `farmguard-phase7-code-8865463`, records
  dataset `farmguard-phase8-shap-records`) verified all 428 code files against commit `8865463`, all 39 pinned
  packages and the dataset files; wall time 0.17 h. The output hashes match its log. The kernel is saved as
  `notebooks/phase8_shap_kernel.ipynb` (identical cells to the pushed kernel) with its metadata.
- The ET-Eng-M laptop/Kaggle difference is the platform effect seen in step 8.1c (4 of 20 seed-47 refits); seed 42
  S1 fold 2 was already noted there as differing on the laptop.
- The water-response figures use only refits already verified on Kaggle (steps 7.2, 7.3, 8.1b, 8.1c) and the Ridge
  refits above. Predicted vs observed, per-class F1 and confusion come from the records, without refits.

### Findings that are new in step 8.2
- **SHAP (purged, seed 42):** the 24-h soil-moisture statistics and the season inputs dominate both models. For
  ET-Eng-M the top inputs are `sm_max_24h`, `sm_mean_24h`, `sm_mean_6h`, `doy_sin` (mean |SHAP| 2.15, 1.89, 1.88,
  1.43 % VWC). For the tree part of ET-Eng-M-Res24 they are `sm_mean_24h`, `quarter`, `doy_sin`, `sm_min_24h`
  (0.22, 0.20, 0.18, 0.16); `water_vol_to_24h` is sixth (0.12). The Res24 values are about ten times smaller because
  o(t) is not attributed (`shap_importance.md`).
- **Ridge water response:** Ridge is not monotone. Its largest share of rows with a negative response per
  configuration is 100 % (Ridge-Base, grouped CV, S3), 62.7 % (Ridge-Eng, grouped CV), 58.3 % (Ridge-Eng, purged)
  and 20.5 % (Ridge-Base, purged) (`water_response.csv`).
- **Res24 F1-macro in S4:** part of its gap comes from 5 rows (over five seeds) predicted as Danger, a class absent
  from the S4 target, which then enters the macro average with F1 = 0 (`confusion_purged.csv`). Stated with caveat 4
  in `PAPER_NUMBERS.md`.
- Every other number in the paper material repeats a step 8.1b/8.1c result. The test
  `test_paper_numbers_match_the_rule` checks the four-sector means against `phase8_81c_rule.csv`, and
  `test_grouped_ablation_matches_phase7_decomposition` checks the ablation against Phase 7.

## After checkpoint 8.2: SHAP caption and irrigation timing (P8-D31, 2026-12-14)

Pre-registered in `PHASE8_PLAN.md` §1e (commit `24d7f85`) before the check was computed. No training, no refit.

### SHAP caption
The caption of `shap_importance_res24_and_et_eng_m` now says that the left panel explains only the correction on
top of the 24-h mean, which is why its scale is smaller, and that the x-axes differ. **Measured from
`shap_importance.csv`, the scale is about seven to ten times smaller, not "about ten":** ET-Eng-M / ET-Eng-M-Res24 =
9.7 for the largest input and 7.3 for the sum over all inputs. The caption gives both ratios.

### Do irrigation events start at lower soil moisture? (`phase8_82_irrigation_timing.csv`)
Primary measure: `soil_moisture` in the row before each event vs every row without irrigation.

| sector | events | median before events | median of rows without irrigation | difference | events below that median (%) | supports |
|---|---|---|---|---|---|---|
| 1 | 78 | 42.3 | 23.0 | +19.3 | 0.0 | no |
| 2 | 164 | 41.6 | 18.0 | +23.6 | 0.6 | no |
| 3 | 60 | 77.5 | 79.0 | −1.5 | 55.0 | yes |
| 4 | 213 | 80.0 | 79.0 | +1.0 | 33.8 | no |
| 5 | 95 | 70.9 | 64.0 | +6.9 | 10.5 | no |

**Pre-registered outcome: not supported (1 of 5 sectors; 3 needed).** The secondary measure (`sm_mean_24h`) gives the
same picture. In four sectors the soil is wetter before events than in the rows without irrigation. Rows with
planned water also have higher soil moisture than rows without it in S1, S2, S4 and S5 (+29.5, +28.5, +20.0,
+45.0 % VWC; S3: −8.5). **As P8-D31 requires, the Ridge discussion point is left out of `PAPER_NUMBERS.md`.**

**Post hoc, not used by the rule** (`phase8_82_irrigation_timing_in_season_posthoc.csv`). The rows without irrigation
include the long dry-down after the last event (S1: 5,939 rows; S2: 8,633), when the soil is dry and nothing is
irrigated. Restricting the comparison to the irrigation season (first to last event start):

| sector | median before events | median of in-season rows without irrigation | events below that median (%) | pattern |
|---|---|---|---|---|
| 1 | 42.3 | 51.0 | 89.7 | yes |
| 2 | 41.6 | 47.0 | 88.4 | yes |
| 3 | 77.5 | 76.3 | 48.3 | no |
| 4 | 80.0 | 81.0 | 54.0 | yes (difference −1.0) |
| 5 | 70.9 | 70.0 | 35.8 | no |

Within the season, events in S1 and S2 clearly start at lower moisture; S4 only marginally. **This does not line up
with where Ridge responds negatively** (largest share of negative rows per sector, `water_response.csv`): Ridge-Eng
58.2 % (grouped) and 58.3 % (purged) in S4, 62.7 % in S5 (grouped, where the in-season pattern is absent); Ridge-Base
100 % in S3 (grouped, where it is absent too); in S1 and S2, where the in-season pattern is clearest, Ridge's shares
are 0–20.3 %. So even the post-hoc result does not make the explanation likely for Ridge here. It is reported
for the member's decision only.

## Wording fixed by the member after P8-D31 (P8-D32, 2026-12-14)
- **In-season irrigation timing** (the post-hoc table above) stays in this file only, labelled post hoc; it is not
  in the paper material.
- **`PAPER_NUMBERS.md`** has one new discussion point, matching the paper's discussion: a check fixed in advance
  (P8-D31) supported the drier-soil explanation in 1 of 5 sectors (S3), so the cause of the wrong-signed water
  responses remains open. Its two numbers are in the evidence map, with `phase8_82_irrigation_timing.csv` as source.
- **SHAP caption** (`captions.md`) now reads "7–10 times smaller (9.7 for the largest input, 7.3 for the sum)", as in
  the paper text. The step 8.2 section above says "about ten times smaller"; that was written before the ratio was
  measured, and the measured ratio replaces it.
- No new runs.
