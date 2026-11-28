# Model evaluation - 7-day weather forecasting (v1)

All numbers below are copied from `models/v1/metrics.json`, produced by `python model_build/train.py --out models/v1`
(runtime 48 min). Nothing is rescaled; MAE/RMSE/bias are in physical units, R2 is dimensionless.

## 1. Executive summary

- The original models reported near-perfect scores because of target leakage. Re-created faithfully, the original temp protocol
  gives raw MAE 3.5e-05 degC and R2 = 0.9999999998 (the notebook also multiplied MAE by 100). Those numbers measure
  an arithmetic identity, not forecasting skill.
- The corrected system is a set of 7 global models (one per target) used recursively for 1..7 days, evaluated on 2025 with
  359 daily forecast origins x 63 locations x 7 horizons, with no access to observations after the issue date.
- Honest result: at **1 day** ahead the models beat the best simple baseline for every target (e.g. temp MAE 0.671 vs
  0.789 degC for persistence). The gain shrinks quickly with horizon; at **7 days** the models are
  *worse* than plain climatology for temp, temp_min, temp_max, wind_speed and cloud_cover, and only marginally better for humidity.
  Rainfall is barely predictable beyond one day (R2 at h1 = 0.20, near 0 afterwards).
- Bundle size 4.4 MB total (previous artifacts: 3.7 GB). Served under Render-Free-like limits (512 MB, 0.1 CPU) a
  7-day forecast takes about 2 s warm and the container stays below 175 MB (section 11).
- The deployed bundle is trained on 2021-01-01..2024-12-31 only. 2025 is a clean backtest.

### Test MAE (2025, recursive forecast) vs the best baseline at each horizon

| target | unit | model MAE h1 | best baseline h1 | model MAE h3 | best baseline h3 | model MAE h7 | best baseline h7 |
|---|---|---|---|---|---|---|---|
| temp | °C | 0.671 | 0.789 (persistence) | 1.178 | 1.246 (climatology) | 1.367 | 1.257 (climatology) |
| temp_min | °C | 0.705 | 0.876 (persistence) | 1.161 | 1.272 (climatology) | 1.317 | 1.285 (climatology) |
| temp_max | °C | 1.131 | 1.291 (persistence) | 1.636 | 1.701 (climatology) | 1.788 | 1.704 (climatology) |
| humidity | % | 3.563 | 3.957 (persistence) | 5.276 | 5.590 (climatology) | 5.546 | 5.609 (climatology) |
| rain_sum | mm | 4.796 | 5.840 (climatology) | 5.406 | 5.834 (climatology) | 5.404 | 5.839 (climatology) |
| wind_speed | km/h | 2.830 | 3.271 (persistence) | 3.369 | 3.435 (climatology) | 3.481 | 3.439 (climatology) |
| cloud_cover | % | 13.805 | 14.455 (persistence) | 18.456 | 18.073 (climatology) | 19.152 | 17.973 (climatology) |


## 2. Dataset

Open-Meteo archive daily data, 63 Vietnamese locations x 1827 contiguous days (local dates 2021-01-01..2026-01-01), 7 targets:
temp, temp_min, temp_max (degC), humidity, cloud_cover (%), rain_sum (mm), wind_speed (km/h, **daily maximum** 10 m wind). No missing values.
Locations carry terrain (lowland/coastal/highland), urban/rural and one of 7 climate zones. The `date` column in the CSV
is local midnight stored as UTC (e.g. `2020-12-31 17:00+00:00` is 2021-01-01 local); `weather_ml.data.load_history` converts it.
Splits are chronological: train 2021-01-01..2023-12-31, validation 2024, test 2025-01-01..2026-01-01 (forecast target dates
2025-01-02..2026-01-01; last origin 2025-12-25 so every origin has a full 7-day horizon).

## 3. Problems in the original work

1. **Target leakage.** Features were rolling mean/std computed with `rolling(w)` *including the current day* and
   `change = t - t.shift(1)` (`diff()`), also including the current day. With lag_1 present, `t = lag_1 + change` exactly, so the
   model reconstructs the target (R2 ~ 1).
2. **Test-set model selection.** The best model per zone was chosen by its score on the test year (2025).
3. **MAE x 100.** Reported MAE was multiplied by 100, hiding physical units.
4. **Inference gap bug.** The serving code ignored the gap between the last observation and the requested date and had no
   recursion, so features for far-future dates were computed from stale data.
5. **Terrain flag mismatch.** Serving used Vietnamese terrain labels while training used English ones; flags were always 0.
6. **Wind unit mislabel.** Wind is the daily max 10 m wind in km/h, not m/s.
7. **Off-by-one date.** `tz_localize(None)` on a UTC timestamp kept the UTC date (the previous day for local midnight).
8. **3.7 GB of artifacts** (per-zone RandomForest pickles), unusable for deployment.

## 4. Leakage corrections

- Features (`weather_ml/features.py`): the row for day d uses only same-location observations with date < d
  (lags 1,2,3,7; rolling mean 3/7/14, std 7/14 over shifted data; 30-day rain mean; lag-1 change/anomaly), calendar, static site
  info, and climatology for d (known in advance). Leakage tests are in `tests/test_features.py`.
- Climatology is a target-mean encoding. In the selection stage it is fit on 2021-2023 only; in the final stage on 2021-2024.
  It is never fit on test data.
- Multi-day forecasts are recursive (`weather_ml.forecast.recursive_forecast`): step h consumes step h-1 *predictions*.
- Model selection used validation only; test was evaluated once, after the final refit.

### Reproduction of the original leaky protocol (temp only; `leaky_reproduction` in train.py)

Original features (lags 1/3/7, rolling mean/std 3/7/14 including the current day, `change`), per-climate-zone Ridge(alpha=0.1),
split at 2025-01-01, pooled over 23058 test rows:

| protocol | MAE (degC) | RMSE | R2 |
|---|---|---|---|
| ORIGINAL (leaky), raw | 3.54e-05 | 5.30e-05 | 0.9999999998 |
| ORIGINAL as reported (x100) | 3.54e-03 | - | - |
| Corrected, 1-day-ahead, global model | 0.671 | 0.957 | 0.944 |
| Corrected, 3-day recursive | 1.178 | - | - |
| Corrected, 7-day recursive | 1.367 | - | - |

The leaky score is about four orders of magnitude better than any honest forecast; it is not achievable. The reproduction uses
local dates (the original used the shifted UTC date), which does not affect the leak.

## 5. Evaluation protocol

- Rolling origin: for every issue date 2025-01-01..2025-12-25 (n=359), forecast horizons 1..7 for all 63 locations
  with history up to and including the issue date only. Each (location, issue, horizon) is one sample.
- Validation sanity check: same procedure on weekly 2024 issue dates (52 origins) with a train-only fit.
- Metrics: MAE, RMSE, R2, mean bias (prediction minus actual). No accuracy percentages.
- Seasons use the target date (DJF, MAM, JJA, SON); climate zones as in the dataset.

## 6. Baselines

Same rolling-origin protocol: **persistence** (value on the issue date for all horizons), **climatology** (the smoothed
day-of-year climatology used as a model feature, fit on 2021-2024), **ma7** (mean of the 7 days up to the issue date).

## 7. Features

102 float features (`weather_ml.features.FEATURE_COLUMNS`): per target lags, rolling stats, change, anomaly and climatology (7 x 14),
30-day rain mean, day-of-year/month sin-cos, lat/lon, urban flag, terrain and climate-zone one-hots. Cross-target lags are included
because the recursive forecaster predicts all targets jointly.
Caveat: training rows see a climatology that includes their own target value (about 3 years x 31 days of data per cell), a mild
in-sample encoding that validation/test rows do not have. Evaluation is unaffected (climatology there is fit on earlier periods only),
but the model may slightly over-weight the climatology feature.

## 8. Model configurations

Candidates per target (scikit-learn only, to keep serving dependencies minimal and the bundle small; lightgbm/xgboost not used):
Ridge in a StandardScaler pipeline (alpha 1, 100), HistGradientBoostingRegressor (3 configs), and for rain_sum also Ridge and HGB
with a log1p target (`TransformedTargetRegressor`). A 60-tree RandomForest was timed (about 35 s per fit, slower inference) and left out
of the grid for time and size. Seed 42 everywhere. Selection: lowest validation MAE at h=1 (teacher-forced, train-only fit).

- temp: Ridge {'alpha': 1.0} -> val MAE h1 0.6965
- temp: Ridge {'alpha': 100.0} -> val MAE h1 0.6971
- temp: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.08, 'max_leaf_nodes': 15, 'min_samples_leaf': 100, 'l2_regularization': 1.0} -> val MAE h1 0.6855
- temp: HistGradientBoosting {'max_iter': 300, 'learning_rate': 0.05, 'max_leaf_nodes': 31, 'min_samples_leaf': 50, 'l2_regularization': 1.0} -> val MAE h1 0.6883
- temp: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6} -> val MAE h1 0.6851
- temp_min: Ridge {'alpha': 1.0} -> val MAE h1 0.6576
- temp_min: Ridge {'alpha': 100.0} -> val MAE h1 0.6582
- temp_min: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.08, 'max_leaf_nodes': 15, 'min_samples_leaf': 100, 'l2_regularization': 1.0} -> val MAE h1 0.6685
- temp_min: HistGradientBoosting {'max_iter': 300, 'learning_rate': 0.05, 'max_leaf_nodes': 31, 'min_samples_leaf': 50, 'l2_regularization': 1.0} -> val MAE h1 0.6658
- temp_min: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6} -> val MAE h1 0.6677
- temp_max: Ridge {'alpha': 1.0} -> val MAE h1 1.2022
- temp_max: Ridge {'alpha': 100.0} -> val MAE h1 1.2023
- temp_max: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.08, 'max_leaf_nodes': 15, 'min_samples_leaf': 100, 'l2_regularization': 1.0} -> val MAE h1 1.1891
- temp_max: HistGradientBoosting {'max_iter': 300, 'learning_rate': 0.05, 'max_leaf_nodes': 31, 'min_samples_leaf': 50, 'l2_regularization': 1.0} -> val MAE h1 1.1981
- temp_max: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6} -> val MAE h1 1.1813
- humidity: Ridge {'alpha': 1.0} -> val MAE h1 3.4167
- humidity: Ridge {'alpha': 100.0} -> val MAE h1 3.4049
- humidity: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.08, 'max_leaf_nodes': 15, 'min_samples_leaf': 100, 'l2_regularization': 1.0} -> val MAE h1 3.3720
- humidity: HistGradientBoosting {'max_iter': 300, 'learning_rate': 0.05, 'max_leaf_nodes': 31, 'min_samples_leaf': 50, 'l2_regularization': 1.0} -> val MAE h1 3.3765
- humidity: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6} -> val MAE h1 3.3449
- rain_sum: Ridge {'alpha': 1.0} -> val MAE h1 5.1251
- rain_sum: Ridge {'alpha': 100.0} -> val MAE h1 5.1202
- rain_sum: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.08, 'max_leaf_nodes': 15, 'min_samples_leaf': 100, 'l2_regularization': 1.0} -> val MAE h1 4.9152
- rain_sum: HistGradientBoosting {'max_iter': 300, 'learning_rate': 0.05, 'max_leaf_nodes': 31, 'min_samples_leaf': 50, 'l2_regularization': 1.0} -> val MAE h1 4.9296
- rain_sum: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6} -> val MAE h1 4.8817
- rain_sum: Ridge +log1p {'alpha': 1.0} -> val MAE h1 4.6003
- rain_sum: HistGradientBoosting +log1p {'max_iter': 200, 'learning_rate': 0.08, 'max_leaf_nodes': 15, 'min_samples_leaf': 100, 'l2_regularization': 1.0} -> val MAE h1 4.3722
- wind_speed: Ridge {'alpha': 1.0} -> val MAE h1 2.6005
- wind_speed: Ridge {'alpha': 100.0} -> val MAE h1 2.5961
- wind_speed: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.08, 'max_leaf_nodes': 15, 'min_samples_leaf': 100, 'l2_regularization': 1.0} -> val MAE h1 2.5873
- wind_speed: HistGradientBoosting {'max_iter': 300, 'learning_rate': 0.05, 'max_leaf_nodes': 31, 'min_samples_leaf': 50, 'l2_regularization': 1.0} -> val MAE h1 2.5932
- wind_speed: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6} -> val MAE h1 2.5779
- cloud_cover: Ridge {'alpha': 1.0} -> val MAE h1 14.0765
- cloud_cover: Ridge {'alpha': 100.0} -> val MAE h1 14.0504
- cloud_cover: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.08, 'max_leaf_nodes': 15, 'min_samples_leaf': 100, 'l2_regularization': 1.0} -> val MAE h1 13.7864
- cloud_cover: HistGradientBoosting {'max_iter': 300, 'learning_rate': 0.05, 'max_leaf_nodes': 31, 'min_samples_leaf': 50, 'l2_regularization': 1.0} -> val MAE h1 13.9155
- cloud_cover: HistGradientBoosting {'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6} -> val MAE h1 13.7909


Final choice (refit on 2021-2024; climatology refit on 2021-2024):

| target | algorithm | params |
|---|---|---|
| temp | HistGradientBoosting | `{'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6}` |
| temp_min | Ridge | `{'alpha': 1.0}` |
| temp_max | HistGradientBoosting | `{'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6}` |
| humidity | HistGradientBoosting | `{'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6}` |
| rain_sum | HistGradientBoosting (log1p target) | `{'max_iter': 200, 'learning_rate': 0.08, 'max_leaf_nodes': 15, 'min_samples_leaf': 100, 'l2_regularization': 1.0}` |
| wind_speed | HistGradientBoosting | `{'max_iter': 200, 'learning_rate': 0.05, 'max_leaf_nodes': 15, 'min_samples_leaf': 200, 'max_depth': 6}` |
| cloud_cover | HistGradientBoosting | `{'max_iter': 200, 'learning_rate': 0.08, 'max_leaf_nodes': 15, 'min_samples_leaf': 100, 'l2_regularization': 1.0}` |

Validation checks. Teacher-forced h=1 reference over all of 2024 (persistence/climatology MAE): temp 0.719/1.464, temp_min 0.800/1.317, temp_max 1.228/2.039, humidity 3.547/5.492, rain_sum 5.283/5.590, wind_speed 2.930/3.135, cloud_cover 14.391/18.022.
Recursive validation (train-only fit, weekly 2024 origins):

| target | val MAE h1 (teacher-forced, train-only fit, all 2024) | val MAE h1 recursive (weekly issues) | val MAE h7 recursive | persistence h7 (val) | climatology h7 (val) |
|---|---|---|---|---|---|
| temp | 0.685 | 0.745 | 1.313 | 1.722 | 1.481 |
| temp_min | 0.658 | 0.705 | 1.182 | 1.541 | 1.268 |
| temp_max | 1.181 | 1.256 | 1.826 | 2.435 | 2.078 |
| humidity | 3.345 | 3.420 | 5.093 | 6.606 | 5.298 |
| rain_sum | 4.372 | 4.964 | 5.106 | 7.284 | 5.663 |
| wind_speed | 2.578 | 2.707 | 3.023 | 3.947 | 2.969 |
| cloud_cover | 13.786 | 13.456 | 18.148 | 22.148 | 17.816 |


Differences between grid candidates are small (e.g. temp 0.685-0.697), so selection is a weak signal.

## 9. Results (test 2025)

Each cell: MAE / RMSE / R2 / bias.

**temp** (°C) - MAE / RMSE / R2 / bias per horizon

| method | h1 | h2 | h3 | h4 | h5 | h6 | h7 |
|---|---|---|---|---|---|---|---|
| model | 0.67 / 0.96 / 0.94 / 0.04 | 1.01 / 1.45 / 0.87 / 0.16 | 1.18 / 1.70 / 0.82 / 0.32 | 1.27 / 1.83 / 0.80 / 0.47 | 1.33 / 1.91 / 0.78 / 0.58 | 1.35 / 1.95 / 0.77 / 0.65 | 1.37 / 1.96 / 0.76 / 0.68 |
| persistence | 0.79 / 1.15 / 0.92 / 0.00 | 1.23 / 1.77 / 0.81 / 0.00 | 1.49 / 2.13 / 0.72 / 0.01 | 1.64 / 2.33 / 0.67 / 0.00 | 1.70 / 2.41 / 0.65 / 0.00 | 1.73 / 2.44 / 0.64 / -0.00 | 1.72 / 2.41 / 0.64 / -0.01 |
| climatology | 1.25 / 1.75 / 0.81 / 0.24 | 1.25 / 1.75 / 0.81 / 0.25 | 1.25 / 1.74 / 0.82 / 0.25 | 1.25 / 1.75 / 0.81 / 0.25 | 1.25 / 1.75 / 0.81 / 0.25 | 1.25 / 1.75 / 0.81 / 0.24 | 1.26 / 1.76 / 0.81 / 0.24 |
| ma7 | 1.21 / 1.73 / 0.82 / -0.02 | 1.33 / 1.90 / 0.78 / -0.01 | 1.39 / 1.98 / 0.76 / -0.01 | 1.40 / 2.00 / 0.76 / -0.01 | 1.39 / 1.97 / 0.76 / -0.02 | 1.38 / 1.93 / 0.77 / -0.02 | 1.36 / 1.90 / 0.78 / -0.02 |

**temp_min** (°C) - MAE / RMSE / R2 / bias per horizon

| method | h1 | h2 | h3 | h4 | h5 | h6 | h7 |
|---|---|---|---|---|---|---|---|
| model | 0.70 / 1.02 / 0.94 / -0.00 | 1.00 / 1.43 / 0.89 / 0.05 | 1.16 / 1.68 / 0.84 / 0.16 | 1.24 / 1.81 / 0.82 / 0.28 | 1.28 / 1.89 / 0.80 / 0.38 | 1.31 / 1.94 / 0.79 / 0.46 | 1.32 / 1.96 / 0.78 / 0.51 |
| persistence | 0.88 / 1.26 / 0.91 / -0.00 | 1.26 / 1.85 / 0.81 / -0.00 | 1.48 / 2.19 / 0.73 / 0.00 | 1.62 / 2.37 / 0.69 / -0.00 | 1.68 / 2.45 / 0.67 / -0.01 | 1.68 / 2.47 / 0.66 / -0.01 | 1.69 / 2.45 / 0.66 / -0.02 |
| climatology | 1.27 / 1.83 / 0.81 / 0.20 | 1.27 / 1.83 / 0.81 / 0.20 | 1.27 / 1.83 / 0.81 / 0.20 | 1.27 / 1.83 / 0.81 / 0.20 | 1.28 / 1.84 / 0.81 / 0.20 | 1.28 / 1.84 / 0.81 / 0.19 | 1.28 / 1.85 / 0.81 / 0.19 |
| ma7 | 1.21 / 1.76 / 0.83 / -0.02 | 1.32 / 1.93 / 0.79 / -0.02 | 1.38 / 2.01 / 0.78 / -0.02 | 1.39 / 2.03 / 0.77 / -0.02 | 1.39 / 2.01 / 0.77 / -0.03 | 1.37 / 1.99 / 0.78 / -0.03 | 1.36 / 1.96 / 0.78 / -0.04 |

**temp_max** (°C) - MAE / RMSE / R2 / bias per horizon

| method | h1 | h2 | h3 | h4 | h5 | h6 | h7 |
|---|---|---|---|---|---|---|---|
| model | 1.13 / 1.55 / 0.87 / 0.01 | 1.48 / 2.06 / 0.78 / 0.19 | 1.64 / 2.29 / 0.73 / 0.35 | 1.72 / 2.38 / 0.70 / 0.49 | 1.76 / 2.44 / 0.69 / 0.59 | 1.78 / 2.47 / 0.68 / 0.66 | 1.79 / 2.48 / 0.68 / 0.69 |
| persistence | 1.29 / 1.82 / 0.83 / 0.00 | 1.81 / 2.52 / 0.67 / 0.01 | 2.08 / 2.90 / 0.56 / 0.01 | 2.25 / 3.11 / 0.50 / 0.01 | 2.33 / 3.22 / 0.46 / 0.01 | 2.37 / 3.25 / 0.45 / 0.01 | 2.37 / 3.22 / 0.46 / 0.01 |
| climatology | 1.71 / 2.31 / 0.72 / 0.20 | 1.71 / 2.31 / 0.72 / 0.20 | 1.70 / 2.31 / 0.72 / 0.21 | 1.70 / 2.31 / 0.72 / 0.21 | 1.70 / 2.31 / 0.72 / 0.21 | 1.70 / 2.31 / 0.72 / 0.20 | 1.70 / 2.31 / 0.72 / 0.20 |
| ma7 | 1.69 / 2.34 / 0.71 / -0.01 | 1.84 / 2.54 / 0.66 / -0.01 | 1.91 / 2.64 / 0.64 / -0.01 | 1.93 / 2.66 / 0.63 / -0.01 | 1.92 / 2.64 / 0.64 / -0.01 | 1.89 / 2.59 / 0.65 / -0.01 | 1.88 / 2.55 / 0.66 / -0.01 |

**humidity** (%) - MAE / RMSE / R2 / bias per horizon

| method | h1 | h2 | h3 | h4 | h5 | h6 | h7 |
|---|---|---|---|---|---|---|---|
| model | 3.56 / 4.86 / 0.71 / 0.11 | 4.84 / 6.66 / 0.46 / 0.44 | 5.28 / 7.29 / 0.35 / 0.69 | 5.41 / 7.47 / 0.32 / 0.76 | 5.48 / 7.55 / 0.30 / 0.73 | 5.51 / 7.58 / 0.29 / 0.68 | 5.55 / 7.61 / 0.29 / 0.63 |
| persistence | 3.96 / 5.49 / 0.63 / 0.01 | 5.67 / 7.90 / 0.24 / 0.02 | 6.48 / 8.97 / 0.02 / 0.02 | 6.82 / 9.36 / -0.07 / 0.00 | 6.99 / 9.51 / -0.11 / -0.02 | 7.05 / 9.56 / -0.12 / -0.03 | 7.10 / 9.62 / -0.14 / -0.03 |
| climatology | 5.59 / 7.52 / 0.31 / -0.03 | 5.60 / 7.52 / 0.31 / -0.03 | 5.59 / 7.52 / 0.31 / -0.03 | 5.59 / 7.52 / 0.31 / -0.05 | 5.59 / 7.52 / 0.31 / -0.07 | 5.60 / 7.53 / 0.30 / -0.08 | 5.61 / 7.54 / 0.30 / -0.09 |
| ma7 | 5.13 / 6.99 / 0.40 / -0.03 | 5.60 / 7.63 / 0.29 / -0.02 | 5.83 / 7.94 / 0.23 / -0.02 | 5.92 / 8.05 / 0.21 / -0.04 | 5.96 / 8.08 / 0.20 / -0.06 | 5.99 / 8.07 / 0.20 / -0.07 | 6.01 / 8.07 / 0.20 / -0.08 |

**rain_sum** (mm) - MAE / RMSE / R2 / bias per horizon

| method | h1 | h2 | h3 | h4 | h5 | h6 | h7 |
|---|---|---|---|---|---|---|---|
| model | 4.80 / 10.76 / 0.20 / -2.58 | 5.33 / 11.72 / 0.05 / -3.14 | 5.41 / 11.83 / 0.03 / -3.17 | 5.41 / 11.84 / 0.03 / -3.14 | 5.40 / 11.80 / 0.03 / -3.10 | 5.39 / 11.76 / 0.04 / -3.03 | 5.40 / 11.75 / 0.04 / -2.98 |
| persistence | 6.04 / 12.47 / -0.08 / -0.01 | 7.46 / 14.96 / -0.55 / -0.01 | 7.80 / 15.46 / -0.66 / 0.00 | 7.83 / 15.46 / -0.66 / 0.00 | 7.85 / 15.47 / -0.66 / -0.00 | 7.88 / 15.59 / -0.69 / -0.00 | 7.85 / 15.36 / -0.64 / -0.01 |
| climatology | 5.84 / 11.13 / 0.14 / -0.61 | 5.84 / 11.13 / 0.14 / -0.60 | 5.83 / 11.12 / 0.14 / -0.60 | 5.83 / 11.12 / 0.14 / -0.59 | 5.83 / 11.12 / 0.14 / -0.60 | 5.83 / 11.12 / 0.14 / -0.60 | 5.84 / 11.13 / 0.14 / -0.60 |
| ma7 | 6.26 / 11.59 / 0.07 / -0.02 | 6.56 / 12.08 / -0.01 / -0.03 | 6.64 / 12.21 / -0.04 / -0.02 | 6.66 / 12.22 / -0.04 / -0.02 | 6.69 / 12.27 / -0.05 / -0.02 | 6.71 / 12.34 / -0.06 / -0.02 | 6.74 / 12.39 / -0.07 / -0.03 |

**wind_speed** (km/h) - MAE / RMSE / R2 / bias per horizon

| method | h1 | h2 | h3 | h4 | h5 | h6 | h7 |
|---|---|---|---|---|---|---|---|
| model | 2.83 / 3.88 / 0.54 / -0.18 | 3.24 / 4.46 / 0.40 / -0.40 | 3.37 / 4.60 / 0.36 / -0.47 | 3.43 / 4.66 / 0.34 / -0.45 | 3.46 / 4.69 / 0.33 / -0.39 | 3.47 / 4.70 / 0.33 / -0.32 | 3.48 / 4.71 / 0.33 / -0.24 |
| persistence | 3.27 / 4.53 / 0.38 / -0.01 | 4.11 / 5.74 / 0.00 / -0.01 | 4.45 / 6.14 / -0.14 / -0.01 | 4.52 / 6.20 / -0.16 / -0.00 | 4.59 / 6.24 / -0.18 / 0.00 | 4.60 / 6.27 / -0.19 / -0.00 | 4.59 / 6.29 / -0.20 / -0.01 |
| climatology | 3.43 / 4.64 / 0.35 / -0.19 | 3.43 / 4.64 / 0.35 / -0.20 | 3.43 / 4.64 / 0.35 / -0.19 | 3.44 / 4.64 / 0.35 / -0.18 | 3.44 / 4.64 / 0.35 / -0.18 | 3.44 / 4.64 / 0.35 / -0.18 | 3.44 / 4.64 / 0.35 / -0.19 |
| ma7 | 3.41 / 4.65 / 0.35 / -0.02 | 3.62 / 4.94 / 0.26 / -0.02 | 3.71 / 5.06 / 0.23 / -0.02 | 3.74 / 5.10 / 0.21 / -0.01 | 3.75 / 5.11 / 0.21 / -0.01 | 3.72 / 5.10 / 0.21 / -0.01 | 3.72 / 5.10 / 0.21 / -0.02 |

**cloud_cover** (%) - MAE / RMSE / R2 / bias per horizon

| method | h1 | h2 | h3 | h4 | h5 | h6 | h7 |
|---|---|---|---|---|---|---|---|
| model | 13.81 / 18.16 / 0.46 / -1.39 | 17.22 / 21.50 / 0.24 / -3.51 | 18.46 / 22.67 / 0.15 / -5.06 | 18.98 / 23.14 / 0.11 / -6.01 | 19.10 / 23.21 / 0.10 / -6.51 | 19.14 / 23.22 / 0.10 / -6.74 | 19.15 / 23.24 / 0.09 / -6.83 |
| persistence | 14.46 / 20.78 / 0.29 / -0.02 | 18.96 / 26.77 / -0.18 / -0.03 | 20.86 / 29.26 / -0.41 / -0.03 | 21.83 / 30.40 / -0.53 / -0.06 | 22.05 / 30.54 / -0.55 / -0.12 | 22.07 / 30.23 / -0.53 / -0.20 | 21.76 / 29.98 / -0.51 / -0.25 |
| climatology | 18.12 / 22.39 / 0.18 / -3.50 | 18.10 / 22.36 / 0.18 / -3.51 | 18.07 / 22.34 / 0.18 / -3.50 | 18.07 / 22.33 / 0.18 / -3.53 | 18.04 / 22.29 / 0.17 / -3.58 | 17.99 / 22.21 / 0.17 / -3.65 | 17.97 / 22.19 / 0.17 / -3.71 |
| ma7 | 16.78 / 22.40 / 0.18 / -0.09 | 17.90 / 23.79 / 0.07 / -0.10 | 18.33 / 24.31 / 0.03 / -0.10 | 18.45 / 24.42 / 0.01 / -0.13 | 18.39 / 24.32 / 0.02 / -0.19 | 18.28 / 24.23 / 0.01 / -0.27 | 18.36 / 24.39 / -0.00 / -0.32 |


### Horizon comparison

See `figures/mae_by_horizon.png`. Model MAE grows fastest between h1 and h3 and flattens afterwards; for several targets it ends
above climatology at h7 (see the summary table). This is the cost of recursively feeding the model its own predictions combined with
climatology being a strong long-range baseline. A direct multi-horizon model or blending towards climatology at long horizons would
likely help; not tried here.

## 10. Error analysis

![MAE by horizon](figures/mae_by_horizon.png)
![Actual vs predicted](figures/actual_vs_predicted.png)
![Residuals h1](figures/residuals_h1.png)
![MAE by zone h3](figures/mae_by_zone_h3.png)
![Feature importance](figures/feature_importance.png)

### By climate zone (h=3; model MAE vs best-baseline MAE)

| target (h=3) | central_highlands | north_central | northeast | northwest | red_river_delta | south_central_coast | southern |
|---|---|---|---|---|---|---|---|
| temp | 0.94 vs 0.86 | 1.53 vs 1.70 | 1.67 vs 1.75 | 1.61 vs 1.64 | 1.68 vs 1.80 | 0.94 vs 1.06 | 0.60 vs 0.63 |
| temp_min | 0.92 vs 0.96 | 1.41 vs 1.63 | 1.71 vs 1.85 | 1.37 vs 1.50 | 1.71 vs 1.86 | 0.95 vs 1.06 | 0.62 vs 0.66 |
| temp_max | 1.42 vs 1.41 | 2.14 vs 2.31 | 2.12 vs 2.18 | 2.28 vs 2.26 | 2.08 vs 2.17 | 1.43 vs 1.56 | 0.95 vs 0.99 |
| humidity | 3.96 vs 4.02 | 6.05 vs 6.63 | 7.19 vs 7.38 | 6.24 vs 6.63 | 6.50 vs 6.95 | 4.77 vs 5.19 | 3.74 vs 3.95 |
| rain_sum | 4.04 vs 4.27 | 8.03 vs 8.69 | 5.36 vs 5.98 | 5.33 vs 5.92 | 5.91 vs 6.43 | 5.75 vs 6.24 | 4.57 vs 4.76 |
| wind_speed | 4.41 vs 4.47 | 4.03 vs 4.12 | 3.13 vs 3.14 | 2.39 vs 2.40 | 3.21 vs 3.27 | 3.98 vs 4.11 | 3.13 vs 3.22 |
| cloud_cover | 14.75 vs 14.12 | 20.01 vs 18.74 | 22.72 vs 22.56 | 21.21 vs 21.30 | 22.33 vs 21.59 | 17.51 vs 17.27 | 14.40 vs 13.74 |


### By season (model MAE vs best-baseline MAE)

| target (h=1) | DJF | MAM | JJA | SON |
|---|---|---|---|---|
| temp | 0.70 vs 0.86 | 0.74 vs 0.90 | 0.62 vs 0.68 | 0.62 vs 0.73 |
| temp_min | 0.93 vs 1.20 | 0.76 vs 0.96 | 0.52 vs 0.63 | 0.62 vs 0.74 |
| temp_max | 1.13 vs 1.26 | 1.24 vs 1.44 | 1.06 vs 1.21 | 1.09 vs 1.25 |
| humidity | 4.26 vs 4.89 | 3.51 vs 3.82 | 3.06 vs 3.34 | 3.48 vs 3.86 |
| rain_sum | 1.76 vs 2.44 | 3.34 vs 4.24 | 6.96 vs 7.86 | 6.89 vs 8.47 |
| wind_speed | 2.81 vs 3.38 | 2.56 vs 3.00 | 2.85 vs 3.18 | 3.10 vs 3.54 |
| cloud_cover | 16.34 vs 17.20 | 15.27 vs 16.47 | 10.25 vs 10.42 | 13.58 vs 13.96 |

| target (h=7) | DJF | MAM | JJA | SON |
|---|---|---|---|---|
| temp | 1.53 vs 1.33 | 1.64 vs 1.56 | 1.12 vs 1.06 | 1.19 vs 1.07 |
| temp_min | 1.75 vs 1.65 | 1.59 vs 1.56 | 0.87 vs 0.85 | 1.10 vs 1.11 |
| temp_max | 1.80 vs 1.68 | 2.10 vs 2.04 | 1.60 vs 1.54 | 1.65 vs 1.55 |
| humidity | 6.45 vs 6.63 | 5.73 vs 5.75 | 4.77 vs 4.77 | 5.30 vs 5.34 |
| rain_sum | 2.01 vs 2.45 | 3.71 vs 4.24 | 7.70 vs 7.86 | 7.93 vs 8.47 |
| wind_speed | 3.51 vs 3.45 | 3.15 vs 3.09 | 3.60 vs 3.57 | 3.66 vs 3.66 |
| cloud_cover | 20.96 vs 20.29 | 20.10 vs 19.11 | 15.39 vs 12.92 | 20.33 vs 18.07 |


### Rainfall (wet day = rain_sum >= 1 mm; about 58% of samples)

The rain model uses a log1p target, which predicts a conditional central value: negative bias (h1 bias -2.58 mm) and
strong under-prediction of heavy rain. Wet-day detection means predicted >= 1 mm.

| h | method | MAE wet days | MAE dry days | precision | recall | F1 |
|---|---|---|---|---|---|---|
| 1 | model | 7.48 | 1.12 | 0.790 | 0.893 | 0.838 |
| 1 | persistence | 9.21 | 1.71 | 0.809 | 0.808 | 0.808 |
| 1 | climatology | 7.65 | 3.36 | 0.620 | 0.966 | 0.755 |
| 1 | ma7 | 8.27 | 3.50 | 0.681 | 0.898 | 0.775 |
| 3 | model | 8.26 | 1.50 | 0.737 | 0.864 | 0.795 |
| 3 | persistence | 10.62 | 3.94 | 0.719 | 0.718 | 0.719 |
| 3 | climatology | 7.64 | 3.36 | 0.620 | 0.966 | 0.756 |
| 3 | ma7 | 8.60 | 3.97 | 0.667 | 0.880 | 0.759 |
| 7 | model | 8.17 | 1.60 | 0.730 | 0.858 | 0.789 |
| 7 | persistence | 10.49 | 4.20 | 0.716 | 0.713 | 0.715 |
| 7 | climatology | 7.63 | 3.37 | 0.623 | 0.965 | 0.757 |
| 7 | ma7 | 8.66 | 4.08 | 0.676 | 0.889 | 0.768 |


### Extremes (MAE / bias)

| subset | threshold | h | model MAE/bias | persistence | climatology | ma7 | n |
|---|---|---|---|---|---|---|---|
| rain_top5pct | 26.700003 | 1 | 34.72 / -34.55 | 28.57 / -22.21 | 35.07 / -35.07 | 31.95 / -31.48 | 1136 |
| rain_top5pct | 26.700003 | 3 | 39.64 / -39.64 | 35.89 / -33.79 | 35.04 / -35.04 | 33.57 / -33.04 | 1134 |
| rain_top5pct | 26.700003 | 7 | 39.17 / -39.17 | 35.48 / -32.24 | 35.04 / -35.04 | 33.86 / -33.56 | 1134 |
| temp_max_ge_35 | 35.0 | 1 | 1.35 / -1.26 | 1.10 / -0.78 | 2.93 / -2.91 | 2.47 / -2.27 | 977 |
| temp_max_ge_35 | 35.0 | 3 | 2.51 / -2.45 | 2.41 / -2.09 | 2.93 / -2.91 | 3.07 / -2.86 | 977 |
| temp_max_ge_35 | 35.0 | 7 | 2.53 / -2.46 | 3.58 / -3.24 | 2.93 / -2.91 | 3.30 / -3.14 | 977 |

Heavy-rain days (top 5% of test days) and very hot days (temp_max >= 35) are systematically under-predicted by all methods; at h1
persistence beats the model on both subsets. Do not use these models for extreme-event warnings.

## 11. Size and latency

| file | MB |
|---|---|
| climatology.joblib | 1.233 |
| manifest.json | 0.010 |
| model_cloud_cover.joblib | 0.531 |
| model_humidity.joblib | 0.529 |
| model_rain_sum.joblib | 0.533 |
| model_temp.joblib | 0.529 |
| model_temp_max.joblib | 0.530 |
| model_temp_min.joblib | 0.006 |
| model_wind_speed.joblib | 0.526 |
| **total** | **4.43** |

Single location, 7-day recursive forecast (in-process, bundle loaded, 15 runs): median 1440 ms
(min 1225, max 2056). Peak working set of a fresh Python process that imports the stack,
loads the bundle and makes one forecast: 239 MB. Measured on a 12-core Windows laptop.
temp_min selected Ridge, hence its tiny file.

### Serving fast path and container benchmark

sklearn's per-call overhead dominated serving (one 7-day forecast = 49 single-row `predict` calls). The API therefore uses
`weather_ml.fastpredict.compile_model`, which evaluates the same fitted trees / linear coefficients with plain numpy, and
`build_features` / `recursive_forecast` work on numpy arrays. Both are checked against the original implementation:
`tests/test_fastpredict.py` asserts equality with sklearn (|diff| < 1e-9; observed max 2e-13 on the released bundle), and the
optimised `recursive_forecast` reproduced the previous output for all 63 locations on 3 issue dates (|diff| < 1e-9).
The evaluation numbers above were produced with the sklearn path and remain valid.

CPU time of one single-location 7-day forecast on the laptop: 1440 ms wall (sklearn, before) -> 241 ms CPU (fast path).

Docker image (`python:3.13-slim`, inference dependencies only), run with `docker run --memory=512m --cpus=0.1`
on the same laptop (Docker Desktop / WSL2), measured 2026-11-28:

| measurement | value |
|---|---|
| image size | 683 MB |
| `/health` responds after container start | 57 s |
| `/ready` (imports + data + bundle loaded) | 130-135 s |
| memory idle / after a 6-request burst | 155 MiB / 163-173 MiB (limit 512 MiB) |
| 7-day forecast, warm (backtest / live) | 2.0-2.2 s (first request after start: 12.9 s) |
| live forecast incl. uncached Open-Meteo fetch | 4.9-5.1 s |
| advisory (rule-based fallback, no LLM key) | 2.2 s |
| 6 concurrent 3-day requests | all 200, 11.8 s total (2 run at a time, the rest queue) |

Startup is dominated by importing pandas / scikit-learn / FastAPI at 0.1 CPU (about 114 of 130 s), not by model loading.
The API opens its port first and loads in the background, so `/health` answers early and `/ready` reports progress.
On a real Render Free instance add container wake-up time after idling; these numbers are an approximation of that
environment, not a measurement of it.

## 12. Limitations

- Open-Meteo archive values for the most recent days are preliminary / model-based, and live serving fetches recent history from the
  same API: "observed" is a reanalysis product, not station data.
- Packaged data ends 2026-01-01; deployed models were trained through 2024-12-31 and not retrained on 2025.
- Point forecasts only; no uncertainty quantification.
- Horizon capped at 7 days; skill beyond day 2-3 is limited and often not better than climatology.
- One test year (2025); other climate regimes and typhoon seasons are not covered. 63 locations are strongly correlated, so the
  effective sample size is smaller than the row count.
- No numerical-weather-prediction input: fronts, typhoons and heavy rain cannot be anticipated.
- weather_code classification is not implemented (not in the data).

## 13. Final selection rationale

Global tree/linear models, one per target, chosen on validation MAE at h1. Gains over baselines are real but modest at h1 and vanish
by h7 for most targets. Recommended use: trust days 1-2 for temperature/humidity, treat days 3-7 as near-climatology guidance,
treat rainfall amounts as indicative only.

## 14. Reproduction

```
pip install -r model_build/requirements-train.txt
python -m pytest tests
python model_build/train.py --out models/v1        # about 48 min; writes models/v1 and docs/figures
python model_build/train.py --out <dir> --quick    # smoke test (figures go to <dir>/figures)
```
