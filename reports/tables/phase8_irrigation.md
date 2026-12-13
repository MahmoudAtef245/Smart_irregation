# Observed irrigation response: plausibility check (P8-D25)

**A plausibility check, not a validation of a causal effect.** The observed change mixes the event with other irrigation in the same 24-h window, weather and the daily cycle. Definitions: P8-D25 (`reports/PHASE8_PLAN.md` §1c) and the docstring of `src/evaluation/phase8_irrigation.py`.

## Events per sector

| sector | events | used |
|---|---|---|
| 1 | 78 | 77 |
| 2 | 164 | 162 |
| 3 | 60 | 58 |
| 4 | 213 | 213 |
| 5 | 95 | 94 |

## Observed change per bin of V (% VWC)

| sector | bin (L) | compared with (min) | events | median dobs | q1 dobs | q3 dobs | reference | reference rows | reference used | observed effect | compared | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | (0, 22] | 10 | 4 | -6.569 | -17.3 | 2.243 | -0.1181 | 6206 | True | -6.451 | False | too few events |
| 1 | (22, 49.5] | 30 | 5 | 0.2583 | -2.187 | 1.483 | -0.1181 | 6206 | True | 0.3764 | True |  |
| 1 | (49.5, 99] | 60 | 11 | -3.113 | -8.539 | -0.4993 | -0.1181 | 6206 | True | -2.995 | True |  |
| 1 | (99, 165] | 120 | 19 | -2.451 | -5.039 | 1.707 | -0.1181 | 6206 | True | -2.333 | True |  |
| 1 | (165, 231] | 180 | 25 | 1.357 | -0.1388 | 3.176 | -0.1181 | 6206 | True | 1.475 | True |  |
| 1 | > 231 |  | 13 | 0.9285 | 0.2505 | 1.646 | -0.1181 | 6206 | True | 1.047 | False | not compared (> 231 L) |
| 2 | (0, 22] | 10 | 1 | -20.41 | -20.41 | -20.41 | -0.07639 | 8645 | True | -20.34 | False | too few events |
| 2 | (22, 49.5] | 30 | 5 | -1.199 | -3.176 | 0.6822 | -0.07639 | 8645 | True | -1.122 | True |  |
| 2 | (49.5, 99] | 60 | 11 | 1.192 | -0.607 | 3.121 | -0.07639 | 8645 | True | 1.268 | True |  |
| 2 | (99, 165] | 120 | 14 | 0.5075 | -4 | 5.719 | -0.07639 | 8645 | True | 0.5839 | True |  |
| 2 | (165, 231] | 180 | 24 | 0.3788 | -2.86 | 2.761 | -0.07639 | 8645 | True | 0.4551 | True |  |
| 2 | > 231 |  | 107 | -0.8071 | -2.153 | 0.8289 | -0.07639 | 8645 | True | -0.7307 | False | not compared (> 231 L) |
| 3 | (0, 22] | 10 | 0 |  |  |  |  | 20 | False |  | False | too few events; no usable reference: raw median |
| 3 | (22, 49.5] | 30 | 2 | 24.11 | 23.31 | 24.91 |  | 20 | False | 24.11 | False | too few events; no usable reference: raw median |
| 3 | (49.5, 99] | 60 | 7 | 11.3 | 10.6 | 13.52 |  | 20 | False | 11.3 | True | no usable reference: raw median |
| 3 | (99, 165] | 120 | 7 | 22.59 | 5.974 | 29.05 |  | 20 | False | 22.59 | True | no usable reference: raw median |
| 3 | (165, 231] | 180 | 16 | -20.03 | -28.11 | -10.94 |  | 20 | False | -20.03 | True | no usable reference: raw median |
| 3 | > 231 |  | 26 | -0.6153 | -7.16 | 16.66 |  | 20 | False | -0.6153 | False | not compared (> 231 L); no usable reference: raw median |
| 4 | (0, 22] | 10 | 17 | 0.1806 | -0.4403 | 0.3083 | -0.6096 | 3599 | True | 0.7902 | True |  |
| 4 | (22, 49.5] | 30 | 29 | 0.2401 | -0.3255 | 1.125 | -0.6096 | 3599 | True | 0.8497 | True |  |
| 4 | (49.5, 99] | 60 | 22 | 0.3723 | -0.6183 | 1.598 | -0.6096 | 3599 | True | 0.9819 | True |  |
| 4 | (99, 165] | 120 | 11 | -0.6568 | -2.564 | -0.1299 | -0.6096 | 3599 | True | -0.04719 | True |  |
| 4 | (165, 231] | 180 | 5 | -2.578 | -4.823 | 1.791 | -0.6096 | 3599 | True | -1.968 | True |  |
| 4 | > 231 |  | 129 | 0.8709 | -0.9709 | 2.196 | -0.6096 | 3599 | True | 1.481 | False | not compared (> 231 L) |
| 5 | (0, 22] | 10 | 21 | 0.2783 | -1.272 | 0.4878 | -0.9608 | 5406 | True | 1.239 | True |  |
| 5 | (22, 49.5] | 30 | 28 | 0.365 | -0.8251 | 1.276 | -0.9608 | 5406 | True | 1.326 | True |  |
| 5 | (49.5, 99] | 60 | 20 | 0.9298 | 0.395 | 4.225 | -0.9608 | 5406 | True | 1.891 | True |  |
| 5 | (99, 165] | 120 | 21 | -0.6739 | -1.918 | 0.739 | -0.9608 | 5406 | True | 0.2869 | True |  |
| 5 | (165, 231] | 180 | 2 | -0.9817 | -1.28 | -0.6834 | -0.9608 | 5406 | True | -0.0209 | False | too few events |
| 5 | > 231 |  | 2 | 1.155 | 0.7639 | 1.545 | -0.9608 | 5406 | True | 2.115 | False | not compared (> 231 L) |

## Predicted vs observed, compared bins only

| config | sector | bin (L) | minutes | events | observed effect | reference used | predicted median (all rows) | ratio (all rows) | flag (all rows) | predicted median (no planned water) | flag (no planned water) | source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E | 1 | (22, 49.5] | 30 | 5 | 0.3764 | True | 1.272 | 3.379 | predicted > 2 × observed | 1.7 | predicted > 2 × observed | seed 42, unpurged |
| E | 1 | (49.5, 99] | 60 | 11 | -2.995 | True | 2.387 |  | observed effect not positive | 2.66 | observed effect not positive | seed 42, unpurged |
| E | 1 | (99, 165] | 120 | 19 | -2.333 | True | 3.151 |  | observed effect not positive | 4.043 | observed effect not positive | seed 42, unpurged |
| E | 1 | (165, 231] | 180 | 25 | 1.475 | True | 3.434 | 2.328 | predicted > 2 × observed | 5.106 | predicted > 2 × observed | seed 42, unpurged |
| E | 2 | (22, 49.5] | 30 | 5 | -1.122 | True | 0.6618 |  | observed effect not positive | 0.7071 | observed effect not positive | seed 42, unpurged |
| E | 2 | (49.5, 99] | 60 | 11 | 1.268 | True | 0.8379 | 0.6606 |  | 1.043 |  | seed 42, unpurged |
| E | 2 | (99, 165] | 120 | 14 | 0.5839 | True | 1.037 | 1.776 |  | 1.277 | predicted > 2 × observed | seed 42, unpurged |
| E | 2 | (165, 231] | 180 | 24 | 0.4551 | True | 1.05 | 2.308 | predicted > 2 × observed | 1.321 | predicted > 2 × observed | seed 42, unpurged |
| E | 3 | (49.5, 99] | 60 | 7 | 11.3 | False | 0.2657 | 0.02351 |  | 0.005717 |  | seed 42, unpurged |
| E | 3 | (99, 165] | 120 | 7 | 22.59 | False | 0.454 | 0.0201 |  | 0.005717 |  | seed 42, unpurged |
| E | 3 | (165, 231] | 180 | 16 | -20.03 | False | 1.128 |  | observed effect not positive | 0.005717 | observed effect not positive | seed 42, unpurged |
| E | 4 | (0, 22] | 10 | 17 | 0.7902 | True | 0.01384 | 0.01751 |  | 0.2954 |  | seed 42, unpurged |
| E | 4 | (22, 49.5] | 30 | 29 | 0.8497 | True | 0.03847 | 0.04527 |  | 0.8095 |  | seed 42, unpurged |
| E | 4 | (49.5, 99] | 60 | 22 | 0.9819 | True | 0.0706 | 0.0719 |  | 1.223 |  | seed 42, unpurged |
| E | 4 | (99, 165] | 120 | 11 | -0.04719 | True | 0.1867 |  | observed effect not positive | 1.67 | observed effect not positive | seed 42, unpurged |
| E | 4 | (165, 231] | 180 | 5 | -1.968 | True | 0.3008 |  | observed effect not positive | 1.778 | observed effect not positive | seed 42, unpurged |
| E | 5 | (0, 22] | 10 | 21 | 1.239 | True | 0.3258 | 0.2629 |  | 1.539 |  | seed 42, unpurged |
| E | 5 | (22, 49.5] | 30 | 28 | 1.326 | True | 0.775 | 0.5845 |  | 2.224 |  | seed 42, unpurged |
| E | 5 | (49.5, 99] | 60 | 20 | 1.891 | True | 1.106 | 0.5851 |  | 2.496 |  | seed 42, unpurged |
| E | 5 | (99, 165] | 120 | 21 | 0.2869 | True | 1.222 | 4.259 | predicted > 2 × observed | 2.929 | predicted > 2 × observed | seed 42, unpurged |
| E-RL | 1 | (22, 49.5] | 30 | 5 | 0.3764 | True | 1.295 | 3.441 | predicted > 2 × observed | 1.512 | predicted > 2 × observed | seed 42, unpurged |
| E-RL | 1 | (49.5, 99] | 60 | 11 | -2.995 | True | 2.048 |  | observed effect not positive | 2.856 | observed effect not positive | seed 42, unpurged |
| E-RL | 1 | (99, 165] | 120 | 19 | -2.333 | True | 3.29 |  | observed effect not positive | 5.268 | observed effect not positive | seed 42, unpurged |
| E-RL | 1 | (165, 231] | 180 | 25 | 1.475 | True | 4.872 | 3.303 | predicted > 2 × observed | 7.526 | predicted > 2 × observed | seed 42, unpurged |
| E-RL | 2 | (22, 49.5] | 30 | 5 | -1.122 | True | 0.06214 |  | observed effect not positive | 0.09677 | observed effect not positive | seed 42, unpurged |
| E-RL | 2 | (49.5, 99] | 60 | 11 | 1.268 | True | 0.2876 | 0.2267 |  | 0.3073 |  | seed 42, unpurged |
| E-RL | 2 | (99, 165] | 120 | 14 | 0.5839 | True | 0.4813 | 0.8242 |  | 0.5758 |  | seed 42, unpurged |
| E-RL | 2 | (165, 231] | 180 | 24 | 0.4551 | True | 0.559 | 1.228 |  | 0.7459 |  | seed 42, unpurged |
| E-RL | 3 | (49.5, 99] | 60 | 7 | 11.3 | False | 0.1976 | 0.01749 |  | 0.04552 |  | seed 42, unpurged |
| E-RL | 3 | (99, 165] | 120 | 7 | 22.59 | False | 0.5547 | 0.02455 |  | 0.04552 |  | seed 42, unpurged |
| E-RL | 3 | (165, 231] | 180 | 16 | -20.03 | False | 1.214 |  | observed effect not positive | 0.04552 | observed effect not positive | seed 42, unpurged |
| E-RL | 4 | (0, 22] | 10 | 17 | 0.7902 | True | 0.01335 | 0.0169 |  | 0.698 |  | seed 42, unpurged |
| E-RL | 4 | (22, 49.5] | 30 | 29 | 0.8497 | True | 0.05228 | 0.06152 |  | 1.426 |  | seed 42, unpurged |
| E-RL | 4 | (49.5, 99] | 60 | 22 | 0.9819 | True | 0.1064 | 0.1083 |  | 1.545 |  | seed 42, unpurged |
| E-RL | 4 | (99, 165] | 120 | 11 | -0.04719 | True | 0.2263 |  | observed effect not positive | 1.992 | observed effect not positive | seed 42, unpurged |
| E-RL | 4 | (165, 231] | 180 | 5 | -1.968 | True | 0.3428 |  | observed effect not positive | 2.516 | observed effect not positive | seed 42, unpurged |
| E-RL | 5 | (0, 22] | 10 | 21 | 1.239 | True | 0.1492 | 0.1204 |  | 0.3758 |  | seed 42, unpurged |
| E-RL | 5 | (22, 49.5] | 30 | 28 | 1.326 | True | 0.411 | 0.31 |  | 0.6394 |  | seed 42, unpurged |
| E-RL | 5 | (49.5, 99] | 60 | 20 | 1.891 | True | 0.6528 | 0.3453 |  | 1.072 |  | seed 42, unpurged |
| E-RL | 5 | (99, 165] | 120 | 21 | 0.2869 | True | 0.7439 | 2.593 | predicted > 2 × observed | 1.268 | predicted > 2 × observed | seed 42, unpurged |
| E-pg | 1 | (22, 49.5] | 30 | 5 | 0.3764 | True | 0.1393 | 0.3702 |  | 0.1854 |  | seed 47, purged |
| E-pg | 1 | (49.5, 99] | 60 | 11 | -2.995 | True | 0.1415 |  | observed effect not positive | 0.3669 | observed effect not positive | seed 47, purged |
| E-pg | 1 | (99, 165] | 120 | 19 | -2.333 | True | 0.1471 |  | observed effect not positive | 0.367 | observed effect not positive | seed 47, purged |
| E-pg | 1 | (165, 231] | 180 | 25 | 1.475 | True | 0.1475 | 0.09999 |  | 0.4665 |  | seed 47, purged |
| E-pg | 2 | (22, 49.5] | 30 | 5 | -1.122 | True | 0.06663 |  | observed effect not positive | 0.2775 | observed effect not positive | seed 47, purged |
| E-pg | 2 | (49.5, 99] | 60 | 11 | 1.268 | True | 0.1127 | 0.08888 |  | 0.4077 |  | seed 47, purged |
| E-pg | 2 | (99, 165] | 120 | 14 | 0.5839 | True | 0.1563 | 0.2678 |  | 0.4872 |  | seed 47, purged |
| E-pg | 2 | (165, 231] | 180 | 24 | 0.4551 | True | 0.1676 | 0.3683 |  | 0.613 |  | seed 47, purged |
| E-pg | 4 | (0, 22] | 10 | 17 | 0.7902 | True | 0.007379 | 0.009338 |  | 0.2521 |  | seed 47, purged |
| E-pg | 4 | (22, 49.5] | 30 | 29 | 0.8497 | True | 0.04302 | 0.05063 |  | 0.5011 |  | seed 47, purged |
| E-pg | 4 | (49.5, 99] | 60 | 22 | 0.9819 | True | 0.0833 | 0.08483 |  | 0.6337 |  | seed 47, purged |
| E-pg | 4 | (99, 165] | 120 | 11 | -0.04719 | True | 0.1945 |  | observed effect not positive | 0.7233 | observed effect not positive | seed 47, purged |
| E-pg | 4 | (165, 231] | 180 | 5 | -1.968 | True | 0.3068 |  | observed effect not positive | 0.8079 | observed effect not positive | seed 47, purged |
| E-pg | 5 | (0, 22] | 10 | 21 | 1.239 | True | 0.07633 | 0.06161 |  | 0.1247 |  | seed 47, purged |
| E-pg | 5 | (22, 49.5] | 30 | 28 | 1.326 | True | 0.2511 | 0.1894 |  | 0.4404 |  | seed 47, purged |
| E-pg | 5 | (49.5, 99] | 60 | 20 | 1.891 | True | 0.2918 | 0.1543 |  | 0.8332 |  | seed 47, purged |
| E-pg | 5 | (99, 165] | 120 | 21 | 0.2869 | True | 0.2918 | 1.017 |  | 0.86 | predicted > 2 × observed | seed 47, purged |
| E-res | 1 | (22, 49.5] | 30 | 5 | 0.3764 | True | 0.3745 | 0.9951 |  | 0.5272 |  | seed 42, unpurged |
| E-res | 1 | (49.5, 99] | 60 | 11 | -2.995 | True | 0.7739 |  | observed effect not positive | 0.8575 | observed effect not positive | seed 42, unpurged |
| E-res | 1 | (99, 165] | 120 | 19 | -2.333 | True | 3.078 |  | observed effect not positive | 3.432 | observed effect not positive | seed 42, unpurged |
| E-res | 1 | (165, 231] | 180 | 25 | 1.475 | True | 7.247 | 4.913 | predicted > 2 × observed | 8.39 | predicted > 2 × observed | seed 42, unpurged |
| E-res | 2 | (22, 49.5] | 30 | 5 | -1.122 | True | 0.08048 |  | observed effect not positive | 0.1924 | observed effect not positive | seed 42, unpurged |
| E-res | 2 | (49.5, 99] | 60 | 11 | 1.268 | True | 0.2773 | 0.2186 |  | 0.3913 |  | seed 42, unpurged |
| E-res | 2 | (99, 165] | 120 | 14 | 0.5839 | True | 0.4923 | 0.8431 |  | 0.6721 |  | seed 42, unpurged |
| E-res | 2 | (165, 231] | 180 | 24 | 0.4551 | True | 0.5624 | 1.236 |  | 0.7494 |  | seed 42, unpurged |
| E-res | 3 | (49.5, 99] | 60 | 7 | 11.3 | False | 0.2771 | 0.02452 |  | 0.02944 |  | seed 42, unpurged |
| E-res | 3 | (99, 165] | 120 | 7 | 22.59 | False | 0.7358 | 0.03257 |  | 0.03226 |  | seed 42, unpurged |
| E-res | 3 | (165, 231] | 180 | 16 | -20.03 | False | 1.578 |  | observed effect not positive | 0.03226 | observed effect not positive | seed 42, unpurged |
| E-res | 4 | (0, 22] | 10 | 17 | 0.7902 | True | 0.009315 | 0.01179 |  | 0.1722 |  | seed 42, unpurged |
| E-res | 4 | (22, 49.5] | 30 | 29 | 0.8497 | True | 0.02397 | 0.0282 |  | 0.252 |  | seed 42, unpurged |
| E-res | 4 | (49.5, 99] | 60 | 22 | 0.9819 | True | 0.04019 | 0.04093 |  | 0.2723 |  | seed 42, unpurged |
| E-res | 4 | (99, 165] | 120 | 11 | -0.04719 | True | 0.1004 |  | observed effect not positive | 0.38 | observed effect not positive | seed 42, unpurged |
| E-res | 4 | (165, 231] | 180 | 5 | -1.968 | True | 0.1916 |  | observed effect not positive | 0.533 | observed effect not positive | seed 42, unpurged |
| E-res | 5 | (0, 22] | 10 | 21 | 1.239 | True | 0.1667 | 0.1345 |  | 0.7102 |  | seed 42, unpurged |
| E-res | 5 | (22, 49.5] | 30 | 28 | 1.326 | True | 0.2494 | 0.1881 |  | 0.9577 |  | seed 42, unpurged |
| E-res | 5 | (49.5, 99] | 60 | 20 | 1.891 | True | 0.3297 | 0.1744 |  | 1.157 |  | seed 42, unpurged |
| E-res | 5 | (99, 165] | 120 | 21 | 0.2869 | True | 0.4589 | 1.6 |  | 1.327 | predicted > 2 × observed | seed 42, unpurged |
| E-res-pg | 1 | (22, 49.5] | 30 | 5 | 0.3764 | True | 0.02514 | 0.06679 |  | 0.02609 |  | seed 47, purged |
| E-res-pg | 1 | (49.5, 99] | 60 | 11 | -2.995 | True | 0.0603 |  | observed effect not positive | 0.06583 | observed effect not positive | seed 47, purged |
| E-res-pg | 1 | (99, 165] | 120 | 19 | -2.333 | True | 0.172 |  | observed effect not positive | 0.3813 | observed effect not positive | seed 47, purged |
| E-res-pg | 1 | (165, 231] | 180 | 25 | 1.475 | True | 0.4944 | 0.3352 |  | 0.5308 |  | seed 47, purged |
| E-res-pg | 2 | (22, 49.5] | 30 | 5 | -1.122 | True | 0.01823 |  | observed effect not positive | 0.01894 | observed effect not positive | seed 47, purged |
| E-res-pg | 2 | (49.5, 99] | 60 | 11 | 1.268 | True | 0.03956 | 0.03119 |  | 0.09949 |  | seed 47, purged |
| E-res-pg | 2 | (99, 165] | 120 | 14 | 0.5839 | True | 0.07544 | 0.1292 |  | 0.1645 |  | seed 47, purged |
| E-res-pg | 2 | (165, 231] | 180 | 24 | 0.4551 | True | 0.08923 | 0.196 |  | 0.1994 |  | seed 47, purged |
| E-res-pg | 4 | (0, 22] | 10 | 17 | 0.7902 | True | 0.0007095 | 0.0008979 |  | 0.03396 |  | seed 47, purged |
| E-res-pg | 4 | (22, 49.5] | 30 | 29 | 0.8497 | True | 0.002632 | 0.003098 |  | 0.07174 |  | seed 47, purged |
| E-res-pg | 4 | (49.5, 99] | 60 | 22 | 0.9819 | True | 0.003482 | 0.003546 |  | 0.08223 |  | seed 47, purged |
| E-res-pg | 4 | (99, 165] | 120 | 11 | -0.04719 | True | 0.01639 |  | observed effect not positive | 0.08223 | observed effect not positive | seed 47, purged |
| E-res-pg | 4 | (165, 231] | 180 | 5 | -1.968 | True | 0.03535 |  | observed effect not positive | 0.1004 | observed effect not positive | seed 47, purged |
| E-res-pg | 5 | (0, 22] | 10 | 21 | 1.239 | True | 0.0715 | 0.0577 |  | 0.2235 |  | seed 47, purged |
| E-res-pg | 5 | (22, 49.5] | 30 | 28 | 1.326 | True | 0.086 | 0.06486 |  | 0.3358 |  | seed 47, purged |
| E-res-pg | 5 | (49.5, 99] | 60 | 20 | 1.891 | True | 0.1202 | 0.06359 |  | 0.3701 |  | seed 47, purged |
| E-res-pg | 5 | (99, 165] | 120 | 21 | 0.2869 | True | 0.1309 | 0.4562 |  | 0.3782 |  | seed 47, purged |

## Flags (39)

| config | sector | bin (L) | minutes | events | observed effect | reference used | predicted median (all rows) | ratio (all rows) | flag (all rows) | predicted median (no planned water) | flag (no planned water) | source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E | 1 | (22, 49.5] | 30 | 5 | 0.3764 | True | 1.272 | 3.379 | predicted > 2 × observed | 1.7 | predicted > 2 × observed | seed 42, unpurged |
| E | 1 | (49.5, 99] | 60 | 11 | -2.995 | True | 2.387 |  | observed effect not positive | 2.66 | observed effect not positive | seed 42, unpurged |
| E | 1 | (99, 165] | 120 | 19 | -2.333 | True | 3.151 |  | observed effect not positive | 4.043 | observed effect not positive | seed 42, unpurged |
| E | 1 | (165, 231] | 180 | 25 | 1.475 | True | 3.434 | 2.328 | predicted > 2 × observed | 5.106 | predicted > 2 × observed | seed 42, unpurged |
| E | 2 | (22, 49.5] | 30 | 5 | -1.122 | True | 0.6618 |  | observed effect not positive | 0.7071 | observed effect not positive | seed 42, unpurged |
| E | 2 | (99, 165] | 120 | 14 | 0.5839 | True | 1.037 | 1.776 |  | 1.277 | predicted > 2 × observed | seed 42, unpurged |
| E | 2 | (165, 231] | 180 | 24 | 0.4551 | True | 1.05 | 2.308 | predicted > 2 × observed | 1.321 | predicted > 2 × observed | seed 42, unpurged |
| E | 3 | (165, 231] | 180 | 16 | -20.03 | False | 1.128 |  | observed effect not positive | 0.005717 | observed effect not positive | seed 42, unpurged |
| E | 4 | (99, 165] | 120 | 11 | -0.04719 | True | 0.1867 |  | observed effect not positive | 1.67 | observed effect not positive | seed 42, unpurged |
| E | 4 | (165, 231] | 180 | 5 | -1.968 | True | 0.3008 |  | observed effect not positive | 1.778 | observed effect not positive | seed 42, unpurged |
| E | 5 | (99, 165] | 120 | 21 | 0.2869 | True | 1.222 | 4.259 | predicted > 2 × observed | 2.929 | predicted > 2 × observed | seed 42, unpurged |
| E-RL | 1 | (22, 49.5] | 30 | 5 | 0.3764 | True | 1.295 | 3.441 | predicted > 2 × observed | 1.512 | predicted > 2 × observed | seed 42, unpurged |
| E-RL | 1 | (49.5, 99] | 60 | 11 | -2.995 | True | 2.048 |  | observed effect not positive | 2.856 | observed effect not positive | seed 42, unpurged |
| E-RL | 1 | (99, 165] | 120 | 19 | -2.333 | True | 3.29 |  | observed effect not positive | 5.268 | observed effect not positive | seed 42, unpurged |
| E-RL | 1 | (165, 231] | 180 | 25 | 1.475 | True | 4.872 | 3.303 | predicted > 2 × observed | 7.526 | predicted > 2 × observed | seed 42, unpurged |
| E-RL | 2 | (22, 49.5] | 30 | 5 | -1.122 | True | 0.06214 |  | observed effect not positive | 0.09677 | observed effect not positive | seed 42, unpurged |
| E-RL | 3 | (165, 231] | 180 | 16 | -20.03 | False | 1.214 |  | observed effect not positive | 0.04552 | observed effect not positive | seed 42, unpurged |
| E-RL | 4 | (99, 165] | 120 | 11 | -0.04719 | True | 0.2263 |  | observed effect not positive | 1.992 | observed effect not positive | seed 42, unpurged |
| E-RL | 4 | (165, 231] | 180 | 5 | -1.968 | True | 0.3428 |  | observed effect not positive | 2.516 | observed effect not positive | seed 42, unpurged |
| E-RL | 5 | (99, 165] | 120 | 21 | 0.2869 | True | 0.7439 | 2.593 | predicted > 2 × observed | 1.268 | predicted > 2 × observed | seed 42, unpurged |
| E-pg | 1 | (49.5, 99] | 60 | 11 | -2.995 | True | 0.1415 |  | observed effect not positive | 0.3669 | observed effect not positive | seed 47, purged |
| E-pg | 1 | (99, 165] | 120 | 19 | -2.333 | True | 0.1471 |  | observed effect not positive | 0.367 | observed effect not positive | seed 47, purged |
| E-pg | 2 | (22, 49.5] | 30 | 5 | -1.122 | True | 0.06663 |  | observed effect not positive | 0.2775 | observed effect not positive | seed 47, purged |
| E-pg | 4 | (99, 165] | 120 | 11 | -0.04719 | True | 0.1945 |  | observed effect not positive | 0.7233 | observed effect not positive | seed 47, purged |
| E-pg | 4 | (165, 231] | 180 | 5 | -1.968 | True | 0.3068 |  | observed effect not positive | 0.8079 | observed effect not positive | seed 47, purged |
| E-pg | 5 | (99, 165] | 120 | 21 | 0.2869 | True | 0.2918 | 1.017 |  | 0.86 | predicted > 2 × observed | seed 47, purged |
| E-res | 1 | (49.5, 99] | 60 | 11 | -2.995 | True | 0.7739 |  | observed effect not positive | 0.8575 | observed effect not positive | seed 42, unpurged |
| E-res | 1 | (99, 165] | 120 | 19 | -2.333 | True | 3.078 |  | observed effect not positive | 3.432 | observed effect not positive | seed 42, unpurged |
| E-res | 1 | (165, 231] | 180 | 25 | 1.475 | True | 7.247 | 4.913 | predicted > 2 × observed | 8.39 | predicted > 2 × observed | seed 42, unpurged |
| E-res | 2 | (22, 49.5] | 30 | 5 | -1.122 | True | 0.08048 |  | observed effect not positive | 0.1924 | observed effect not positive | seed 42, unpurged |
| E-res | 3 | (165, 231] | 180 | 16 | -20.03 | False | 1.578 |  | observed effect not positive | 0.03226 | observed effect not positive | seed 42, unpurged |
| E-res | 4 | (99, 165] | 120 | 11 | -0.04719 | True | 0.1004 |  | observed effect not positive | 0.38 | observed effect not positive | seed 42, unpurged |
| E-res | 4 | (165, 231] | 180 | 5 | -1.968 | True | 0.1916 |  | observed effect not positive | 0.533 | observed effect not positive | seed 42, unpurged |
| E-res | 5 | (99, 165] | 120 | 21 | 0.2869 | True | 0.4589 | 1.6 |  | 1.327 | predicted > 2 × observed | seed 42, unpurged |
| E-res-pg | 1 | (49.5, 99] | 60 | 11 | -2.995 | True | 0.0603 |  | observed effect not positive | 0.06583 | observed effect not positive | seed 47, purged |
| E-res-pg | 1 | (99, 165] | 120 | 19 | -2.333 | True | 0.172 |  | observed effect not positive | 0.3813 | observed effect not positive | seed 47, purged |
| E-res-pg | 2 | (22, 49.5] | 30 | 5 | -1.122 | True | 0.01823 |  | observed effect not positive | 0.01894 | observed effect not positive | seed 47, purged |
| E-res-pg | 4 | (99, 165] | 120 | 11 | -0.04719 | True | 0.01639 |  | observed effect not positive | 0.08223 | observed effect not positive | seed 47, purged |
| E-res-pg | 4 | (165, 231] | 180 | 5 | -1.968 | True | 0.03535 |  | observed effect not positive | 0.1004 | observed effect not positive | seed 47, purged |
