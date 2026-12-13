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
