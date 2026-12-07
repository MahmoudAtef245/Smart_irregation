# Track M inputs and when each becomes available

Bin t = [t, t + 10 min); decision time tau = t + 10 min. Only `water_vol_to_24h` (the decision) refers to time after tau (R-09).

| input | construction | available at | AquaGuard node |
|---|---|---|---|
| soil_moisture | cleaned probe reading in bin t | tau = t + 10 min | AquaGuard: yes (root-zone weighted 10/30/60 cm, A-16) |
| ec | probe EC in bin t; error codes -> missing (R-05) | tau | no (F2+EC only) |
| ph | probe pH in bin t; error codes -> missing (R-05) | tau | no |
| weather_temp/humidity/rain/radiation | ERA5 value of bin t - 60 min | hour <= t | yes (node sensors) |
| weather_pressure, weather_wind_speed | ERA5 value of bin t - 60 min | hour <= t | forecast only (OpenWeatherMap, 3-h steps) |
| soil_temperature_0-7cm | ERA5 value of bin t - 60 min | hour <= t | no (node probe is at 30 cm) |
| soil_temperature_7-18cm | ERA5 7-28 cm band, bin t - 60 min | hour <= t | yes (stands in for the 30-cm probe) |
| quarter, day_period | calendar of t | tau | yes (clock) |
| water_vol_past_4h | litres in bins t-23 ... t (sector flow rate, S5 = 0.4 L/min) | tau | yes (controller) |
| water_vol_to_24h | PLANNED litres in bins t+1 ... t+144 = (tau, tau + 24 h] (decision variable, R-09) | decision at tau | yes (controller / optimiser) |
| target_24h (not an input) | cleaned reading in bin t+144, else t+143, else t+145 | tau + 24 h (+/- 10 min) | - |
