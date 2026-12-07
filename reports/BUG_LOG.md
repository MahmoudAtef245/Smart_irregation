# Bug log

Bugs found after results were reported. The affected rows stay in `reports/results.csv`; they are labelled, never deleted.

| ID | Found | What | Effect | Fix | Affected rows |
|---|---|---|---|---|---|
| B-01 | Checkpoint 2 review (R-24 C3), 2026-12-07 | **The Phase-2 MLP was trained on an unscaled target.** `src/models/zoo.py` standardised the MLP's inputs (median imputer → StandardScaler) but not its target. With a level target of 20–60 % VWC and default weight initialisation, Adam with `max_iter = 300` did not converge in some sectors | Stage A `mlp \| level \| F0` reached a validation MAE of 84.27 % VWC in S1 and a selection score of −2.62 [phase2_stageA_scores]. The result reflects the setup, not the algorithm | New algorithm `mlp_ts` (D-25): the same pipeline inside `TransformedTargetRegressor` with a StandardScaler on the target (level y or Δ), fitted on the training rows of each fit only. Re-run in Stage C, level and Δ, F0, 20 trials | `results.csv` rows with `model = mlp` and level `P2-A` (run ids `p2A-mlp-*`). They are labelled "superseded (bug B-01)" in every Checkpoint 2.5 table and excluded from ranking, selection and the water check |
