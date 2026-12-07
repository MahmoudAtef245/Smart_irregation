# REVIEW PACKET

## Checkpoint 0: paper read, data audited (2026-12-07)

### What was done
- Saved the task prompt as `CLAUDE.md`, with an appendix naming the input files:
  - paper: `p2irre.pdf`;
  - dataset: `Soil Moisture, Irrigation Actuator and Weather Dat/`.
- Created `.venv` (Python 3.11.7) and a pinned `requirements.txt`. Stack: numpy, pandas, scikit-learn, scipy, matplotlib, seaborn, optuna, shap, joblib, pyyaml, xgboost, lightgbm, plus pytest and their dependencies.
- Read all 17 pages of the paper and wrote `reports/PAPER_SPEC.md`. It covers:
  - the task, inputs, algorithm, preprocessing and protocol;
  - every reported number with page/table;
  - prediction-level results kept separate from decision-level results;
  - an inventory of every figure and table, the baselines, and open questions.
- Wrote `src/data/audit.py`, driven by `configs/audit.yaml` and `configs/paths.yaml`. It profiles the raw, merged and preprocessed layers and tests how the published targets and water features were built. It also re-runs the authors' unmodified stage-02 code, compares the target's class mix with Fig. 5, computes descriptive correlations, and previews three possible splits.
- Wrote `reports/DATA_AUDIT.md` (including the paper-variable → column table and the AquaGuard availability table), `ASSUMPTIONS.md` (A-01 … A-11), `DECISIONS.md` (D-01 … D-06) and `README.md`.
- **No model was trained. No split was locked. No test data was touched.**

### Commands to reproduce
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.data.audit --config configs/audit.yaml   # about 1 min
```

### Key tables (from `reports/tables/00_audit_tables.md`)

**Prediction results to beat** (paper Table 3, p. 11, 3-day Stratified Group CV, XGBoost per sector):

| Sector | F1-Macro | Accuracy | MAE | R² |
|---|---|---|---|---|
| 1 | 0.97 | 0.95 | 1.71 | 0.89 |
| 2 | 0.97 | 0.96 | 0.60 | 0.99 |
| 3 | 0.66 | 0.76 | 3.69 | 0.65 |
| 4 | 0.92 | 0.87 | 2.07 | 0.92 |
| 5 | 0.98 | 0.95 | 2.08 | 0.98 |

**Published preprocessed data** [00_preprocessed_profile]:

| Sector | Rows | From | To | Gaps > 24 h | Irrigation onsets | Last validated event |
|---|---|---|---|---|---|---|
| 1 | 9,531 | 2025-02-28 | 2025-09-04 | 15 | 100 | 2025-07-13 |
| 2 | 11,929 | 2025-02-28 | 2025-09-23 | 15 | 242 | 2025-07-13 |
| 3 | 1,118 | 2025-02-14 | 2025-06-25 | 20 | 61 | 2025-07-11 |
| 4 | 12,676 | 2025-03-01 | 2025-09-23 | 12 | 310 | 2025-08-31 |
| 5 | 11,814 | 2025-02-11 | 2025-09-22 | 13 | 122 | 2025-08-30 |

**How the published columns were built** [00_construction_best, 00_realised_horizon_rows]:
- All windows are counted in **rows** of the cleaned series. The row-based reconstruction matches 100 % of rows outside each file's last 144.
- Water volumes use **1.1 L/min in every sector**; the paper's Eq. 14 says 0.4 for S5.

| Sector | "144 rows ahead" = exactly 24 h | Median span (h) | 90th pct span (h) | Max span (h) |
|---|---|---|---|---|
| 1 | 48.3 % | 24.67 | 155.6 | 524.2 |
| 2 | 60.1 % | 24 | 122.5 | 601 |
| 3 | 0 % | 335.7 | 551.8 | 678 |
| 4 | 30.1 % | 24.33 | 117.3 | 416.3 |
| 5 | 19.1 % | 28.33 | 115 | 639.8 |

**Authors' code re-run vs published files** [00_authors_rerun_vs_published]: 6,233 / 8,236 / 0 / 8,764 / 7,320 rows against 9,531 / 11,929 / 1,118 / 12,676 / 11,814 published. The code no longer produces the published files.

**Split preview** [00_split_preview]. Irrigated rows in validation / test per sector:

| Option | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| A: common cut dates (CLAUDE.md default) | 0 / no test rows | 0 / 0 | no val or test rows | 16 / 0 | 6 / 0 |
| B: per-sector row quantiles | 0 / 0 | 0 / 0 | 25 / 6 | 8 / 0 | 2 / 0 |
| C: per-sector, irrigation season only | 14 / 40 | 161 / 213 | 25 / 6 | 44 / 17 | 15 / 8 |

### New figures
- `reports/figures/00_series_per_sector.png`: raw vs retained soil moisture per sector (our version of Fig. 4).
- `reports/figures/00_missingness.png`: daily availability of the sensors and of the rows kept.
- `reports/figures/00_distributions.png`: target and `water_vol_to_24h` histograms with the K_s thresholds.
- `reports/figures/00_class_distribution_vs_paper.png`: class mix of the target vs Fig. 5.
- `reports/figures/00_daily_water.png`: daily applied water per sector.

### Deviations from the paper and new assumptions
- The dataset differs from the paper's description:
  - the targets are row-windowed, not 24 h;
  - the S5 flow rate is 1.1 L/min, not 0.4;
  - the date range is Feb–Sep, not Mar–Oct;
  - Sector 3 ends 2025-06-25, whereas Fig. 4 shows data to late July;
  - the class mix differs from Fig. 5 by up to 21.7 pp. See DATA_AUDIT §5.
- **Confirmed from the paper:** the model choice was restricted to MILP-embeddable tree ensembles (p. 10). Linear models and neural networks are named as embeddable (p. 6) but were not tried.
- Proposed assumptions for Phase 1: A-01, A-02, A-04 … A-11 (ASSUMPTIONS.md).

### What looks suspicious
1. **High R² may come from regime separation, not from learning the response to irrigation.**
   - In S1 and S2 the target is bimodal: an irrigated season around 40–55 % and a post-irrigation plateau around 15–22 % that fills August–September (`00_distributions.png`).
   - An R² of 0.99 (S2) is reachable by telling the two regimes apart.
   - Under random 3-day blocks, neighbouring days of the same plateau are in training.
2. **Leakage in the paper's protocol.**
   - Random 3-day blocks with a forward 144-row target mean that rows near a block edge have target windows reaching into neighbouring blocks, which may be in the training folds.
   - With row-counted windows, a "24-h" target can reach 678 h ahead.
3. **`water_vol_to_24h` is endogenous.** Irrigation was triggered by falling moisture. The Spearman correlation between `water_vol_to_24h` and the realised moisture change is −0.011 / −0.057 / −0.222 / 0.132 / 0.079 [00_pearson_with_target].
4. **EC is the top SHAP feature** (Fig. 7) and correlates 0.935 / 0.953 with the target in S1 / S2. This is plausible (EC tracks the probe's water content), but it is a likely season proxy. The AquaGuard node cannot measure EC.
5. **F1-Macro is above Accuracy** in S1, S2 and S5 (Table 3) despite heavy class imbalance. Their metric computation may differ from ours.
6. **S5 has 1,406 rows below 5 % VWC (415 exactly 0)**, from the February segment and the September dry-down. This looks like a probe out of the substrate, not real soil moisture.

### Open questions for the reviewer
- **Q1. Target.** Use the published row-windowed `target_mean_24h` (faithful to the published data, A-04)? Or rebuild a true clock-time 24-h mean from the merged layer (faithful to the paper's definition)? We propose the published target for the Phase-1 reproduction. The clock-time target could then be added as a labelled robustness row in Phase 2/3. Is that acceptable?
- **Q2. Split.** The CLAUDE.md default (option A) leaves S1 and S3 without test data and has no irrigation in any test set. We recommend **option C**: per-sector chronological 70/15/15 within each sector's irrigation season, with a 144-row purge gap at each cut, and the post-season dry-down reported as a separate out-of-season test. Alternatives are B (all rows, per-sector cuts) or A with S3 evaluated only under the paper's CV. Which one should we lock?
- **Q3. Sector-5 rows near 0 % VWC.** Keep them (faithful; affects 12 % of S5), or exclude them as sensor faults with a documented rule? Default: keep for the reproduction and flag them.
- **Q4. pH/EC error codes** (S3: 28 rows, S5: 33 rows). Keep as published for the reproduction (A-09), and filter in our F1/F2 pipelines? Or keep them everywhere?
- **Q5. AquaGuard F2 set.**
  - Does the forecast feed provide surface pressure and wind speed?
  - How many soil-temperature probes are there, and at what depths?
  - Which moisture depth (10 / 30 / 60 cm) should stand in for the paper's single probe?
  - Default: F2 = soil_moisture, weather_temp, weather_humidity, weather_rain, weather_radiation, soil_temperature_0-7cm, quarter, day_period, water_vol_past_4h, water_vol_to_24h.
- **Q6. Paper CV details** (A-06): 5 folds, stratified on the row's target class, 3-day blocks from each sector's first timestamp, seed 42. Acceptable?

### Plan for Phase 1 (after "continue")
1. `src/data/load.py` and `src/features/build.py` (F0 features, published target), with pytest tests for split ordering and no-future-value features.
2. `src/data/split.py`: lock the split chosen in Q2 and save cut dates and indices to `data/splits/`; add a test that train, validation and test do not overlap in time.
3. `src/models/adamo.py`: per-sector XGBoost with defaults and a +1 monotone constraint on `water_vol_to_24h`, run under (a) the paper's 3-day Stratified Group CV and (b) our chronological split.
4. Naive baseline. Persistence is the natural floor: ŷ = current `soil_moisture`, since the target is the mean moisture of the next 24 h. Also a per-sector training mean.
5. Shared metric code: MAE, RMSE, R², F1-Macro, Accuracy, MAPE, max error, bias. Rows go to `reports/results.csv`; the one allowed test evaluation of Adamo goes to `reports/test_log.csv`.
6. `reports/tables/phase1_reproduction.md`. If the main metric (R², the paper's selection metric) differs by more than 10 % in any sector, stop and list causes. Given the data-version differences above, a gap in Sector 3 is likely.
