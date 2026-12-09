# Comparison with Adamo et al. (2026): internal report for the supervisor

> **Superseded as the supervisor document by P-09 (2026-12-09):** see `reports/supervisor/COMPARISON.md` (L0, the paper's own protocol). This file is kept unchanged below as the P-00 record; its L1 numbers carry the "superseded" label (BUG_LOG B-02).

**Internal: not for the paper (P-00, 2026-12-08).** The paper presents ET-level-F1 as a standalone model on this dataset and makes **no claim of improvement over Adamo et al.** Every comparison with Adamo's model lives here.

- **Sources.** Every number is copied from `reports/REPORT.md` (§1, §3, §6, §11), which takes them from `reports/results.csv` and `reports/test_log.csv`. Track M numbers cite tag `v1.0-adamo-comparison`; Track R numbers cite tag `v1.1-trackR`.
- **Paper values** are quoted with page and table.
- **"Mean MAE"** = unweighted mean over the 5 sectors, unless marked "pooled".

---

## 1. Bottom line

1. **Reproduction.**
   - We reproduced Adamo's per-sector XGBoost **approximately**, under the paper's own protocol.
   - R² is within 8 % of Table 3 (p. 11) in 4 of 5 sectors, and 19 of the 20 Table 3 values fall inside our range of fold scores.
   - MAE differs by more than 10 % in 4 sectors, in both directions. The paper's exact training data and hyperparameters are not published.
2. **Track M** (our corrected evaluation: true 24-h clock-time target, fault-cleaned data, chronological split, one locked test run). Verdict R-37, quoted:
   - "Our best model is significantly more accurate than the strongest Adamo-type model (MAE −2.23 % VWC, 95 % CI [−2.61, −1.76], 4 of 5 sectors)."
   - "It is not distinguishable from persistence (+0.16, CI [−0.23, +0.31])."
   - "The pre-set success criterion (beat both) is therefore not met."
3. **Track R** (the paper's own protocol, Phase 4). Verdict R-56, as in REPORT §11.8:
   - Under the paper's protocol, all five finalists have lower MAE than our reproduction in every sector and seed. The best, ET-level-F1, goes from 2.182 to 1.353 % VWC (−38.0 %; range over 5 seeds −0.911 to −0.777).
   - Under purged CV the margin falls to −0.327 % VWC (−9.4 %). It holds in all 5 seeds only in S2, S4 and S5. In S3 no model explains the variance (R² < 0).
   - Most of the L0 advantage is the CV leak (61 % of ET's margin disappears under purging), and the finalists were chosen on the same data. Track M therefore remains the main comparison.
4. **Why the paper does not claim improvement.**
   - On the target that matters for irrigation (Track M), no model beat persistence.
   - On the paper's own target (Track R), the remaining purged-CV margin over the reproduction is modest. It is not significant in a statistical sense (R-52), it was selected on the same data, and there is no held-out test set.
   - A claim of "better than Adamo" would therefore overstate what we can show.

## 2. Reproduction of Table 3 (Track R, L0, Phase 1)

Mean ± std over 5 seed-level CV means (R-22) [phase1_reproduction]:

| Sector | Metric | Paper (Table 3, p. 11) | Our reproduction | Difference % |
|---|---|---|---|---|
| 1 | MAE | 1.71 | 1.192 ± 0.212 | −30.3 |
| 1 | R² | 0.89 | 0.957 ± 0.018 | +7.6 |
| 2 | MAE | 0.60 | 0.765 ± 0.013 | +27.4 |
| 2 | R² | 0.99 | 0.970 ± 0.001 | −2.0 |
| 3 | MAE | 3.69 | 5.231 ± 0.406 | +41.8 |
| 3 | R² | 0.65 | 0.510 ± 0.091 | −21.6 |
| 4 | MAE | 2.07 | 1.764 ± 0.055 | −14.8 |
| 4 | R² | 0.92 | 0.905 ± 0.003 | −1.6 |
| 5 | MAE | 2.08 | 1.958 ± 0.068 | −5.9 |
| 5 | R² | 0.98 | 0.977 ± 0.003 | −0.3 |

F1-macro and accuracy: `reports/tables/phase1_reproduction.md`.

## 3. Track M: the main comparison (Phase 3, one test run)

In-season test, MAE in % VWC, unweighted mean over the 5 sectors [phase3_comparisons]:

| Model | MAE | − persistence, 95 % CI |
|---|---|---|
| M1 lasso-Δ F0 (winner, best MILP-embeddable) | 4.112 | +0.155 [−0.230, +0.312], not distinguishable |
| M4 Adamo-type XGBoost, tuned, with water timing (best Adamo) | 6.346 | +2.388 [+1.679, +2.772], worse |
| M5 persistence | 3.958 | — |
| R0 Adamo reproduction (Phase 1 test) | 6.895 | +2.938 [+2.159, +3.337], worse |

- **Full table:** REPORT §6.2–6.4, including M2, M3 and M6, the Wilcoxon tests, the pooled-row sensitivity analysis and the dry-down test.
- **The pre-set criterion was beat both** (persistence and the best Adamo version). It is **not met**.

## 4. Track R: Phase 4, the paper's own protocol (nested CV)

**Mean MAE**, unweighted over the 5 sectors, mean over 5 seeds (REPORT §11.5–11.6):

| | L0 (paper's 3-day group CV, leaky) | L1 (purged) |
|---|---|---|
| Adamo reproduction | 2.182 | 3.465 |
| ET-level-F1 | 1.353 | 3.138 |
| XGB-level-F1 | 1.530 | 3.349 |
| Persistence | 5.156 | 5.156 |

- **At L0** every finalist (ET, RF, HGB-mono, XGB, LightGBM; all F1) beats the reproduction in every sector and every seed.
- **At L1** ET keeps 39 % of its L0 margin and wins in all 5 seeds in S2, S4 and S5. XGB keeps 18 % and is worse in S1.
- **Post hoc** (screen ran seed 42 only; descriptive): the advantage comes from the F1 past-data features. 14 of the 15 candidates that beat the reproduction in all 5 sectors use F1, and the median screened candidate is worse than the reproduction (+0.187 % VWC). The finalists' margins on the four seeds not used for selection are as large as on the selection seed (REPORT §11.4).
- **Persistence.** On the published target, every model beats persistence, which is a weak floor there. On Track M's true 24-h target none did (REPORT §11.6).
- **Full tables:**
  - `reports/tables/phase4_trackR.md` and `phase4_trackR_by_metric.md`, including the comparison with Table 3, labelled indicative;
  - `phase4_trackR_paired_MAE_wide.csv` (per seed);
  - `phase4_trackR_L1_robustness.csv`;
  - `phase4_posthoc_screen*.csv`.

## 5. Findings about the published setup (supervisor only; not repeated in the paper)

These are documented in DATA_AUDIT.md and REPORT §2–§4.
- **Target window.** The published target is a mean over 144 **rows** of a gappy file, not over [t, t + 24 h] as the paper defines it (p. 8). Row i+144 is exactly 24 h after row i in only 48.3 / 60.1 / 0 / 30.1 / 19.1 % of rows (S1–S5).
- **Flow rate.** The published water features use 1.1 L/min in every sector; the paper's Eq. 14 (p. 8) gives 0.4 L/min for Sector 5.
- **Authors' code.** The authors' published code does not regenerate the published preprocessed files (S3 gives 0 rows).
- **Class mix.** The class mix differs from Fig. 5 (p. 10) by up to 21.7 percentage points. The S3 file ends on 2025-06-25, whereas Fig. 4 (p. 9) shows data until late July.
- **Leaky CV.** The paper's 3-day group CV leaks between neighbouring blocks. Purging raises the reproduction's mean MAE from 2.182 to 3.465 (× 1.59), and from 5.231 to 9.415 in S3.

## 6. Where the full record is
- **Decisions:** R-01 … R-60, D-01 … D-50 and P-00 in `reports/DECISIONS.md`.
- **Assumptions:** `reports/ASSUMPTIONS.md`.
- **Chronological record:** `reports/REVIEW_PACKET.md`.
- **Defence preparation:** `reports/DEFENSE_NOTES.md`.
- **What the paper may use:** `reports/PAPER_EVIDENCE.md`.
