# load.py - Part 2: load my step data from the CSV into a SQLite database
#
# What it does:
#   1. Reads data/steps.csv
#   2. Checks every row. Bad values print a warning - the program never crashes.
#   3. Rebuilds the "steps" table in steps.db (so rows are never added twice)
#   4. Inserts the good rows
#   5. Runs some SQL queries and prints the answers
#
# Run it with:
#     python load.py                      (uses data/steps.csv)
#     python load.py data/test_bad.csv    (test it on a file of bad rows)

import csv
import sqlite3
import sys
from datetime import date, datetime

CSV_PATH = "data/steps.csv"
DB_PATH = "steps.db"

COLUMNS = ["date", "time_recorded", "steps", "college_day",
           "transport", "minutes_outside", "energy", "weather"]

# The only answers allowed in each category column.
# Note: "none" is a real answer (I didn't travel), not a missing value.
COLLEGE_DAY_VALUES = ["y", "n"]
TRANSPORT_VALUES = ["walk", "bus", "luas", "car", "none"]
WEATHER_VALUES = ["sunny", "cloudy", "rainy"]


# ---------------- 1. Read the CSV ----------------

def read_csv(path: str) -> list:
    """Read the CSV file and return a list of rows. Each row is a dictionary."""
    try:
        # utf-8-sig ignores a hidden character Excel sometimes adds at the start
        with open(path, encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            return list(reader)
    except FileNotFoundError:
        print(f"Could not find {path}")
        return []


# ---------------- 2. Check each row ----------------

def get_value(row: dict, column: str) -> str:
    """Get a value from the row, without spaces and in lower case.

    If the column is missing from a short row, give back "" instead of crashing.
    """
    value = row.get(column)
    if value is None:
        return ""
    return value.strip().lower()


def check_number(text: str, low: int, high: int, name: str, line_no: int):
    """Return the text as a whole number if it is from low to high, otherwise None."""
    if text == "":
        print(f"Line {line_no}: {name} is missing - stored as empty")
        return None
    if not text.isdigit():        # isdigit is False for "", "abc", "3.5" and "-1"
        print(f"Line {line_no}: {name} '{text}' is not a whole number - stored as empty")
        return None
    number = int(text)
    if number < low or number > high:
        print(f"Line {line_no}: {name} {number} is not between {low} and {high} - stored as empty")
        return None
    return number


def check_choice(text: str, allowed: list, name: str, line_no: int):
    """Return the text if it is one of the allowed words, otherwise None."""
    if text == "":
        print(f"Line {line_no}: {name} is missing - stored as empty")
        return None
    if text not in allowed:
        print(f"Line {line_no}: {name} '{text}' is not one of {allowed} - stored as empty")
        return None
    return text


def validate_row(row: dict, line_no: int):
    """Check one row and return a cleaned copy, or None if the row must be skipped.

    date and steps are needed for every question, so a row without them is skipped.
    Any other bad value is stored as empty (NULL) and the rest of the row is kept.
    """
    # Date: must be a real date and not in the future
    day = get_value(row, "date")
    try:
        datetime.strptime(day, "%Y-%m-%d")   # fails for "2026-13-01" or "2026-02-30"
    except ValueError:
        print(f"Line {line_no}: date '{day}' is not a real date - row skipped")
        return None
    if day > date.today().isoformat():       # YYYY-MM-DD text can be compared like this
        print(f"Line {line_no}: date {day} is in the future - row skipped")
        return None

    # Steps: must be a whole number, 0 or more
    steps = get_value(row, "steps")
    if steps == "":
        print(f"Line {line_no}: steps is missing - row skipped")
        return None
    if not steps.isdigit():
        print(f"Line {line_no}: steps '{steps}' is not a whole number - row skipped")
        return None
    steps = int(steps)
    if steps > 50000:
        print(f"Line {line_no}: {steps} steps is very high - kept, but check it")

    # Time: should be HH:MM, but the row is still useful without it
    time_recorded = get_value(row, "time_recorded")
    try:
        datetime.strptime(time_recorded, "%H:%M")
    except ValueError:
        print(f"Line {line_no}: time '{time_recorded}' is not HH:MM - stored as empty")
        time_recorded = None

    return {
        "date": day,
        "time_recorded": time_recorded,
        "steps": steps,
        "college_day": check_choice(get_value(row, "college_day"),
                                    COLLEGE_DAY_VALUES, "college_day", line_no),
        "transport": check_choice(get_value(row, "transport"),
                                  TRANSPORT_VALUES, "transport", line_no),
        "minutes_outside": check_number(get_value(row, "minutes_outside"),
                                        0, 1440, "minutes_outside", line_no),
        "energy": check_number(get_value(row, "energy"), 1, 5, "energy", line_no),
        "weather": check_choice(get_value(row, "weather"),
                                WEATHER_VALUES, "weather", line_no),
    }


def validate_all(rows: list) -> list:
    """Check every row. Skip bad rows and any date that appears twice."""
    clean_rows = []
    seen_dates = []
    # Line numbers start at 2 because line 1 of the file is the header
    for line_no, row in enumerate(rows, start=2):
        clean = validate_row(row, line_no)
        if clean is None:
            continue
        if clean["date"] in seen_dates:
            print(f"Line {line_no}: date {clean['date']} is already in the file - row skipped")
            continue
        seen_dates.append(clean["date"])
        clean_rows.append(clean)
    return clean_rows


# ---------------- 3 and 4. Build the table and insert rows ----------------

def create_table(conn: sqlite3.Connection) -> None:
    """Delete the old table and make a new empty one.

    SQLite has no date type, so dates are stored as TEXT (YYYY-MM-DD still sorts correctly).
    """
    conn.execute("DROP TABLE IF EXISTS steps")
    conn.execute("""
        CREATE TABLE steps (
            date            TEXT PRIMARY KEY,
            time_recorded   TEXT,
            steps           INTEGER NOT NULL,
            college_day     TEXT,
            transport       TEXT,
            minutes_outside INTEGER,
            energy          INTEGER,
            weather         TEXT
        )
    """)


def insert_rows(conn: sqlite3.Connection, rows: list) -> None:
    """Insert every clean row into the table.

    The ? marks let sqlite3 put each value in safely, and turn None into NULL.
    """
    for row in rows:
        conn.execute("INSERT INTO steps VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                     (row["date"], row["time_recorded"], row["steps"],
                      row["college_day"], row["transport"],
                      row["minutes_outside"], row["energy"], row["weather"]))
    conn.commit()


# ---------------- 5. SQL queries ----------------

QUERIES = [
    ("Q1: Average steps on college days (y) and days off (n)",
     "SELECT college_day, COUNT(*) AS days, ROUND(AVG(steps)) AS avg_steps "
     "FROM steps GROUP BY college_day"),

    ("Q2: Average steps at each energy level",
     "SELECT energy, COUNT(*) AS days, ROUND(AVG(steps)) AS avg_steps "
     "FROM steps WHERE energy IS NOT NULL GROUP BY energy ORDER BY energy"),

    ("Q3: Average steps and minutes outside for each weather",
     "SELECT weather, COUNT(*) AS days, ROUND(AVG(steps)) AS avg_steps, "
     "ROUND(AVG(minutes_outside)) AS avg_outside "
     "FROM steps WHERE weather IS NOT NULL GROUP BY weather ORDER BY avg_steps DESC"),

    ("Days for each type of transport",
     "SELECT transport, COUNT(*) AS days FROM steps "
     "GROUP BY transport ORDER BY days DESC"),

    ("Top 5 step days",
     "SELECT date, steps, college_day, weather FROM steps "
     "ORDER BY steps DESC LIMIT 5"),

    ("Days with energy 4 or more",
     "SELECT date, steps, energy FROM steps WHERE energy >= 4 ORDER BY date"),
]


def run_query(conn: sqlite3.Connection, title: str, sql: str) -> None:
    """Run one query and print the results as a simple table."""
    print(f"\n{title}")
    cursor = conn.execute(sql)
    # cursor.description holds the column names of the result
    headers = [column[0] for column in cursor.description]
    print("".join(name.ljust(14) for name in headers))
    for row in cursor.fetchall():
        print("".join(str(value).ljust(14) for value in row))


# ---------------- Run everything ----------------

def main() -> None:
    """Read, check, store and query the data."""
    # Use the file typed after "python load.py", or data/steps.csv if there isn't one
    path = CSV_PATH
    if len(sys.argv) > 1:
        path = sys.argv[1]

    rows = read_csv(path)
    clean_rows = validate_all(rows)
    print(f"\n{len(clean_rows)} rows loaded, {len(rows) - len(clean_rows)} skipped")

    # Don't wipe the database if nothing could be loaded (e.g. a typo in the file name)
    if len(clean_rows) == 0:
        print("No valid rows - database not changed.")
        return

    conn = sqlite3.connect(DB_PATH)
    create_table(conn)
    insert_rows(conn, clean_rows)
    for title, sql in QUERIES:
        run_query(conn, title, sql)
    conn.close()


# This only runs when you type "python load.py", not when main.py imports this file
if __name__ == "__main__":
    main()
