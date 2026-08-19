# Data

FitBit Fitness Tracker Data (Möbius · Kaggle · [CC0 Public Domain](https://www.kaggle.com/datasets/arashnic/fitbit)).

Thirty-three Fitbit users consented to share personal tracker data collected via Amazon Mechanical Turk, 12 April – 12 May 2016.

## Layout

- `raw/` — original CSVs. Do not edit these.
- `processed/` — cleaned tables written by `analysis.py` / the notebook.

## Files in this repo

| File | Used for |
|---|---|
| `dailyActivity_merged.csv` | Daily steps, distance, calories, active and sedentary minutes |
| `sleepDay_merged.csv` | Sleep duration and time in bed |
| `weightLogInfo_merged.csv` | Manual weight / BMI logging (engagement, not outcomes) |

The assignment’s Python starter uses activity + sleep. Weight is included to measure how few people log data by hand.

## Optional extra file

`hourlySteps_merged.csv` is in the full Kaggle zip and supports time-of-day charts. Place it in `raw/` if you download it; the analysis will pick it up automatically.
