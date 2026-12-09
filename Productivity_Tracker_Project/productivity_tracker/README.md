# Productivity Tracker

An integrated Python application that helps you **manage tasks**, **analyse productivity trends** with Pandas, and **generate visual insights** with Matplotlib. Everything runs as one application (`main.py`) with data stored in a JSON file.

Capstone project - B.Tech CSE (Data Science), Python.

## Features

| Phase | What it covers | Where |
|---|---|---|
| 1. Design | Task fields, categories, priority rules, storage, output format | `tracker/validation.py`, `tracker/manager.py` (`priority_score`) |
| 2. Implementation | Add, update, complete, delete, search, list; JSON storage with CSV export | `tracker/manager.py`, `tracker/storage.py` |
| 3. Analysis | Pandas metrics, plain-English insights, 4 labelled charts | `tracker/analysis.py` |
| 4. Testing | 44 pytest cases (valid / invalid / boundary) and custom exceptions | `tests/test_tracker.py` |
| 5. Report | PDF report with screenshots and results | `Capstone_Report.pdf` |

## Setup

Requires Python 3.9+.

```bash
pip install -r requirements.txt
```

## How to run

**Interactive menu**

```bash
python main.py
```

**Command line**

```bash
python main.py demo                                   # load 25 sample tasks
python main.py add "Revise statistics" Study High 2026-12-20 --minutes 60
python main.py list                                   # sorted by priority score
python main.py list --status Pending --category Study --sort due
python main.py search python
python main.py update 3 --priority High --due 2026-12-18
python main.py done 3 --actual 55                     # mark complete, log real minutes
python main.py delete 3
python main.py analyze                                # metrics + insights + charts
python main.py export tasks.csv                       # CSV export
python main.py --data other.json list                 # use a different data file
```

Run the tests:

```bash
python -m pytest -v
```

## Task fields

`id`, `title` (max 80 chars), `description`, `category` (Study / Work / Personal / Health / Other), `priority` (High / Medium / Low), `status` (Pending / In Progress / Completed), `due_date` (YYYY-MM-DD), `created_at`, `completed_at`, `estimated_minutes` (1-1440), `actual_minutes`.

## Priority rule

Tasks are sorted by a score: `priority weight x 10` (High 30, Medium 20, Low 10) plus urgency - overdue **+15**, due today **+12**, within 3 days **+8**, within 7 days **+4**. Completed tasks score 0.

## Analysis output

`python main.py analyze` prints completion rate, on-time rate, average days to complete, estimate accuracy, per-category rates and insights, and saves four charts to `charts/`:

1. `completion_by_category.png` - completion rate per category
2. `weekly_trend.png` - tasks completed per week
3. `status_by_priority.png` - status breakdown by priority
4. `estimate_vs_actual.png` - estimated vs actual minutes

## Error handling

All errors derive from `TrackerError` and are shown as a single readable line (exit code 1), never a traceback: invalid title/category/priority/date/minutes, unknown or non-numeric task id, corrupted or non-list JSON file, unwritable file, and analysis with no data. JSON saves are atomic (temp file + replace) so a crash cannot corrupt the data file.

## Project structure

```
productivity_tracker/
├── main.py                  CLI + interactive menu
├── requirements.txt
├── tracker/
│   ├── validation.py        validators + custom exceptions
│   ├── storage.py           JSON load/save, CSV export
│   ├── manager.py           task operations + priority score
│   ├── analysis.py          pandas metrics, insights, charts
│   └── sample_data.py       deterministic sample data generator
├── tests/test_tracker.py    44 tests
├── data/sample_tasks.json   sample records (26 tasks, matches the traces)
├── charts/                  generated charts
├── outputs/                 run trace, error trace, pytest results, screenshots
└── tools/make_report.py     builds Capstone_Report.pdf
```
