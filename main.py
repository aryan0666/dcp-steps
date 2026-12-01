# main.py - Part 4: a menu to explore My Daily Steps
#
# Run it with:
#     python main.py
# Typing letters or a wrong number never crashes it - it just asks again.

import sqlite3
from datetime import date, datetime

import pandas as pd

import analysis
import load


# ---------------- Asking for input safely ----------------

def get_number(prompt: str, low: int, high: int) -> int:
    """Keep asking until the user types a whole number from low to high."""
    while True:
        try:
            number = int(input(prompt))
        except ValueError:          # e.g. "abc" or "3.5"
            print("Please type a whole number.")
            continue
        if low <= number <= high:
            return number
        print(f"Please type a number from {low} to {high}.")


def get_word(prompt: str, allowed: list) -> str:
    """Keep asking until the user types one of the allowed words."""
    while True:
        word = input(prompt).strip().lower()
        if word in allowed:
            return word
        print("Please type one of:", ", ".join(allowed))


def get_date(prompt: str) -> str:
    """Ask for a date. Pressing Enter gives today's date."""
    while True:
        text = input(prompt).strip()
        if text == "":
            return date.today().isoformat()
        try:
            datetime.strptime(text, "%Y-%m-%d")   # fails if not a real date
            return text
        except ValueError:
            print("Please type a date like 2026-12-01.")


def get_time(prompt: str) -> str:
    """Ask for a time like 21:30."""
    while True:
        text = input(prompt).strip()
        try:
            datetime.strptime(text, "%H:%M")      # fails if not a real time
            return text
        except ValueError:
            print("Please type a time like 21:30.")


# ---------------- Menu options ----------------

def rebuild_database() -> None:
    """Load the CSV into steps.db using the functions in load.py."""
    rows = load.read_csv(load.CSV_PATH)
    clean_rows = load.validate_all(rows)
    conn = sqlite3.connect(load.DB_PATH)
    load.create_table(conn)
    load.insert_rows(conn, clean_rows)
    conn.close()


def show_chart(df: pd.DataFrame) -> None:
    """Let the user pick one of the charts from analysis.py."""
    print("1. Steps over time")
    print("2. College days vs days off")
    print("3. Steps vs energy")
    print("4. Steps by weather")
    print("5. Minutes outside vs steps")
    print("6. Spread of daily steps (histogram)")
    print("7. Steps by day of the week")
    choice = get_number("Which chart? ", 1, 7)
    match choice:
        case 1:
            analysis.chart_steps_over_time(df)
        case 2:
            analysis.chart_college_vs_off(df)
        case 3:
            analysis.chart_energy_vs_steps(df)
        case 4:
            analysis.chart_steps_by_weather(df)
        case 5:
            analysis.chart_outside_vs_steps(df)
        case 6:
            analysis.chart_steps_histogram(df)
        case 7:
            analysis.chart_day_of_week(df)
    print("The chart is also saved in the charts folder.")


def filter_data(df: pd.DataFrame) -> None:
    """Show only the days that match what the user picks."""
    print("1. Weather   2. College day   3. Transport")
    choice = get_number("Filter by: ", 1, 3)
    match choice:
        case 1:
            column = "weather"
            value = get_word("sunny / cloudy / rainy: ", ["sunny", "cloudy", "rainy"])
        case 2:
            column = "college_day"
            value = get_word("y / n: ", ["y", "n"])
        case 3:
            column = "transport"
            value = get_word("walk / bus / luas / car / none: ",
                             ["walk", "bus", "luas", "car", "none"])

    matches = df[df[column] == value]
    if len(matches) == 0:
        print("No days found.")
    else:
        print(matches.to_string(index=False))
        print(f"\n{len(matches)} days, average steps: {matches['steps'].mean():.0f}")


def run_query() -> None:
    """Let the user type their own SQL SELECT query."""
    print("Example: SELECT date, steps FROM steps WHERE weather = 'rainy'")
    query = input("SQL> ")
    if not query.strip().lower().startswith("select"):
        print("Only SELECT queries are allowed.")
        return
    conn = sqlite3.connect(load.DB_PATH)
    try:
        print(pd.read_sql(query, conn).to_string(index=False))
    except Exception as error:      # a typo in the SQL shows the error instead of crashing
        print("That query didn't work:", error)
    conn.close()


def add_todays_row(df: pd.DataFrame) -> None:
    """Ask for each value, check it with load.py's rules, then save it."""
    print("Only add data you really recorded today!")
    day = get_date("Date (press Enter for today): ")
    if day in list(df["date"].astype(str)):
        print(f"{day} is already in the data - nothing saved.")
        return

    row = {
        "date": day,
        "time_recorded": get_time("Time you read your step counter (HH:MM): "),
        "steps": str(get_number("Steps: ", 0, 100000)),
        "college_day": get_word("College day? (y / n): ", ["y", "n"]),
        "transport": get_word("Transport (walk / bus / luas / car / none): ",
                              ["walk", "bus", "luas", "car", "none"]),
        "minutes_outside": str(get_number("Minutes outside: ", 0, 1440)),
        "energy": str(get_number("Energy (1-5): ", 1, 5)),
        "weather": get_word("Weather (sunny / cloudy / rainy): ",
                            ["sunny", "cloudy", "rainy"]),
    }

    # Check the row with exactly the same function load.py uses
    if load.validate_row(row, 0) is None:
        print("That row didn't pass the checks - nothing saved.")
        return

    line = ",".join(row[column] for column in load.COLUMNS)
    print(line)
    if get_word("Save this row? (y / n): ", ["y", "n"]) == "n":
        print("Nothing saved.")
        return

    with open(load.CSV_PATH) as file:
        text = file.read()
    with open(load.CSV_PATH, "a") as file:
        if not text.endswith("\n"):   # make sure the new row starts on its own line
            file.write("\n")
        file.write(line + "\n")

    rebuild_database()
    print("Saved to the CSV and the database. Remember to commit it to GitHub!")


# ---------------- The menu ----------------

def menu() -> None:
    """Show the menu until the user picks 0."""
    rebuild_database()
    while True:
        df = analysis.load_data()   # reload each time so new rows show up
        print()
        print("My Daily Steps")
        print("--------------")
        print("1. Show all data")
        print("2. Summary")
        print("3. Q1: College days vs days off")
        print("4. Q2: Energy vs steps")
        print("5. Q3: Weather")
        print("6. Day of the week, transport, best and worst days")
        print("7. Show a chart")
        print("8. Filter the data")
        print("9. Run a SQL query")
        print("10. Add today's row")
        print("0. Quit")
        choice = get_number("Choose: ", 0, 10)
        print()
        match choice:
            case 1:
                print(df.to_string(index=False))
            case 2:
                analysis.summary(df)
            case 3:
                analysis.college_vs_off(df)
            case 4:
                analysis.energy_vs_steps(df)
            case 5:
                analysis.weather_effect(df)
            case 6:
                analysis.day_of_week(df)
                print()
                analysis.transport(df)
                print()
                analysis.best_and_worst(df)
            case 7:
                show_chart(df)
            case 8:
                filter_data(df)
            case 9:
                run_query()
            case 10:
                add_todays_row(df)
            case 0:
                print("Bye!")
                break


menu()
