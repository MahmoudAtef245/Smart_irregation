# Checkpoint 2.5: roles after the replacement rule, and the Phase 3 list (D-28)

## Roles

| role | incumbent_A_B | incumbent_score | best_stage_C | stage_C_score | selected | decision | label |
|---|---|---|---|---|---|---|---|
| overall winner | lasso | delta | F0 | per-sector | 0.03681 | lasso | delta | F0_wt | per-sector | 0.03681 | lasso | delta | F0 | per-sector | kept: Stage C differs by +0.000 (< +0.01) |  |
| best MILP-embeddable | lasso | delta | F0 | per-sector | 0.03681 | lasso | delta | F0_wt | per-sector | 0.03681 | lasso | delta | F0 | per-sector | kept: Stage C differs by +0.000 (< +0.01) |  |
| best deployable | lasso | delta | F2 | per-sector | 0.004228 | none |  | lasso | delta | F2 | per-sector | no Stage C qualifier: incumbent kept |  |
| best decision-usable | lgbm_mono | delta | F0 | per-sector | -0.05074 | hybrid_v2 | delta | F0_h | per-sector | -0.05929 | lgbm_mono | delta | F0 | per-sector | kept: Stage C differs by -0.009 (< +0.01) | not better than persistence (R-25: taken to Phase 3 as the most accurate decision-usable model) |
| best Adamo (R-18) | xgb_mono | level | F0 | per-sector | -0.2697 | xgb_mono | level | F0_wt | per-sector | -0.2277 | xgb_mono | level | F0_wt | per-sector | replaced: Stage C higher by +0.042 (>= 0.01) |  |

## Models for Phase 3

| configuration | roles | stage | selection_score | sectors_gt0 | mean_MAE_val | milp_embeddable | deployable | water_check | phase3_runs |
|---|---|---|---|---|---|---|---|---|---|
| lasso | delta | F0 | per-sector | overall winner; best MILP-embeddable | A | 0.037 | 2 | 5.06 | yes | no (ec, ph, soil temp 0-7 cm) | fail | in-season test + dry-down test, once each |
| lasso | delta | F2 | per-sector | best deployable | B | 0.004 | 1 | 5.251 | yes | yes | fail | in-season test + dry-down test, once each |
| lgbm_mono | delta | F0 | per-sector | best decision-usable [not better than persistence (R-25: taken to Phase 3 as the most accurate decision-usable model)] | A | -0.051 | 2 | 5.477 | yes | no (ec, ph, soil temp 0-7 cm) | pass | in-season test + dry-down test, once each |
| xgb_mono | level | F0_wt | per-sector | best Adamo (R-18) | C | -0.228 | 2 | 6.895 | yes | no (ec, ph, soil temp 0-7 cm) | fail | in-season test + dry-down test, once each |
| persistence | level | F0 | per-sector | naive baseline (persistence) | A | 0 | 0 | 5.298 | yes | yes (moisture reading only) | fail | in-season test + dry-down test, once each |
| adamo_repro | level | F0 | per-sector | Adamo reproduction (reference, R-28) | A | -0.29 | 1 | 7.02 | yes | no (ec, ph, soil temp 0-7 cm) | fail | no new run: Phase 1 test numbers reused (R-28; test_log phase1_adamo) |
