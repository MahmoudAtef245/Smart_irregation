# Global SHAP importance (purged CV, seed 42 fold models; mean |SHAP|, % VWC)

Refits: 40 fold models, all reproduce their records exactly (max |refit − record| = 0.0e+00); platform per configuration: ET-Eng-M-Res24 laptop, ET-Eng-M kaggle. For ET-Eng-M-Res24 the explained output is the tree part (the residual over the 24-h mean o(t)); o(t) itself is not attributed.


| model | rank | feature | mean_abs_shap |
|---|---|---|---|
| ET-Eng-M | 1 | sm_max_24h | 2.154 |
| ET-Eng-M | 2 | sm_mean_24h | 1.888 |
| ET-Eng-M | 3 | sm_mean_6h | 1.875 |
| ET-Eng-M | 4 | doy_sin | 1.434 |
| ET-Eng-M | 5 | hours_since_irrigation | 1.229 |
| ET-Eng-M | 6 | quarter | 1.213 |
| ET-Eng-M | 7 | sm_min_24h | 0.9628 |
| ET-Eng-M | 8 | ec | 0.9033 |
| ET-Eng-M | 9 | soil_moisture | 0.8428 |
| ET-Eng-M | 10 | sm_lag_1h | 0.5053 |
| ET-Eng-M-Res24 | 1 | sm_mean_24h | 0.2229 |
| ET-Eng-M-Res24 | 2 | quarter | 0.2006 |
| ET-Eng-M-Res24 | 3 | doy_sin | 0.183 |
| ET-Eng-M-Res24 | 4 | sm_min_24h | 0.1563 |
| ET-Eng-M-Res24 | 5 | sm_max_24h | 0.1384 |
| ET-Eng-M-Res24 | 6 | water_vol_to_24h | 0.1201 |
| ET-Eng-M-Res24 | 7 | doy_cos | 0.1083 |
| ET-Eng-M-Res24 | 8 | hours_since_irrigation | 0.1066 |
| ET-Eng-M-Res24 | 9 | temp_mean_24h | 0.0979 |
| ET-Eng-M-Res24 | 10 | soil_temperature_7-18cm | 0.0831 |
