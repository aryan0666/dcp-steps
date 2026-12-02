# Data Centric Programming Assignment 2026: My Daily Steps

- [Assignment Brief](https://github.com/skooter500/dcp26-assignment/blob/main/dataset_assignment.md)

# Questions
1. Do I walk more on college days than on days off?
2. Am I more energetic on days when I walk more?
3. Does the weather change how much I walk or how long I spend outside?

# Data Dictionary

| Column | Type | Units / values | How I measure it |
|---|---|---|---|
| date | date | YYYY-MM-DD | The day the steps belong to |
| time_recorded | time | HH:MM (24h) | The time I read my step counter |
| steps | integer | steps | Read from my phone's step counter at the end of the day |
| college_day | categorical | y / n | Whether I attended college that day |
| transport | categorical | walk / bus / luas / car / none | The main way I travelled that day |
| minutes_outside | integer | minutes (0-1440) | Time spent outdoors that day, written down on the day |
| energy | integer | 1-5 (1 = exhausted, 5 = full of energy) | My own rating at the end of the day |
| weather | categorical | sunny / cloudy / rainy | The main weather that day where I was |

**Rules I followed:**
- One row per day, using the same phone every time.
- I read my steps at night, usually between 22:00 and 00:30. When I read them after midnight, the row is still for the day the steps belong to. **
- 
- `none` in transport means I didn't travel. It is a real answer, not a missing value.
- From 11 Nov, a day that was a mix of rain and cloud is recorded as `cloudy` (see the diary).

# Description of the project
I tracked how much I walk each day and how it relates to my routine, my energy and the weather. Each night I read the step count from my phone's step counter and wrote it down by hand, along with seven other details about my day, and committed the row to [data/steps.csv](data/steps.csv) on GitHub.

The Python application:
- checks every row and loads the data into a SQLite database (`load.py`)
- analyses it with pandas and draws charts with matplotlib (`analysis.py`)
- lets a user explore the data, run their own queries and add today's row through a menu (`main.py`)

Data collection started on 30 October 2026. By 1 December I had **21 days** of data, out of the 33 days in that period.

# Data collection photos

![TU Dublin Blanchardstown campus](charts/IMG_20260921_170232435.jpg)

![Walking on campus](charts/IMG_20260921_170229323.jpg)

![My step log in Notepad](charts/IMG_20261201_203921374.jpg)

# Diary

| Date | What happened |
|---|---|
| 30 Oct | Started collecting. Created the repo and `data/steps.csv` with the first row. |
| 31 Oct | No row recorded. I forgot to record it. |
| 3 Nov | No row recorded. I forgot to record it. |
| 9 Nov | Added the rows for 6, 7 and 8 Nov in one commit. I had the data written down but forgot to commit each day, so I committed them together. |
| 11 Nov | Fixed a row that had been saved with the wrong date: it was changed from 10 Nov to 9 Nov, and its time from 02:54 to 23:30. |
| 11 Nov | Changed the weather for 5 Nov from "rainy/cloudy" to `cloudy`. From then on, mixed days are recorded as `cloudy` so the weather column only has the three allowed values. |
| 12 Nov | Added `load.py` to check the data and load it into SQLite, and `test_bad.csv` to test it with broken rows. |
| 17, 20, 22, 23 Nov | No row recorded. I forgot to record it. |
| 25-30 Nov | No rows recorded. I forgot to record them. |
| 30 Nov | Simplified `load.py`. |
| 1 Dec | Recorded 1 Dec. Added `analysis.py`, `main.py` and the charts. |

# Instructions for use

1. Install the libraries (only needed once):
   ```
   pip install -r requirements.txt
   ```
2. Load the CSV into the database:
   ```
   python load.py
   ```
   To see how it handles bad data, try `python load.py data/test_bad.csv`, then run `python load.py` again to load the real data back.
3. Print the answers to my questions and draw the charts (saved in the `charts` folder):
   ```
   python analysis.py
   ```
4. Explore the data with the menu:
   ```
   python main.py
   ```

It also works in a GitHub Codespace: open the repo, click **Code → Codespaces**, and run the same commands in the terminal. Charts can't pop up there, so open them from the `charts` folder.

# How it works:

```
data/steps.csv  -->  load.py  -->  steps.db  -->  analysis.py  -->  answers + charts
                                       ^
                       main.py --------+  (a menu that uses load.py and analysis.py)
```

**load.py (Part 2)**
- Reads the CSV with `csv.DictReader`, so each row becomes a dictionary.
- Checks every value: the date must be a real date and not in the future, steps must be a whole number, the categories must be one of the allowed words, minutes outside must be 0-1440 and energy 1-5.
- A row without a valid date or steps is skipped. Any other bad value is stored as NULL and the rest of the row is kept. Each problem prints a warning with its line number, and bad data never crashes the program.
- Deletes and rebuilds the `steps` table every run, so rows are never added twice, then inserts the good rows.
- Runs six SQL queries using `GROUP BY`, `ORDER BY`, `WHERE`, `AVG`, `COUNT` and `LIMIT`.

**analysis.py (Part 3)**
- Loads the table into a pandas DataFrame with `pd.read_sql`, converts the date, and adds a day-of-week column.
- Answers each question with `groupby(...).mean()`, `value_counts()` and `.corr()`, and looks at day of the week, transport and my best and worst days.
- Draws 7 charts with matplotlib, each with a title and labelled axes, including a trend line made with `np.polyfit`.

**main.py (Part 4)**
- A menu with 11 options: show all data, summary, Q1-Q3, extra analysis, show a chart, filter by weather / college day / transport, run your own SQL `SELECT` query, add today's row, and quit.
- Every input is checked in a loop with `try/except`, so typing letters or a wrong number just asks again.
- **Add today's row** asks for each value, checks the row with the same `validate_row` function as `load.py`, asks before saving, then adds it to the CSV and rebuilds the database.

![The menu running in my codespace](charts/menu.png)

# Findings

| | |
|---|---|
| Days recorded | 21 (30 Oct - 1 Dec) |
| Average steps | 5,694 |
| Best day | 19 Nov (Thursday, college day): 8,369 |
| Worst day | 18 Nov (Wednesday, day off): 3,428 |

![Steps over time](charts/steps_over_time.png)

My steps went up and down a lot from day to day. The trend line goes down slightly, by about 28 steps per day over the month.

### Q1: Do I walk more on college days than on days off?
**Yes.** On college days I averaged **7,598 steps**, compared with **5,246** on days off, about 2,350 more. Three of my four highest days were college days.

![College days vs days off](charts/college_vs_off.png)

This is based on only **4 college days**, compared with 17 days off. All four college days were also bus days, so I can't tell how much of the difference comes from college itself and how much from taking the bus instead of the car.

### Q2: Am I more energetic on days when I walk more?
**No - if anything, the opposite.** The correlation between steps and energy is **-0.30**, a weak negative relationship. My average steps were highest on energy 1 days (6,228) and lowest on energy 4 days (5,245).

![Steps vs energy](charts/energy_vs_steps.png)



### Q3: Does the weather change how much I walk or how long I spend outside?

| Weather | Days | Average steps | Average minutes outside |
|---|---|---|---|
| cloudy | 7 | 6,462 | 317 |
| rainy | 9 | 5,482 | 293 |
| sunny | 5 | 4,998 | 384 |

![Steps by weather](charts/steps_by_weather.png)

Sunny days had the **fewest steps but the most time outside**. Rainy days had the least time outside. Cloudy days had the most steps, but three of my four college days were cloudy, so the college effect from Q1 probably explains a lot of that.

### Other things I found
- **Time outside and steps go together:** the correlation is **0.50**, a moderate positive relationship.

  ![Minutes outside vs steps](charts/outside_vs_steps.png)
- **Thursday was my best day of the week** (7,115 on average), but two of my three Thursdays were college days, so this is really the college effect again.

  ![Steps by day of the week](charts/day_of_week.png)
- **Transport:** I went by car on 16 days and by bus on 5. Bus days averaged 7,002 steps and car days 5,285. Four of the five bus days were college days.
- **Spread:** more than half of my days (12 of 21) were between 4,500 and 6,500 steps.

  ![Spread of daily steps](charts/steps_histogram.png)


### Limits of my data
- Only 21 days, and some groups are very small: 4 college days, 5 sunny days, and no days with energy 5.
- Several things change together (college, bus and cloudy weather), so I can't say which one causes more steps.
- Energy is my own rating, and minutes outside is an estimate.
- I didn't always read my steps at the same time (from 18:29 to 02:57), so a few early readings may have missed steps from later that day.
- 12 days are missing from the period, including the whole week of 25-30 Nov.

# Reflection on data collection

**Did it work?** I recorded 21 real days over a month and committed them to GitHub, mostly on the same night. That was enough to answer my questions, but with small groups and some gaps.

**Missing days:** 31 Oct, 3, 17, 20, 22 and 23 Nov, and 25-30 Nov. I left these out instead of filling them in later, because the brief does not allow back-filling and I hadn't noted my energy, weather or time outside on those days.

**Outliers:** my highest day was 19 Nov (8,369, a college day) and my lowest was 18 Nov (3,428). Both are realistic for me, so I kept them.

**Problems:** one row was saved with the wrong date and fixed on 11 Nov, and I had to decide how to record mixed rain-and-cloud days .

**Was it useful?** Yes. Recording my own data meant I knew exactly where every number came from, and it answered my first question clearly: I walk a lot more on college days. It also showed me things I didn't expect, like having less energy on days I walked more.

**What was hard:** Remembering to record and commit every night. I usually read my steps late, often close to or after midnight, and some nights I forgot to record my steps, which is why there are gaps, including the whole week of 25-30 Nov. Keeping the measurements consistent was also hard: my reading time varied from 18:29 to 02:57, minutes outside was an estimate, and I had to decide how to record days that were both rainy and cloudy.

**What I would do differently:** Set a phone reminder at the same time every night, such as 22:00, and commit straight after recording, so I wouldn't miss days or read my steps at different times. I would also decide on rules like the mixed-weather rule before starting, and collect for longer so I'd have more college days and sunny days to compare.

# List of files in the project

| Files | Source |
|-----------|-----------|
| data/steps.csv | My own data, recorded by hand every day |
| data/test_bad.csv | Made-up broken rows for testing `load.py` (not real data). 
| load.py | Written with help from Claude ([claude.ai](https://claude.ai)). I chose the checks and rules, tested it with my own broken data (`test_bad.csv`) and fixed problems. |
| analysis.py | Written with help from Claude ([claude.ai](https://claude.ai)). I chose the questions, the analysis and the charts, ran it on my data and wrote up the findings myself. |
| main.py | tested on my data |
| charts/*.png | Made by `analysis.py` from my data |
| requirements.txt | Lists the libraries (pandas, matplotlib) |
| README.md | Written by me with some tweaks by Claude ([claude.ai](https://claude.ai)) |

# References
* [Bryan Duggan's DCP 2026 course notes and labs](https://github.com/skooter500/dcp26)
* [Assignment brief and README template](https://github.com/skooter500/dcp26-assignment)
* [pandas documentation](https://pandas.pydata.org/docs/)


# What I am most proud of in the assignment

I'm most proud that I collected my own data by hand for a month and built a working program around it. It loads my data into a database, checks every value so bad data never crashes it, answers my three questions with charts, and lets me add today's row from a menu. Finding a result I didn't expect, that I had less energy on days I walked more, made the project feel real.

# What I learned

I learned how to load data from a CSV into a database, how to use pandas to work out averages, and how to make charts. I also learned that recording data every day is hard.

