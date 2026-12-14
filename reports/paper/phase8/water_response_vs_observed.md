# Predicted rise vs observed change after irrigation events (plausibility check)

Observed effect = median change of the 144-row mean soil moisture after the events of a volume bin minus the median drift of rows without planned water (P8-D25). It is a plausibility reference, not ground truth: the observed changes are noisy, are not adjusted for the conditions under which irrigation was applied, and do not grow with volume. Predicted = median over all test rows of the refits (purged: seed 47; grouped CV: seed 42). Sector 3 has no usable reference and is not compared under the purge.


| sector | minutes | events | observed effect | ET-Eng-M, grouped CV | ET-Eng-M, purged CV | ET-Eng-M-Res24, grouped CV | ET-Eng-M-Res24, purged CV |
|---|---|---|---|---|---|---|---|
| 1 | 30 | 5 | 0.376 | 1.272 | 0.139 | 0.375 | 0.025 |
| 1 | 60 | 11 | -2.995 | 2.387 | 0.141 | 0.774 | 0.06 |
| 1 | 120 | 19 | -2.333 | 3.151 | 0.147 | 3.078 | 0.172 |
| 1 | 180 | 25 | 1.475 | 3.434 | 0.147 | 7.247 | 0.494 |
| 2 | 30 | 5 | -1.122 | 0.662 | 0.067 | 0.08 | 0.018 |
| 2 | 60 | 11 | 1.268 | 0.838 | 0.113 | 0.277 | 0.04 |
| 2 | 120 | 14 | 0.584 | 1.037 | 0.156 | 0.492 | 0.075 |
| 2 | 180 | 24 | 0.455 | 1.05 | 0.168 | 0.562 | 0.089 |
| 3 | 60 | 7 | 11.3 | 0.266 | — | 0.277 | — |
| 3 | 120 | 7 | 22.59 | 0.454 | — | 0.736 | — |
| 3 | 180 | 16 | -20.03 | 1.128 | — | 1.578 | — |
| 4 | 10 | 17 | 0.79 | 0.014 | 0.007 | 0.009 | 0.001 |
| 4 | 30 | 29 | 0.85 | 0.038 | 0.043 | 0.024 | 0.003 |
| 4 | 60 | 22 | 0.982 | 0.071 | 0.083 | 0.04 | 0.003 |
| 4 | 120 | 11 | -0.047 | 0.187 | 0.195 | 0.1 | 0.016 |
| 4 | 180 | 5 | -1.968 | 0.301 | 0.307 | 0.192 | 0.035 |
| 5 | 10 | 21 | 1.239 | 0.326 | 0.076 | 0.167 | 0.071 |
| 5 | 30 | 28 | 1.326 | 0.775 | 0.251 | 0.249 | 0.086 |
| 5 | 60 | 20 | 1.891 | 1.106 | 0.292 | 0.33 | 0.12 |
| 5 | 120 | 21 | 0.287 | 1.222 | 0.292 | 0.459 | 0.131 |


## Predicted > 2 × observed (flags of P8-D25, all rows)


| model | protocol | sector | minutes | events | observed effect | predicted median (all rows) | ratio (all rows) |
|---|---|---|---|---|---|---|---|
| ET-Eng-M | grouped CV | 1 | 30 | 5 | 0.376 | 1.272 | 3.379 |
| ET-Eng-M | grouped CV | 1 | 180 | 25 | 1.475 | 3.434 | 2.328 |
| ET-Eng-M | grouped CV | 2 | 180 | 24 | 0.455 | 1.05 | 2.308 |
| ET-Eng-M | grouped CV | 5 | 120 | 21 | 0.287 | 1.222 | 4.259 |
| ET-Eng-M-ResLast | grouped CV | 1 | 30 | 5 | 0.376 | 1.295 | 3.441 |
| ET-Eng-M-ResLast | grouped CV | 1 | 180 | 25 | 1.475 | 4.872 | 3.303 |
| ET-Eng-M-ResLast | grouped CV | 5 | 120 | 21 | 0.287 | 0.744 | 2.593 |
| ET-Eng-M-Res24 | grouped CV | 1 | 180 | 25 | 1.475 | 7.247 | 4.913 |
