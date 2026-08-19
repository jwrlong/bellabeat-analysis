# Bellabeat Smart Device Analysis

Google Data Analytics Capstone · Case Study 2

Analyze Fitbit smart-device usage to find activity, sleep, and engagement trends, then apply those insights to the **Bellabeat Time** wellness watch.

This is a **Python data analysis project**. Open the notebook in Cursor and run the cells. Charts are also written to `reports/figures/` if you run `python3 analysis.py`.

| | |
|---|---|
| **Analysis notebook** | [`notebooks/bellabeat_case_study.ipynb`](notebooks/bellabeat_case_study.ipynb) |
| **Runnable script** | [`analysis.py`](analysis.py) |
| **Assignment PDF** | [`docs/case-study-2-bellabeat-assignment.pdf`](docs/case-study-2-bellabeat-assignment.pdf) |
| **Data** | [`data/raw/`](data/raw/) |

---

## How to work in this repo

1. Open `notebooks/bellabeat_case_study.ipynb`.
2. Select the Python 3 kernel (the Jupyter and Python extensions should prompt you).
3. Run all cells. They load CSVs from `data/raw/`, clean them, and plot results.
4. Click any `.csv` in the explorer to inspect tables. Click the PDF in `docs/` to read the original case study.

```bash
python3 -m pip install -r requirements.txt
python3 analysis.py
```

---

## Data source

[FitBit Fitness Tracker Data](https://www.kaggle.com/datasets/arashnic/fitbit) (Möbius · Kaggle · CC0 Public Domain)

- 33 Fitbit users with daily activity (the Kaggle listing says 30; the file contains 33 IDs)
- 12 April – 12 May 2016
- Files used: `dailyActivity_merged.csv`, `sleepDay_merged.csv`, `weightLogInfo_merged.csv`

## Results from this run

After dropping 77 zero-step (non-wear) days and 3 duplicate sleep rows:

| Metric | Value |
|---|---|
| Average daily steps | **8,319** (still below 10,000) |
| Average daily calories | 2,361 |
| Average sleep | **6.99 hours** |
| Average sedentary time | **15.9 hours / day** |
| Steps–calories correlation | r = 0.56 |
| Weight logging | 8 of 33 activity users |

Including the zero-step days (a common shortcut in other writeups) pulls mean steps down to about 7,638.

### ROCCC assessment

| Criterion | Rating | Notes |
|---|---|---|
| Reliable | Low | Small sample; not Bellabeat’s female-focused audience |
| Original | Low | Mechanical Turk third-party data, not from Fitbit or Bellabeat |
| Comprehensive | Medium | Steps, sleep, calories; no demographics |
| Current | Low | 2016 data; wearable habits have changed |
| Cited | High | CC0 public domain with documented methodology |

---

## Project layout

```
bellabeat-analysis/
├── analysis.py                         # Full pipeline: clean → analyze → charts
├── notebooks/bellabeat_case_study.ipynb
├── data/raw/                           # Original CSVs (do not edit)
├── data/processed/                     # Cleaned tables (written by the analysis)
├── reports/figures/                    # Charts
├── docs/case-study-2-bellabeat-assignment.pdf
└── requirements.txt
```
