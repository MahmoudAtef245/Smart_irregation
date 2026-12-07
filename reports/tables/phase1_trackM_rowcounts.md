# Track M row counts after each processing step

Valid 24-h pairs over all sectors: {'merged': 32713, 'published': 30786}. Chosen source: **merged**.

`after_<flag>` = readings left after removing that flag (steps in order, src/data/faults.py). `with_target_at_24h` = kept readings whose bin t+24 h (or +/- 10 min) also holds a kept reading.

| sector | source | chosen | grid_bins | readings | after_out_of_range | after_zero_or_below | after_below_floor | after_spike | after_isolated_drop | after_flatline_tail | with_target_at_24h | of_which_exact_24h | final_rows | in_season_rows | dry_down_rows | season_end |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | merged | True | 33259 | 10743 | 8159 | 8158 | 8158 | 8007 | 7993 | 7953 | 6666 | 5858 | 6666 | 1260 | 5406 | 2025-07-14 09:17:00 |
| 1 | published | False | 33259 | 7443 | 7443 | 7443 | 7443 | 7296 | 7282 | 7271 | 6175 | 5548 | 6175 | 922 | 5253 | 2025-07-14 09:17:00 |
| 2 | merged | True | 33259 | 10475 | 10472 | 10471 | 10470 | 10396 | 10381 | 10346 | 8729 | 7954 | 8729 | 775 | 7954 | 2025-07-14 09:17:00 |
| 2 | published | False | 33259 | 9609 | 9609 | 9609 | 9608 | 9568 | 9553 | 9470 | 8177 | 7620 | 8177 | 445 | 7732 | 2025-07-14 09:17:00 |
| 3 | merged | True | 33259 | 10100 | 10052 | 1514 | 1514 | 1425 | 1424 | 1413 | 536 | 308 | 536 | 535 | 1 | 2025-07-12 06:16:00 |
| 3 | published | False | 33259 | 593 | 593 | 593 | 593 | 543 | 543 | 532 | 209 | 130 | 209 | 209 | 0 | 2025-07-12 06:16:00 |
| 4 | merged | True | 33259 | 10922 | 10917 | 10914 | 10914 | 10782 | 10758 | 10371 | 9020 | 8126 | 9020 | 6397 | 2623 | 2025-09-01 15:16:00 |
| 4 | published | False | 33259 | 10172 | 10172 | 10172 | 10172 | 10148 | 10125 | 9886 | 8765 | 8010 | 8765 | 6142 | 2623 | 2025-09-01 15:16:00 |
| 5 | merged | True | 33259 | 12166 | 11923 | 11368 | 10410 | 9189 | 9177 | 9066 | 7762 | 6315 | 7762 | 6446 | 1316 | 2025-08-31 16:15:00 |
| 5 | published | False | 33259 | 10087 | 10087 | 9682 | 8732 | 8668 | 8658 | 8547 | 7460 | 6128 | 7460 | 6144 | 1316 | 2025-08-31 16:15:00 |
