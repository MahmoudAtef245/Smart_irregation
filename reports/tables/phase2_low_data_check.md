# R-14 low-data check (training split, Track M)

Rule fixed before any Phase-2 result: a sector with fewer than 7 distinct calendar days of training data is not tuned (fixed conservative hyperparameters from configs/phase2.yaml `fixed_params`), stays in every table and is left out of the selection score.

| sector | train_rows | first | last | distinct_calendar_days | events_seen_by_rows | events_in_time_window | rows_with_water_to_gt0 | tuned | in_selection_score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 845 | 2025-02-15 15:30:00 | 2025-06-27 15:50:00 | 74 | 59 | 73 | 681 | True | True |
| 2 | 527 | 2025-02-16 11:30:00 | 2025-05-11 23:30:00 | 66 | 52 | 53 | 322 | True | True |
| 3 | 267 | 2025-02-14 14:10:00 | 2025-04-25 12:30:00 | 51 | 42 | 50 | 186 | True | True |
| 4 | 4339 | 2025-02-14 17:20:00 | 2025-08-17 19:20:00 | 130 | 230 | 272 | 3982 | True | True |
| 5 | 4389 | 2025-02-27 12:20:00 | 2025-08-13 18:00:00 | 138 | 122 | 131 | 2227 | True | True |
