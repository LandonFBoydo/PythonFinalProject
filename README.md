# DataVista — Student Academic Performance Explorer

Final Python/Flask website project for the Student Academic Performance dataset.

**Dataset status:** The Blackboard instructor file `Student_Performance_Dataset.csv` is not included: the authenticated course download was inaccessible. Included `demo_data/DEMO_student_records.csv` contains **synthetic demonstration rows only**. Obtain the instructor file separately and place it at `data/Student_Performance_Dataset.csv`. Do not present demonstration summaries as actual instructor-dataset values.

## Run locally

Requires Python 3.10+.

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Visit http://127.0.0.1:5000/. The application uses five connected views: Dashboard, Upload, Explore, Analyze, and Export.

## Features
- Validates required 10-column CSV; handles duplicates, missing values, and invalid numbers.
- Student ID search, program/year/grade filters, numerical sorting, pagination and reset.
- Student count, average score/attendance/study hours, pass rate, per-program averages and grade distribution.
- Three Matplotlib charts derived from the **currently loaded** dataset.
- Download filtered student records as CSV.

## Instructor dataset
Download `Student_Performance_Dataset.csv` from the course Blackboard and save to `data/Student_Performance_Dataset.csv`. Restart the application to load it automatically or use Upload. **Confirm authorization before publishing any instructor-provided dataset in a public repository.**

Headers, in any order: `Student_ID,Program,Academic_Year,Study_Hours_Per_Week,Attendance_Percent,Assignment_Score,Midterm_Score,Final_Exam_Score,Overall_Score,Grade`.

The application expects CSV encoded as UTF-8, <=5 MB, up to 10,000 records. Invalid numeric values are cleared rather than interpreted as zero; duplicate Student IDs retain the first row. A passing grade is defined as Overall_Score >= 60.

## Tests

```sh
python -m pytest tests -q
```

Screenshots and sample exports were generated with **demonstration data**. The final report screenshots must be updated with the instructor dataset when available.

## Structure
- `app.py`: Flask routes and HTTP interactions
- `student_data.py`: StudentDataset class, parsing/cleaning
- `student_queries.py`: search/filter/sort
- `student_analysis.py`: summary statistics and chart generation
- `templates/` and `static/`: Jinja2 HTML and CSS
- `tests/`: pytest
- `demo_data/`: synthetic samples
- `data/`: instructor file (must be added separately if public sharing permitted)

**Limitation:** Process-memory uploads; no accounts or database. For local classroom use only. Do not expose the Flask development server to the public internet.