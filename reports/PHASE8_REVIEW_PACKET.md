# Phase 8 review packet

**What this file is.** The Phase 8 checkpoints. The Phase 7 packet (`reports/PHASE7_REVIEW_PACKET.md`) keeps the step 8.0 checkpoint and the list of items to fix before any push.

**Related files.** Plan: `reports/PHASE8_PLAN.md`. Results: `reports/PHASE8_RESULTS.md`. Commands: `reports/PHASE8_README.md`.

**Branch.** `phase7-followup`. **Nothing pushed.**

---

## Step 8.1: baselines — CHECKPOINT 8.1 (2026-12-13)

### Answers to the two small reports (checkpoint 8.0 message)
- **(a) Fig. 5, sector 4 swap.** Two pre-Phase 7 files have Excess and Saturation exchanged:
  - `configs/audit.yaml`, key `paper_fig5_class_pct`, sector 4: `Excess: 4.9, Saturation: 5.0`;
  - `reports/tables/00_class_distribution_vs_paper.csv`, row "4, paper Fig. 5 (p. 10)": Excess 4.9, Saturation 5.0.

  **Correct: Excess 5.0 %, Saturation 4.9 %.** The source is the figure image embedded in `p2irre.pdf`, page 10 (1480 × 764 px, extracted without re-rendering). The "5.0%" leader line ends on the slice the legend labels Excess, the "4.9%" line on Saturation (P7-D22). The comparison document's Table 9 already has the correct values.
- **(b) HEAD after the 8.0 commit:** `d260b322b42bc0b58d8b6af818ac53de3539bda8`. The recap box showed a wrong hash.

### What was done
- **Before any run**, the member's answers were recorded as amendments in `PHASE8_PLAN.md` §1a (commit `677ba4e`):
  - P8-D13: one-hot encoding of `quarter` and `day_period`, fitted on the training fold only;
  - P8-D14: paper material in `reports/paper/phase8/`;
  - P8-D15: the clock-time experiment comes from REPORT.md §6. The comparison document's §11 citation was added to the items to fix before any push;
  - P8-D16: the environment in every record.
- **Code with tests, committed before any run:** `f2bcc94`. **Analysis code, committed before any result was read:** `0e4919a`.
- **Runs on the laptop:** 950 baseline tasks, about 10 minutes in total. The fold check (P8-D02) passed for every task.
- **Tables:** `reports/tables/phase8_*`. The readable version is `phase8_81.md`. Write-up: `PHASE8_RESULTS.md`, step 8.1.

### Commits
| commit | content |
|---|---|
| `677ba4e` | plan amendments P8-D13 … P8-D16 (before any run) |
| `f2bcc94` | baseline code, config, 7 tests (before any run) |
| `0e4919a` | 8.1 analysis code, 2 tests (before any result was read) |
| this checkpoint | records, tables, write-up |

### Key results
**Unpurged, seeds 42–46** (beats = lower mean MAE and better in ≥ 20 of 25 seed–fold pairs):
- B, D, E, F and ENS beat all four baselines (Persist-Last, Persist-24h, Ridge-Base, Ridge-Eng) in all 5 sectors.
- A does not beat Persist-24h in S4, or Ridge-Eng in S3 and S4.
- C does not beat Persist-24h in S5, or Ridge-Eng in S3.

**Seeds 47–51:**
- B, E and ENS beat both persistence baselines in all 5 sectors.
- A does not beat Persist-24h in S4.

**Purged, sectors 1, 2, 4, 5:**

| model | Persist-Last | Persist-24h | Ridge-Base | Ridge-Eng |
|---|---|---|---|---|
| A | 4/4 | 0/4 | 4/4 | 1/4 |
| B | 4/4 | 0/4 | 4/4 | 1/4 |
| E | 4/4 | 1/4 (S2) | 4/4 | 3/4 (not S4) |
| ENS | 4/4 | 1/4 (S2) | 4/4 | 2/4 (S2, S5) |

**Persist-24h has a lower purged mean MAE than E in S1, S4 and S5:**

| sector | E | Persist-24h | pairs where E is better |
|---|---|---|---|
| 1 | 1.689 | 1.379 | 10/25 |
| 4 | 1.936 | 1.791 | 11/25 |
| 5 | 2.377 | 2.192 | 12/25 |

**Skill against Persist-Last:**

| model | unpurged | purged |
|---|---|---|
| E | 0.59–0.77 | 0.40–0.60 |
| ENS | 0.62–0.78 | 0.38–0.59 |
| Persist-24h | 0.44–0.58 (0.06 in S3) | same |

**Clock-time experiment (REPORT.md §6):** the winner was not distinguishable from persistence (+0.154 % VWC, 95 % CI [−0.230, +0.312]), and every model was worse than persistence on the dry-down test set.

### Checks
- **Fold check:** 950/950 tasks have exactly the Phase 7 test rows.
- **Persist-Last vs the Phase 4 L0 persistence records:** identical (125/125 folds, every |Δ| = 0).
- **Phase 8 record files:** persist 500, ridge 250, ridge_pg 200 records (as planned), 0 duplicate keys; 17.2, 11.8 and 11.5 MiB.
- **Phase 7 record check** (`phase7_records_check --since 434c5e3 2a248fd 32e0c9d --all-files --sizes`): append-only; the main file is identical to its blob at 32e0c9d; 2050 records, 0 duplicate keys.
- **File sizes:** 5648 files checked (HEAD tree + 15 staged), none over 95 MB; the largest is still the frozen Phase 7 main file (86.9 MB).
- **Git diff:**
  - `8935afb..` shows M only for `.gitignore` and `README.md` (both from `b27bad8`);
  - `b27bad8..` shows M only for Phase 7 files.
- **Tests:** `pytest tests`, 78 passed (69 existing + 9 new).

### Deviations, new assumptions, things that look suspicious
- **ridge_pg records carry commit `0e4919a`.** The analysis code was committed while the runs were going, so HEAD moved before the third run started. The baseline code and configs are identical between `f2bcc94` and `0e4919a`; the commit added only `src/evaluation/phase8_baselines.py` and `tests/test_phase8_tables.py`.
- **Persist-24h fallback in sector 3:** 4.29 % of the rows (48 of 1118) use `soil_moisture(t)` because `sm_mean_24h` is missing; elsewhere it is 0.2–0.4 %.
- **Ridge alpha at the grid edge:** Ridge-Eng chose alpha = 10³ (the upper edge) in 18 of 25 purged tasks of S4, and the lower edge 10⁻³ in some tasks. The grid stays as pre-registered; this is reported as a limitation of the Ridge baseline.
- **Is Persist-24h "too good"?** It was checked for leakage. It uses only readings up to row t (`sm_mean_24h`, a past-only window of 144 slots ending at t), and its numbers are the same on both seed sets. Its strength is real: the target is the mean of rows t … t+143, and a past 24-h mean is a close proxy for it wherever moisture changes slowly.
- **Nothing in the model results was changed or re-run.**

### Open questions for the member
1. **Framing (needed before 8.2).** Under the purged CV, a training-free 24-h moving average matches or beats every trained model in sectors 1, 4 and 5. Which framing should the paper material take? Options:
   - (a) lead with the grouped-CV results and present the purged results and Persist-24h as the main limitation;
   - (b) lead with the purged comparison, so the claim is "beats last-value persistence and linear baselines; not a 24-h mean except in S2";
   - (c) both protocols side by side with equal weight.
2. **Persist-24h in the paper:** should it get its own name and colour in every figure, as a baseline? (It is already in the naming list.)
3. **Ridge grid:** keep the pre-registered grid and report the edge choices as a limitation (my default), or re-run Ridge with a wider grid, labelled as requested after results?

### Next
Stop here. Step 8.2 (paper material) only after approval. Nothing has been pushed.

---

## Amendment a and step 8.1b — CHECKPOINT 8.1b (2026-12-13)

### What was done
- **Before any run**, the Checkpoint 8.1 decisions and the member's addition were recorded in `PHASE8_PLAN.md`: P8-D17 … P8-D21 (`e9cbeb1`), P8-D22 and P8-D23 (`b47d790`).
- **Amendment a (laptop):** Ridge-Base and Ridge-Eng re-run with alpha 10⁻³ … 10⁵ (17 values), unpurged (250 tasks) and purged (200 tasks). The extended grid is now the reported Ridge baseline.
- **Step 8.1b (Kaggle, EXPLORATORY):** monotone Extra Trees on F1 with two offsets, same features, constraint, search space, 30 trials and purge as E:
  - **arm R24 (E-res):** prediction = `sm_mean_24h` + model output (new class `ResMonoETCandidate`, falls back to `soil_moisture` like Persist-24h);
  - **arm RL (E-RL):** prediction = `soil_moisture(t)` + model output. **This reuses the existing Phase 4 Δ target** (`target: delta`), which `MonoETCandidate` already inherits; only configurations were added.
  - Purged on sectors 1, 2, 4, 5 and unpurged on all five; seeds 42–46; 450 tasks in six private sessions from commit `b47d790` (the purged sessions of both arms ran first).
  - Water check on Kaggle: seed-42 refits of both unpurged arms.
- **Tables:** `reports/tables/phase8_81b*`, readable version `phase8_81b.md`. Write-up: `PHASE8_RESULTS.md`, section "Amendment a … and step 8.1b".

### Commits
| commit | content |
|---|---|
| `e9cbeb1` | plan amendments P8-D17 … P8-D21 (before any run) |
| `5132f0b` | extended-grid code, configs, tests (before the run) |
| `b47d790` | both arms (code, configs, unit tests incl. monotone in water), 8.1b analysis code and tests, P8-D22/P8-D23; before any 8.1b or extended-grid result was read |
| this checkpoint | ridge_ext, ridge_ext_pg and res records, water-check tables, 8.1b tables, write-up |

### Kaggle
- **Code dataset:** `farmguard-phase7-code-b47d790` (private), zip `data/external/phase7_kaggle/farmguard_phase7_code_b47d790414.zip`, SHA-256 `db97c89d2fecaa88cd83e09f4bc68e72847ecbbf6253ec0cd572fe8c69bebad2`.
- **Sessions (all private, CPU):**

| session | configurations | sectors | records | wall time | output zip SHA-256 (first 12) |
|---|---|---|---|---|---|
| farmguard-phase8-res-pg1 | E-res-pg, E-RL-pg | 1, 2 | 100 | 2.09 h | `676b4bad9c04` |
| farmguard-phase8-res-pg2 | E-res-pg, E-RL-pg | 4, 5 | 100 | 2.29 h | `aae4f670cf08` |
| farmguard-phase8-res-r1 | E-res | 1, 2, 3 | 75 | 2.48 h | `622da35ce0fd` |
| farmguard-phase8-res-r2 | E-res | 4, 5 | 50 | 2.86 h | `2a705be30ebc` |
| farmguard-phase8-res-l1 | E-RL | 1, 2, 3 | 75 | 2.87 h | `1240ca33df6f` |
| farmguard-phase8-res-l2 | E-RL | 4, 5 | 50 | 2.91 h | `73ee0d928266` |
| farmguard-phase8-res-water | water check, seed 42 | 1–5 | — | 0.06 h | `595bd855dcb8` |

  Every downloaded zip matches the SHA-256 printed in its session log. The water session read the merged records from the private dataset `farmguard-phase8-res-records`.

### Key results (purged = primary; details and SD in `PHASE8_RESULTS.md`)
**Ridge, extended vs 13-value grid:** identical mean MAE in 15 of 18 cells; three cells changed by +0.004 … +0.13 (1–2 tasks each moved to a larger alpha); no task improved. The new upper edge 10⁵ was chosen in 2 tasks (unpurged Ridge-Base, S3).

**Purged mean MAE, sectors 1, 2, 4, 5:**

| model | S1 | S2 | S4 | S5 | mean of 4 |
|---|---|---|---|---|---|
| E | 1.689 | 0.791 | 1.936 | 2.377 | 1.698 |
| E-res (R24) | 1.334 | 1.003 | 1.811 | 1.980 | 1.532 |
| E-RL (RL) | 1.547 | 1.046 | 1.836 | 1.949 | 1.594 |
| Persist-24h | 1.379 | 1.053 | 1.791 | 2.192 | 1.603 |

**Beats (purged):**
- vs Persist-24h: E-res 2/4 (S2, S5); E-RL 1/4 (S5); E 1/4 (S2); ENS 1/4 (S2).
- Arm vs E: E-res beats E in S1, E-RL in S5; E beats both arms in S2.
- Both arms beat Persist-Last and Ridge-Eng in 4/4.

**Unpurged:** E beats both arms in all 5 sectors; both arms beat both persistence baselines and Ridge-Base in 5/5.

**MAE rise under the purge:** E-res +22.0 %, E-RL +30.3 %, E +72.1 %, ENS +86.8 %.

**Water check:** refits identical to the records (50/50); no negative response for either arm. At +180 min, E-res's median rise in S1 is 7.25 % VWC (E 3.43).

**Six key messages (P8-D17), checked against the tables (`phase8_81b_messages.csv`):**
1. Purge inflation 68–103 %: **supported** (A +68.5, E +72.1, ENS +86.8, B +103.4 %). Caveat: the purge also keeps only 72.9 % of the training rows [62.5, 82.5], so part of the rise is less data. The arms' rise is much smaller (+22, +30 %).
2. ET-Eng-M about 28 % lower MAE than XGB-Base-M under the purge: **supported** (27.8 %, 23.2–35.6 % per sector). Feature effect alone (XGB-Eng-M vs XGB-Base-M): 12.1 % (6.0–15.7 %).
3. Persist-24h matches or beats the tree models in S1, S4, S5 under the purge: **supported for the step 8.1 models**, with the nuance that ENS has a lower mean in S5 (15/25 pairs). **The exploratory arms change this for S5** (both beat Persist-24h there) and E-res has a lower mean in S1 (19/25 pairs).
4. The monotone constraint costs almost no accuracy and removes wrong water responses: **supported under the grouped CV only** (unconstrained models were not run with the purge).
5. The models respond to planned irrigation: **supported**; must be stated as learned from observational data, not validated as causal.
6. Rare classes explain the F1-macro behaviour: **supported for S3 (Stress) and S4 (Saturation)**: F1 0 with no training rows of the class.

### Checks
- **Fold check:** every task of ridge_ext, ridge_ext_pg and res had exactly the Phase 7 test rows.
- **Phase 8 record files:** ridge_ext 250, ridge_ext_pg 200, res 450 records (as planned), 0 duplicate keys; 11.8, 11.5 and 29.9 MiB; commits `5132f0b`, `5132f0b`, `b47d790`.
- **Phase 7 record check** (`phase7_records_check --since 434c5e3 2a248fd 32e0c9d --all-files --sizes`): append-only; main file identical to its blob at 32e0c9d; 2500 records over all record files (including res), 0 duplicate keys.
- **File sizes:** none over 95 MB; the largest is still the frozen Phase 7 main file (86.9 MB).
- **Git diff:** `8935afb..` shows M only for `.gitignore` and `README.md`; `b27bad8..` shows M only for Phase 7 files (`configs/phase7.yaml`, `src/models/phase7.py`, `notebooks/phase7_runner.ipynb`, `src/evaluation/phase7_merge.py`, the Phase 7 reports and the Phase 7 main record file, all created in Phase 7).
- **Tests:** `pytest tests`, 90 passed.

### Deviations, new assumptions, things that look suspicious
- **E-res's large response in sector 1** (+180 min: 7.25 % VWC median, about twice E's). It is monotone and reproduced exactly, but it has not been compared with the measured event response; worth a look before any use for irrigation decisions.
- **The arms are post hoc.** They were proposed after the step 8.1 results were seen; their better purged numbers are exploratory and were not confirmed on seeds 47–51 (not planned).
- **The extended Ridge grid is slightly worse in three cells** (inner-CV choice of a larger alpha). As pre-registered (P8-D18), it is still the reported baseline.
- **The water download included a copy of the code dataset** (the session's working folder); I deleted that copy from `data/external/phase8_kaggle/res-water/`. It is gitignored and was never committed.
- **Nothing in earlier results was changed or re-run.**

### Open questions for the member
1. **Main model under the purged framing:** keep E (ET-Eng-M) as the main model with the arms as an exploratory section, or promote one arm? Neither arm dominates E under both protocols (E wins every sector under the grouped CV; the arms win S1/S5 on the mean under the purge).
2. **Confirmation:** should an arm get the seeds 47–51 confirmation before any paper claim (about 3 h of wall time per arm in two parallel Kaggle sessions, unpurged)?
3. **Sector 1 water response of E-res:** compare with the measured event response before reporting the dose response?

### Items to fix before any push (carried over)
- `configs/audit.yaml` and `reports/tables/00_class_distribution_vs_paper.csv`: Fig. 5 sector 4 Excess/Saturation swapped (correct: Excess 5.0 %, Saturation 4.9 %).
- The comparison document's §11 citation (P8-D15).

### Next
Stop here. Step 8.2 (paper material) only after approval. Nothing has been pushed.

---

## Step 8.1c: confirmation of R24, irrigation-response check — CHECKPOINT 8.1c (2026-12-14)

### Answer to point 4: `configs/phase7.yaml` since the Phase 7 closing commit (`d260b32`)
`git diff d260b32 HEAD -- configs/phase7.yaml` adds 9 lines and removes none. **Every existing entry is unchanged.** The additions:
- **4 configuration entries:** the two arms, each in an unpurged and a purged version: `E-res`, `E-res-pg` (arm R24) and `E-RL`, `E-RL-pg` (arm RL), with two comment lines;
- **1 record-file entry:** `res: ../phase8/res/L0/tasks.jsonl`;
- **2 merge-expectation chunks:** `res_all`, `res_pg_all`.

Step 8.1c added nothing to it. The only other change to a Phase 7 code file since `d260b32` is 3 added lines in `src/models/phase7.py`: the dispatch of `target: res24` to `ResMonoETCandidate`.

### What was done
- **Pre-registered before any run** (`e44e7bf`):
  - P8-D24: confirmation runs and main-model rule;
  - P8-D25: event definition, bins, reference and flag rule of the irrigation check;
  - P8-D26: the four qualifiers, plus the message-1 addition, worded as an indication.
- **Analysis code and 13 tests** committed before any result: `2ba02f4`.
- **Kaggle:** 4 private sessions from the unchanged code dataset `farmguard-phase7-code-b47d790` (commit `b47d790`), runner parameter cell only: E-res-pg and E-pg, sectors 1, 2, 4, 5, seeds 47–51, purge outer and inner; 200 tasks. Merged into `res` (650 records), committed in `84947fb`.
- **Water check (b):**
  - Laptop: E-res-pg 20/20 reproduce, E-pg only 16/20 (platform effect).
  - As P8-D24 requires, it was repeated on Kaggle with the committed check code (`84947fb`, code dataset `farmguard-phase7-code-84947fb`, records dataset `farmguard-phase8-conf-records`): **40/40 reproduce exactly, no negative response.**
- **Irrigation check:** 610 events on the laptop; no training.
- **Pushed before this step** (member's approval, 2026-12-14): `phase7-followup` and `main` at `8f8ff9c` (README sentence, `reports/ERRATA.md`).

### Outcome of the rule (P8-D24)
| purged, seeds 47–51 | E-res (R24) | E (ET-Eng-M) | Persist-24h |
|---|---|---|---|
| mean MAE, sectors 1, 2, 4, 5 | **1.543** | 1.729 | 1.603 |

(a) met; (b) passed on Kaggle. **R24 (E-res) becomes the main model of the paper material**; ET-Eng-M becomes a comparison model, and RL stays exploratory.

Caveats for the paper:
- R24 beats Persist-24h by the "beats" rule only in S5 on these seeds (S2 and S5 on seeds 42–46).
- Under the grouped CV, ET-Eng-M beats R24 in every sector.
- R24's F1-macro in S4 is the lowest of the three.

### Irrigation-response check (P8-D25)
- The observed effects are noisy and do not rise with volume. Sector 3 has no usable reference.
- **Predicted > 2 × observed:**
  - **R24 S1 +180 min** (7.25 vs 1.47, 4.9×; unpurged seed-42 refit);
  - ET-Eng-M in 4 cells and RL in 3 (S1 and S5);
  - the purged refits in no cell.
- **Not pre-registered, reported as an observation:** the purged models predict much smaller rises than the observed effects in most cells. Example: S5 +60 min, observed 1.89, E-res-pg 0.12, E-pg 0.29.

### Checks
- **Fold check:** all 200 new tasks have exactly the Phase 7 test rows.
- **Completeness:** 25 records per model × sector, all from `b47d790`.
- **Hashes:** every Kaggle output zip matches the SHA-256 in its log.
- **Record files:** `phase7_records_check`: append-only; main file identical to its blob at 32e0c9d; all record files 0 duplicate keys; sizes OK.
- **Git diff:**
  - `8935afb..` shows M only for `.gitignore` and `README.md` (the approved README edit);
  - `b27bad8..` shows M only for Phase 7 files and `README.md`.
- **Tests:** `pytest tests`, 103 passed (90 + 13 new).
- **Before the push:** a secret scan of every new blob and a size check (no blob over 100 MB).

### Deviations, new assumptions, things that look suspicious
- **The Kaggle water-check kernel is not "parameter cell only".** It is built from `notebooks/phase7_runner.ipynb` with the run cell replaced by the `phase8_confirm` call (generator kept in the session scratchpad; commands in `PHASE8_README.md`). Every check cell (code files, packages, dataset) is unchanged.
- **First Kaggle attempt stopped before any refit** (path through a missing `data/interim/phase7` folder on Linux); the fix was made in the kernel cell only.
- **The records commit `84947fb` came after the laptop rule computation:** a clean tree was needed to build the code zip. The rule outcome did not change with the Kaggle water tables.
- **E-pg laptop refits:** 4 of 20 differ from the Kaggle records (up to 0.14 % VWC). Under P8-D24 the laptop result is not usable; the Kaggle result is used.
- **The step 8.1b dose-response numbers (unpurged)** are much larger than the purged ones. Which to show in the paper is open (question 2).

### Open questions for the member
1. **Main model wording:** the rule makes R24 the main model with a small margin over Persist-24h (1.543 vs 1.603) and only one "beats" sector on the fresh seeds. Should step 8.2 present R24 as the main model with ET-Eng-M and Persist-24h as the comparisons, stating these caveats?
2. **Water response in the paper:** show the purged (seed-47) response, the unpurged (seed-42) one, or both? The purged one is weak against the observed effects; the unpurged one is flagged in S1.
3. **RL:** keep it in the exploratory section only (as decided), or drop it from the paper material?

### Next
Stop here. Step 8.2 (paper material) only after approval. This checkpoint is pushed after its checks pass (standing rule): `phase7-followup`, then `main` fast-forwarded.

## Step 8.2: paper material — CHECKPOINT 8.2 (2026-12-14)

### What was done
- **Pre-registered before any 8.2 refit, table or figure** (`7bb3aaf`): P8-D27 (water re-check kernel saved,
  Linux path fix recorded), P8-D28 (framing), P8-D29 (refit rules), P8-D30 (per-class F1 of the main model).
- **Point 3 of the member's message:** the exact Kaggle kernel of the step 8.1c water re-check is in the repository
  (`notebooks/phase8_conf_water_kernel.ipynb` + metadata, pulled from Kaggle). The path fix is in P8-D27, and the
  commands to repeat the run are in `PHASE8_README.md`.
- **Code** committed before the Kaggle refit (`8865463`): refits, tables, figures, paper settings. After it:
  `phase8_paper_numbers.py` (evidence map) and 8 tests (`tests/test_phase8_paper.py`).
- **Point 4, refits:** Ridge water 90/90 and Res24 SHAP 20/20 reproduce exactly on the laptop. ET-Eng-M SHAP
  reproduces only 18/20 on the laptop, so it was redone on Kaggle: **20/20 reproduce exactly**. The laptop result is
  not used, and the SHAP caption says so. Kernel saved as `notebooks/phase8_shap_kernel.ipynb` + metadata.
- **Paper material** (`reports/paper/phase8/`, P8-D14 naming): 12 tables (`.md`), 19 data files (`.csv`), 10 figures (png 300 dpi + pdf),
  `captions.md`, `PAPER_NUMBERS.md`, `paper_numbers.csv`. No existing file under `reports/paper/` was touched.

### How the member's decisions are applied
| decision | where |
|---|---|
| ET-Eng-M-Res24 main model, ET-Eng-M next to it in every main table | `main_results`, `confirmation_seeds_47_51`, `purged_vs_grouped`, `PAPER_NUMBERS.md` §1–2 |
| purged first (42–46 + confirmation 47–51), grouped next to it | `main_results.md` column order; `confirmation_seeds_47_51.md` (Res24, ET-Eng-M, Persist-24h) |
| R24 caveats | `PAPER_NUMBERS.md` §2 (all five, with numbers); the first caveat also in the notes of `main_results` and `confirmation_seeds_47_51` |
| water response: purged, grouped and observed side by side, purged primary | figure `water_response_purged_grouped_observed`; `water_response_vs_observed.md` |
| key message 5 verbatim + the observed-change sentence | `PAPER_NUMBERS.md` §3 and §6; water table and figure caption |
| RL exploratory only, seeds 42–46, not confirmed on fresh seeds | `exploratory_res_last.md`; `PAPER_NUMBERS.md` §4 |
| R24 main model in predicted vs observed, SHAP, per-class F1 (ET-Eng-M second panel) | figures `predicted_vs_observed_…`, `shap_importance_…`, `per_class_f1_…`, `confusion_matrices_…` |
| limitations (water finding), future work (controlled irrigation experiments) | `PAPER_NUMBERS.md` §6–7 |
| no other study's results or figures; no figure numbers; colour-blind-safe; Persist-24h grey dashed | test `test_figures_names_palette_and_captions`; `phase8_paper_numbers` stops if another study is mentioned |

### Key numbers (all from `summary_all.csv`; evidence map in `PAPER_NUMBERS.md` §8)
| MAE, mean of S1, S2, S4, S5 (% VWC) | ET-Eng-M-Res24 | ET-Eng-M | Persist-24h |
|---|---|---|---|
| purged CV, seeds 42–46 | 1.532 | 1.698 | 1.603 |
| purged CV, seeds 47–51 (confirmation) | 1.543 | 1.729 | 1.603 |
| grouped CV, seeds 42–46 | 1.255 | 0.987 | 1.603 |

### Checks
- **Records:** `phase7_records_check`: append-only; main file identical to its blob at 32e0c9d; 2700 records,
  0 duplicate keys; file sizes OK (largest 86.9 MB < 95 MB).
- **Git diff:** `8935afb..` shows M only for `.gitignore` and `README.md`; `b27bad8..` shows M only for Phase 7
  files and `README.md`. Phase 8 files changed in this step: `configs/phase8.yaml`, `PHASE8_PLAN.md`,
  `PHASE8_README.md`, `PHASE8_RESULTS.md`, this packet, and the step 8.2 code files.
- **Sizes:** the new files total 3.8 MB; the largest is 0.8 MB (`fold_metrics_all.csv`).
- **Tests:** `pytest tests`, 111 passed (103 + 8 new).
- **Kaggle:** code files, pinned packages and dataset verified in the log; output hashes match.

### Deviations, new assumptions, things that look suspicious
- **ET-Eng-M SHAP on Kaggle, Res24 SHAP on the laptop.** Both are exact reproductions of their records, so the two
  are comparable; the caption names the platform of each.
- **After the step 8.2 code commit, small fixes were made to the figure and table code** (layout, caption wording,
  order of rows in `purged_vs_grouped`). No number changed; they are in the checkpoint commit.
- **The SHAP values of Res24 explain only its tree part** (the residual over o(t)), so they are about ten times
  smaller than those of ET-Eng-M and should not be compared in size. The caption and the table note say so.
- **F1-macro in S4:** Res24 predicts 5 rows (over five seeds) into Danger, which is absent from the S4 target. Such a
  class enters the macro average with F1 = 0, which lowers the S4 F1-macro (added to caveat 4).
- Nothing in this step looks too good: no new model was trained, and every number repeats a recorded result.

### Open questions for the member
1. **SHAP figure:** the two panels have different x scales because Res24 attributes only the residual. Keep it like
   this, or show Res24 alone in the main text and ET-Eng-M in the supplement?
2. **Ridge in the water figures:** Ridge appears only in `water_response.md`, not in the figures. Add it to
   `water_response_constrained_vs_unconstrained` as a non-monotone reference?

### Next
Stop here. This checkpoint is pushed after its checks pass (standing rule): `phase7-followup`, then `main`
fast-forwarded.

## After checkpoint 8.2: SHAP caption and irrigation timing (P8-D31, 2026-12-14)

### What was done
- **Pre-registered** P8-D31 (`24d7f85`) before computing the check: measure, comparison rows, rule (at least 3 of
  5 sectors), and what to write in either case.
- **SHAP caption:** the sentence is added, and the figure itself is unchanged. The measured scale ratio is **7.3–9.7**
  (sum over all inputs / largest input), so the caption says "about seven to ten times smaller" rather than "about
  ten", and gives both numbers.
- **Ridge:** stays in the water table only.
- **Irrigation timing** (`src/evaluation/phase8_irrigation_timing.py`, 2 tests): **not supported (1 of 5
  sectors)**. In S1, S2, S4 and S5 the soil is wetter before events than in the rows without irrigation. **The
  discussion point is left out of `PAPER_NUMBERS.md`**, as you instructed.
- **Post hoc, labelled, not used:** the comparison rows include the dry-down after the irrigation season. Within the
  season the pattern holds in S1, S2 and S4 (S4 only marginally: −1.0 % VWC). It does not match the sectors where
  Ridge responds negatively (S4, S5, S3), so it does not support the explanation for Ridge either. Details:
  `PHASE8_RESULTS.md`.

### Checks
- Same checks as at checkpoint 8.2 (records, git diff, sizes, full pytest); results in the commit of this change.
- No figure image changed (only `captions.md`). Re-rendering changed the PDFs only in their embedded creation date,
  so they were restored to keep the commit minimal.

### Open question for the member
1. **In-season result:** keep it in the results only (current state), or mention it in the paper's limitations as
   "irrigation within the season tends to start at lower moisture in S1 and S2", without linking it to Ridge?

### Next
Phase 8 stays open only for changes requested while the paper is written. No training runs unless you ask.

## Wording after P8-D31 (P8-D32, 2026-12-14)
- Recorded as P8-D32 in `PHASE8_PLAN.md` §1e.
- `PAPER_NUMBERS.md`: a discussion point saying that the pre-registered check supported the drier-soil explanation in
  1 of 5 sectors (S3), so the cause of the wrong-signed responses remains open (evidence map: `D-timing`,
  `D-timing-sectors`). The generator stops if the check's outcome ever changes. The in-season result is not in the paper
  material (a test checks this).
- `captions.md`: SHAP scale "7–10 times smaller (9.7 for the largest input, 7.3 for the sum)".
- No figure image changed. PDFs that changed only in their creation date were restored. No new runs.
