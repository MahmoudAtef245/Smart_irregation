# Stage C: measured water response by lag (definitions: DECISIONS D-23, A-23, A-25)

Effect = median over readings in the lag window (after the episode end, before the next episode) of reading − pre-episode level (median of the 3 h before the start), divided by the litres; median over episodes, percentile-bootstrap 95 % CI. `significant_gt0` = CI lower bound > 0 (A-25).

## Lag windows

| sector | period | window | episodes_used | median_effect_per_litre | ci95_lo | ci95_hi | significant_gt0 |
|---|---|---|---|---|---|---|---|
| 1 | train | lag_0_12h | 32 | 0.05062 | 0.01425 | 0.1175 | True |
| 1 | train | lag_12_24h | 22 | 0.01021 | -0.01166 | 0.02141 | False |
| 1 | trainval | lag_0_12h | 33 | 0.04443 | 0.01425 | 0.09091 | True |
| 1 | trainval | lag_12_24h | 22 | 0.01021 | -0.01166 | 0.02141 | False |
| 2 | train | lag_0_12h | 17 | 0.2273 | 0.00519 | 0.4829 | True |
| 2 | train | lag_12_24h | 14 | 0.01505 | 0 | 0.1114 | False |
| 2 | trainval | lag_0_12h | 32 | 0.01428 | 0.00451 | 0.05682 | True |
| 2 | trainval | lag_12_24h | 24 | 0.00892 | 0 | 0.0172 | False |
| 3 | train | lag_0_12h | 19 | 0.05682 | -0.07576 | 0.1704 | False |
| 3 | train | lag_12_24h | 18 | -0.00654 | -0.1123 | 0.1976 | False |
| 3 | trainval | lag_0_12h | 24 | 0.0629 | 0.00384 | 0.1989 | True |
| 3 | trainval | lag_12_24h | 23 | 0.03106 | -0.01976 | 0.1976 | False |
| 4 | train | lag_0_12h | 69 | 0.02776 | 0.00707 | 0.08523 | True |
| 4 | train | lag_12_24h | 42 | -0.00587 | -0.04301 | 0.0256 | False |
| 4 | trainval | lag_0_12h | 78 | 0.02581 | 0.00591 | 0.07102 | True |
| 4 | trainval | lag_12_24h | 49 | -0.00293 | -0.05682 | 0.02315 | False |
| 5 | train | lag_0_12h | 45 | -0.07812 | -0.2344 | 0 | False |
| 5 | train | lag_12_24h | 36 | -0.07196 | -0.1562 | 0 | False |
| 5 | trainval | lag_0_12h | 51 | -0.1562 | -0.4688 | -0.03906 | False |
| 5 | trainval | lag_12_24h | 42 | -0.1406 | -0.2065 | 0 | False |

## Response curve fit r(x) = r0 · exp(−x / T), training period (hybrid v2 shape)

| sector | own_r0_per_litre | own_T_hours | r20_train_ci_excludes_0 | T_used_hours | shape_source | bins_used |
|---|---|---|---|---|---|---|
| 1 | 0.3065 | 0.8274 | True | 0.8274 | own fit | 24 |
| 2 | 0.3196 | 15.01 | False | 2.455 | pooled fit (no detectable own effect) | 24 |
| 3 | 0.2067 | 3.716 | True | 3.716 | own fit | 23 |
| 4 | 0.1801 | 6.369 | True | 6.369 | own fit | 24 |
| 5 | 0.3173 | 0.6874 | False | 2.455 | pooled fit (no detectable own effect) | 24 |
| pooled | 0.1773 | 2.455 |  |  |  | 24 |
