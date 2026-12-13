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
