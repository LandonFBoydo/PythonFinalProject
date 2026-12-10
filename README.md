# DataVista — Student Academic Performance Explorer

**Student:** Landon Boyd  
**Project:** Python Flask Final Website (Milestone 5)  
**Dataset:** Instructor-provided `Student_Performance_Dataset.csv` — 200 synthetic student records, 10 fields.  
**GitHub:** https://github.com/LandonFBoydo/PythonFinalProject

DataVista is a browser-based Python application for loading, viewing, searching, filtering, sorting, summarizing, visualizing and exporting academic-performance CSV records. It continues the Flask design from Milestones 1–4.

## Requirements

- Python 3.10 or newer (3.11+ preferred)
- Flask, Matplotlib, pytest, requests (see `requirements.txt`)
- Web browser, e.g., Chrome, Edge or Firefox

## Install and run (Windows / VS Code)

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000/**. On macOS/Linux: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt`, `python app.py`.

## Dataset integration

**The instructor file is INCLUDED:** `data/Student_Performance_Dataset.csv` (200 synthetic records). The application automatically loads it on startup. The data is synthetic academic-performance data provided for the course, not private real-world student records. You can use the Upload form to switch to any compatible CSV without modifying code. The optional `demo_data/DEMO_student_records.csv` remains for isolated test scenarios only.

Ten expected columns: `Student_ID`, `Program`, `Academic_Year`, `Study_Hours_Per_Week`, `Attendance_Percent`, `Assignment_Score`, `Midterm_Score`, `Final_Exam_Score`, `Overall_Score`, `Grade`.

The parser requires UTF-8 CSV, <=5 MB, <=10,000 records, and unique nonblank header names. Duplicated Student_ID values are skipped (first retained); rows with no Student_ID are dropped; invalid numeric cells and grade values are cleared with warnings. Empty values appear as *Missing* and are excluded from numeric analysis.

### Dataset facts and computed summaries

The instructor CSV contains **200 records, 10 attributes, four academic programs, zero missing values and zero duplicate IDs**. Site-calculated measures:

| Statistic | Actual instructor-data value |
|---|---:|
| Total students | 200 |
| Mean overall score | 70.24 |
| Mean attendance | 78.74% |
| Mean study hours per week | 16.17 |
| Highest / lowest overall score | 94.1 / 44.1 |
| Passing score (>=60) | 166 / 200 = 83.0% |
| Grade counts | A=8, B=31, C=53, D=74, F=34 |

Program mean scores: Computer Science 69.49; Information Technology 72.39; Cybersecurity 71.41; Data Science 68.29.

## Five connected pages

- **Dashboard:** complete dataset totals and quality overview.
- **Upload:** load/validate new CSV; restore instructor file.
- **Explore:** Student_ID keyword search, program/year/grade filters, numeric score/attendance/hours sort, pagination, reset.
- **Analysis:** at least eight summaries, grade/program tables, and three Matplotlib charts (bar/pie/scatter) generated from loaded values.
- **Export:** download currently filtered and sorted records in CSV; charts also save as PNG.

### Complete user workflow

Explore -> choose Program = Cybersecurity, Academic Year = 3 -> sort Overall Score descending -> **13 matching records** -> Export -> download 13-row CSV. Student ID = S0001 returns exactly one matching student. The Reset all filters link restores all 200 records.

## Run automated tests

```bash
python -m pytest tests -q
```

The test files isolate demo data for regression tests and verify the real instructor CSV separately. When Flask is available, HTTP route integration tests also execute. See `exports/pytest_results.txt` and `exports/http_test_results.json` for results executed for this release.

## Project structure

- `app.py` — five Flask views; uploads, session data, charts, export responses.
- `student_data.py` — `StudentDataset` class, CSV parsing, cleaning and validation.
- `student_queries.py` — `SearchOptions` class and combined search/filter/sort functions.
- `student_analysis.py` — summaries and three Matplotlib chart generators.
- `templates/`, `static/` — Jinja2 pages, CSS and navigation.
- `data/` — real instructor dataset.
- `demo_data/` — explicitly synthetic small example for independent test cases.
- `screenshots/` — browser evidence captured from the live local preview using the real instructor CSV.
- `exports/` — real filtered CSV plus three data-driven PNG chart files, test results.
- `tests/` — repeatable Python regression and Flask route tests.
- `local_preview.py` — optional offline HTTP preview if Flask is unavailable; official runtime is `app.py`.

## Known limitations

Uploads are process-memory/session-only. The app runs on localhost, not a publicly deployed server, and has no login/database. File format is CSV only (UTF-8, 5 MB cap); Excel is unsupported. The native Flask server requires installing Flask on a network-enabled machine. Dataset values are based on the provided **synthetic 200-row course CSV**, not real students.