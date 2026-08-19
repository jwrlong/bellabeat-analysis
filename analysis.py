"""Bellabeat Case Study 2 — reproducible Fitbit usage analysis.

Run from the repo root:

    python3 analysis.py

Writes cleaned tables to data/processed/ and charts to reports/figures/.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
FIGS = ROOT / "reports" / "figures"

PROCESSED.mkdir(parents=True, exist_ok=True)
FIGS.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="talk")
plt.rcParams["figure.figsize"] = (10, 5)
plt.rcParams["savefig.dpi"] = 150
plt.rcParams["savefig.bbox"] = "tight"


def load_raw() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame | None]:
    activity = pd.read_csv(RAW / "dailyActivity_merged.csv")
    sleep = pd.read_csv(RAW / "sleepDay_merged.csv")
    weight = pd.read_csv(RAW / "weightLogInfo_merged.csv")
    hourly_path = RAW / "hourlySteps_merged.csv"
    hourly = pd.read_csv(hourly_path) if hourly_path.exists() else None
    return activity, sleep, weight, hourly


def clean_activity(activity: pd.DataFrame) -> pd.DataFrame:
    df = activity.copy()
    df.columns = [c.strip() for c in df.columns]
    df["ActivityDate"] = pd.to_datetime(df["ActivityDate"], format="%m/%d/%Y")
    df["weekday"] = df["ActivityDate"].dt.day_name()
    df["weekday_num"] = df["ActivityDate"].dt.weekday
    n_zero = int((df["TotalSteps"] == 0).sum())
    # Zero-step days are treated as non-wear / tracker-off, not true sedentary days.
    df = df.loc[df["TotalSteps"] > 0].copy()
    df["sedentary_hours"] = df["SedentaryMinutes"] / 60
    df["active_minutes"] = (
        df["VeryActiveMinutes"] + df["FairlyActiveMinutes"] + df["LightlyActiveMinutes"]
    )
    print(f"Activity: dropped {n_zero} zero-step (non-wear) days; {len(df)} days remain.")
    return df


def clean_sleep(sleep: pd.DataFrame) -> pd.DataFrame:
    df = sleep.copy()
    n_dups = int(df.duplicated().sum())
    df = df.drop_duplicates()
    df["SleepDay"] = pd.to_datetime(df["SleepDay"], format="%m/%d/%Y %I:%M:%S %p")
    df["sleep_date"] = df["SleepDay"].dt.normalize()
    df["weekday"] = df["sleep_date"].dt.day_name()
    df["weekday_num"] = df["sleep_date"].dt.weekday
    df["sleep_hours"] = df["TotalMinutesAsleep"] / 60
    df["time_in_bed_hours"] = df["TotalTimeInBed"] / 60
    df["sleep_efficiency"] = np.where(
        df["TotalTimeInBed"] > 0,
        df["TotalMinutesAsleep"] / df["TotalTimeInBed"],
        np.nan,
    )
    print(f"Sleep: dropped {n_dups} duplicate rows; {len(df)} nights remain.")
    return df


def clean_weight(weight: pd.DataFrame) -> pd.DataFrame:
    df = weight.copy()
    df["Date"] = pd.to_datetime(df["Date"], format="%m/%d/%Y %I:%M:%S %p")
    return df


def clean_hourly(hourly: pd.DataFrame) -> pd.DataFrame:
    df = hourly.copy()
    df["ActivityHour"] = pd.to_datetime(df["ActivityHour"], format="%m/%d/%Y %I:%M:%S %p")
    df["hour"] = df["ActivityHour"].dt.hour
    return df


def save_fig(name: str) -> None:
    path = FIGS / name
    plt.savefig(path)
    plt.close()
    print(f"Wrote {path.relative_to(ROOT)}")


def main() -> None:
    activity_raw, sleep_raw, weight_raw, hourly_raw = load_raw()

    print("\n=== PREPARE ===")
    print(f"Activity rows={len(activity_raw):,} users={activity_raw['Id'].nunique()}")
    print(f"Sleep    rows={len(sleep_raw):,} users={sleep_raw['Id'].nunique()}")
    print(f"Weight   rows={len(weight_raw):,} users={weight_raw['Id'].nunique()}")
    if hourly_raw is not None:
        print(f"Hourly   rows={len(hourly_raw):,} users={hourly_raw['Id'].nunique()}")
    else:
        print("Hourly steps file not present — skipping time-of-day chart.")

    print("\n=== PROCESS ===")
    activity = clean_activity(activity_raw)
    sleep = clean_sleep(sleep_raw)
    weight = clean_weight(weight_raw)
    hourly = clean_hourly(hourly_raw) if hourly_raw is not None else None

    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    print("\n=== ANALYZE ===")
    avg_steps = activity["TotalSteps"].mean()
    avg_cal = activity["Calories"].mean()
    avg_sleep = sleep["sleep_hours"].mean()
    avg_sed = activity["sedentary_hours"].mean()
    avg_very = activity["VeryActiveMinutes"].mean()
    avg_fair = activity["FairlyActiveMinutes"].mean()
    avg_light = activity["LightlyActiveMinutes"].mean()
    r_steps_cal = activity["TotalSteps"].corr(activity["Calories"])

    print(f"Avg daily steps:          {avg_steps:,.0f}")
    print(f"Avg daily calories:       {avg_cal:,.0f}")
    print(f"Avg sleep (hours):        {avg_sleep:.2f}")
    print(f"Avg sedentary (hours):    {avg_sed:.1f}")
    print(f"Avg very active minutes:  {avg_very:.1f}")
    print(f"Avg fairly active min:    {avg_fair:.1f}")
    print(f"Avg lightly active min:   {avg_light:.1f}")
    print(f"Steps–calories r:         {r_steps_cal:.2f}")
    print(f"Weight loggers:           {weight['Id'].nunique()} of {activity['Id'].nunique()} activity users")

    activity.to_csv(PROCESSED / "daily_activity_clean.csv", index=False)
    sleep.to_csv(PROCESSED / "sleep_day_clean.csv", index=False)
    weight.to_csv(PROCESSED / "weight_log_clean.csv", index=False)

    merged = activity.merge(
        sleep,
        left_on=["Id", "ActivityDate"],
        right_on=["Id", "sleep_date"],
        how="inner",
        suffixes=("", "_sleep"),
    )
    merged.to_csv(PROCESSED / "activity_sleep_merged.csv", index=False)
    print(f"Merged activity+sleep days: {len(merged):,} across {merged['Id'].nunique()} users")

    # 1. Activity intensity mix
    intensity = pd.Series(
        {
            "Sedentary": activity["SedentaryMinutes"].mean(),
            "Lightly active": activity["LightlyActiveMinutes"].mean(),
            "Fairly active": activity["FairlyActiveMinutes"].mean(),
            "Very active": activity["VeryActiveMinutes"].mean(),
        }
    )
    fig, ax = plt.subplots(figsize=(10, 5.2))
    colors = ["#6b7280", "#93c5fd", "#fbbf24", "#f97316"]
    # Labels go in the legend — Fairly/Very active slices are too thin for on-pie text.
    wedges, _ = ax.pie(
        intensity,
        colors=colors,
        startangle=90,
        explode=(0.0, 0.02, 0.10, 0.14),
        wedgeprops=dict(width=0.55, edgecolor="white", linewidth=2),
    )
    total_min = intensity.sum()
    legend_labels = [
        f"{name}  —  {val:.0f} min ({val / total_min * 100:.1f}%)"
        for name, val in intensity.items()
    ]
    ax.legend(
        wedges,
        legend_labels,
        loc="center left",
        bbox_to_anchor=(1.02, 0.5),
        frameon=False,
        title="Average Day",
    )
    ax.set_title("Average Daily Minutes by Activity Intensity")
    ax.set_aspect("equal")
    save_fig("01_activity_intensity.png")

    # 2. Steps by weekday vs CDC 10,000
    steps_by_day = (
        activity.groupby("weekday", observed=True)["TotalSteps"].mean().reindex(weekday_order)
    )
    fig, ax = plt.subplots()
    sns.barplot(x=steps_by_day.index, y=steps_by_day.values, color="#2563eb", ax=ax)
    ax.axhline(10000, color="#b45309", linestyle="--", label="CDC 10,000-Step Guideline")
    ax.set_ylabel("Average Steps")
    ax.set_xlabel("Weekday")
    ax.set_title("Average Daily Steps by Weekday")
    ax.legend()
    plt.xticks(rotation=20)
    save_fig("02_steps_by_weekday.png")

    # 3. Sleep by weekday
    sleep_by_day = (
        sleep.groupby("weekday", observed=True)["sleep_hours"].mean().reindex(weekday_order)
    )
    fig, ax = plt.subplots(figsize=(10, 5.2))
    sns.barplot(x=sleep_by_day.index, y=sleep_by_day.values, color="#7c3aed", ax=ax)
    ax.axhline(7, color="#15803d", linestyle="--", linewidth=1.4, label="7-Hour Minimum", zorder=1)
    for i, value in enumerate(sleep_by_day.values):
        # Keep labels above the 7-hour line so decimals are not crossed out.
        ax.text(
            i,
            max(value, 7.0) + 0.12,
            f"{value:.1f}",
            ha="center",
            va="bottom",
            fontsize=10,
            zorder=5,
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none"),
        )
    ax.set_ylabel("Average Sleep (Hours)")
    ax.set_xlabel("Weekday")
    ax.set_title("Average Sleep Duration by Weekday")
    ax.set_ylim(0, max(sleep_by_day.max() * 1.22, 8.6))
    ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False)
    plt.xticks(rotation=20)
    save_fig("03_sleep_by_weekday.png")

    # 4. Steps vs calories
    fig, ax = plt.subplots()
    sns.scatterplot(
        data=activity.sample(min(len(activity), 500), random_state=42),
        x="TotalSteps",
        y="Calories",
        alpha=0.45,
        ax=ax,
    )
    sns.regplot(
        data=activity,
        x="TotalSteps",
        y="Calories",
        scatter=False,
        color="#b45309",
        ax=ax,
    )
    ax.set_xlabel("Total Steps")
    ax.set_ylabel("Calories")
    ax.set_title(f"Daily Steps vs. Calories Burned (r = {r_steps_cal:.2f})")
    save_fig("04_steps_vs_calories.png")

    # 5. User-level step segments
    user_steps = activity.groupby("Id")["TotalSteps"].mean()
    bins = [0, 5000, 7500, 10000, np.inf]
    labels = ["Sedentary\n(<5k)", "Lightly active\n(5–7.5k)", "Fairly active\n(7.5–10k)", "Very active\n(10k+)"]
    segments = pd.cut(user_steps, bins=bins, labels=labels, right=False)
    counts = segments.value_counts().reindex(labels)
    fig, ax = plt.subplots()
    sns.barplot(x=counts.index.astype(str), y=counts.values, color="#0f766e", ax=ax)
    ax.set_ylabel("Number of Users")
    ax.set_xlabel("Step Segment")
    ax.set_title("Users by Average Daily Step Segment")
    save_fig("05_user_step_segments.png")

    # 6. Hourly steps if available
    if hourly is not None:
        hourly_avg = hourly.groupby("hour")["StepTotal"].mean()
        fig, ax = plt.subplots()
        sns.barplot(x=hourly_avg.index, y=hourly_avg.values, color="#2563eb", ax=ax)
        ax.set_xlabel("Hour of Day")
        ax.set_ylabel("Average Steps")
        ax.set_title("Average Steps by Hour of Day")
        save_fig("06_hourly_steps.png")

    print("\nDone. Open notebooks/bellabeat_case_study.ipynb to walk through the full case study.")


if __name__ == "__main__":
    main()
