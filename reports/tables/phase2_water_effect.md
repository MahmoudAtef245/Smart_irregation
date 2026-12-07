# R-20 water effect estimated from irrigation episodes (definition: DECISIONS D-16)

Effect = rise of moisture after the episode relative to the pre-episode trend, per litre applied (% VWC per L). Median over episodes, percentile-bootstrap 95 % CI of the median.

| sector | period | episodes_in_period | episodes_used | median_effect_per_litre | ci95_lo | ci95_hi | median_rise | median_litres | share_positive |
|---|---|---|---|---|---|---|---|---|---|
| 1 | train | 58 | 26 | 0.07898 | 0.02858 | 0.3082 | 7.776 | 91.3 | 0.8077 |
| 1 | trainval | 62 | 27 | 0.08002 | 0.02858 | 0.2763 | 7.345 | 64.9 | 0.8148 |
| 2 | train | 43 | 14 | 0.09146 | -0.00389 | 0.5511 | 11.45 | 40.7 | 0.7143 |
| 2 | trainval | 75 | 22 | 0.05759 | -0.01238 | 0.3415 | 9.961 | 45.65 | 0.5909 |
| 3 | train | 45 | 14 | 0.1793 | 0.1034 | 0.5208 | 6.49 | 25.3 | 0.8571 |
| 3 | trainval | 59 | 19 | 0.2235 | 0.1194 | 0.5295 | 9.012 | 25.3 | 0.8947 |
| 4 | train | 151 | 60 | 0.09746 | 0.02572 | 0.1693 | 3.673 | 35.2 | 0.7333 |
| 4 | trainval | 160 | 69 | 0.06967 | 0.02305 | 0.16 | 2.816 | 25.3 | 0.6956 |
| 5 | train | 93 | 42 | -0.0453 | -0.2535 | 0.155 | -0.3739 | 6.4 | 0.4762 |
| 5 | trainval | 100 | 49 | -0.00822 | -0.2053 | 0.1132 | -0.08873 | 6.4 | 0.4898 |

## Episodes skipped (train + validation period)

| sector |  | too few post readings | too few pre readings |
|---|---|---|---|
| 1 | 27 | 2 | 33 |
| 2 | 22 | 10 | 43 |
| 3 | 19 | 8 | 32 |
| 4 | 69 | 22 | 69 |
| 5 | 49 | 6 | 45 |
