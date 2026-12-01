# analysis.py - Part 3: analysis and charts for My Daily Steps
#
# Run load.py first (it builds steps.db), then:
#     python analysis.py
# This prints the answers to my three questions and draws every chart.
# main.py uses the same functions in its menu.

import os
import sqlite3

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_data() -> pd.DataFrame:
    """Read the steps table from the database into a DataFrame."""
    conn = sqlite3.connect("steps.db")
    df = pd.read_sql("SELECT * FROM steps", conn)
    conn.close()

    # The database stores the date as text, so turn it into a real date
    df["date"] = pd.to_datetime(df["date"])
    # Add the day of the week, e.g. "Monday"
    df["day"] = df["date"].dt.day_name()
    return df


# ---------------- Analysis ----------------

def summary(df: pd.DataFrame) -> None:
    """Print basic facts about the data."""
    print(f"Days recorded: {len(df)}")
    print(f"First day: {df['date'].min().date()}   Last day: {df['date'].max().date()}")
    print(df[["steps", "minutes_outside", "energy"]].describe().round(1))


def college_vs_off(df: pd.DataFrame) -> None:
    """Q1: Do I walk more on college days than on days off?"""
    print("Q1: Average steps (y = college day, n = day off)")
    print(df.groupby("college_day")["steps"].mean().round())
    print("\nNumber of days in each group")
    print(df["college_day"].value_counts())


def energy_vs_steps(df: pd.DataFrame) -> None:
    """Q2: Am I more energetic on days when I walk more?"""
    print("Q2: Average steps at each energy level")
    print(df.groupby("energy")["steps"].mean().round())

    # Correlation goes from -1 to +1.
    # Near +1: more steps = more energy. Near 0: no link. Near -1: more steps = less energy.
    r = df["steps"].corr(df["energy"])
    print(f"\nCorrelation between steps and energy: {r:.2f}")


def weather_effect(df: pd.DataFrame) -> None:
    """Q3: Does the weather change how much I walk or how long I'm outside?"""
    print("Q3: Average steps and minutes outside for each weather type")
    print(df.groupby("weather")[["steps", "minutes_outside"]].mean().round())
    print("\nNumber of days of each weather")
    print(df["weather"].value_counts())


def day_of_week(df: pd.DataFrame) -> None:
    """Average steps for each day of the week."""
    print("Average steps by day of the week")
    # reindex puts the days in order Monday to Sunday instead of A-Z
    print(df.groupby("day")["steps"].mean().reindex(DAYS).round())


def transport(df: pd.DataFrame) -> None:
    """How often I used each transport, and my average steps."""
    print("Days for each type of transport")
    print(df["transport"].value_counts())
    print("\nAverage steps for each type of transport")
    print(df.groupby("transport")["steps"].mean().round())


def best_and_worst(df: pd.DataFrame) -> None:
    """Show my 3 best and 3 worst days."""
    ordered = df.sort_values("steps", ascending=False)
    columns = ["date", "day", "steps", "college_day", "weather"]
    print("Best days")
    print(ordered[columns].head(3).to_string(index=False))
    print("\nWorst days")
    print(ordered[columns].tail(3).to_string(index=False))


# ---------------- Charts ----------------

def save_chart(name: str) -> None:
    """Save the chart as charts/<name>.png, show it, then clear it."""
    os.makedirs("charts", exist_ok=True)
    plt.tight_layout()
    plt.savefig(f"charts/{name}.png")
    plt.show()
    plt.close()   # start the next chart on a clean page


def chart_steps_over_time(df: pd.DataFrame) -> None:
    """Line chart of my steps each day, with a trend line."""
    plt.figure(figsize=(9, 5))
    plt.plot(df["date"], df["steps"], marker="o", label="Steps")

    # Trend line: np.polyfit finds the straight line that fits the points best.
    # x is the number of days since the first day (0, 1, 2 ...)
    x = (df["date"] - df["date"].min()).dt.days
    slope, start = np.polyfit(x, df["steps"], 1)
    plt.plot(df["date"], slope * x + start, linestyle="--",
             label=f"Trend ({slope:.0f} steps per day)")

    plt.title("My daily steps over time")
    plt.xlabel("Date")
    plt.ylabel("Steps")
    plt.xticks(rotation=45)
    plt.legend()
    save_chart("steps_over_time")


def chart_college_vs_off(df: pd.DataFrame) -> None:
    """Bar chart for Q1."""
    avg = df.groupby("college_day")["steps"].mean()
    plt.bar(avg.index, avg.values)
    plt.title("Q1: Average steps - college days (y) vs days off (n)")
    plt.xlabel("College day")
    plt.ylabel("Average steps")
    save_chart("college_vs_off")


def chart_energy_vs_steps(df: pd.DataFrame) -> None:
    """Scatter chart for Q2: one dot per day."""
    plt.scatter(df["steps"], df["energy"])
    plt.title("Q2: Steps vs energy")
    plt.xlabel("Steps")
    plt.ylabel("Energy (1 = exhausted, 5 = full)")
    plt.yticks([1, 2, 3, 4, 5])
    save_chart("energy_vs_steps")


def chart_steps_by_weather(df: pd.DataFrame) -> None:
    """Bar chart for Q3."""
    avg = df.groupby("weather")["steps"].mean()
    plt.bar(avg.index, avg.values)
    plt.title("Q3: Average steps by weather")
    plt.xlabel("Weather")
    plt.ylabel("Average steps")
    save_chart("steps_by_weather")


def chart_outside_vs_steps(df: pd.DataFrame) -> None:
    """Scatter chart: does more time outside mean more steps?"""
    plt.scatter(df["minutes_outside"], df["steps"])
    plt.title("Minutes outside vs steps")
    plt.xlabel("Minutes outside")
    plt.ylabel("Steps")
    save_chart("outside_vs_steps")


def chart_steps_histogram(df: pd.DataFrame) -> None:
    """Histogram: how many days had each amount of steps."""
    plt.hist(df["steps"], bins=8, edgecolor="black")
    plt.title("How my daily steps are spread out")
    plt.xlabel("Steps")
    plt.ylabel("Number of days")
    save_chart("steps_histogram")


def chart_day_of_week(df: pd.DataFrame) -> None:
    """Bar chart of average steps for each day of the week."""
    avg = df.groupby("day")["steps"].mean().reindex(DAYS)
    plt.bar(avg.index, avg.values)
    plt.title("Average steps by day of the week")
    plt.xlabel("Day")
    plt.ylabel("Average steps")
    plt.xticks(rotation=45)
    save_chart("day_of_week")


# This part only runs when you type "python analysis.py",
# not when main.py imports this file.
if __name__ == "__main__":
    df = load_data()
    summary(df)
    print()
    college_vs_off(df)
    print()
    energy_vs_steps(df)
    print()
    weather_effect(df)
    print()
    day_of_week(df)
    print()
    transport(df)
    print()
    best_and_worst(df)

    chart_steps_over_time(df)
    chart_college_vs_off(df)
    chart_energy_vs_steps(df)
    chart_steps_by_weather(df)
    chart_outside_vs_steps(df)
    chart_steps_histogram(df)
    chart_day_of_week(df)
