"""Automated checks for student CSV, search, filtering, stats and chart output."""
import csv
import io
from pathlib import Path
import pytest
from student_data import StudentDataset, DatasetError, REQUIRED, startup_dataset
from student_queries import SearchOptions, search_students
from student_analysis import summarize_students, chart_bytes

@pytest.fixture
def ds():
    return StudentDataset.from_path(Path(__file__).resolve().parents[1] / 'demo_data' / 'DEMO_student_records.csv', is_demo=True)

def test_demo_label(ds):
    assert ds.is_demo and ds.name.startswith('DEMO_') and ds.row_count == 32

def test_schema(ds):
    assert tuple(ds.columns) == REQUIRED

def test_search_id(ds):
    rows = search_students(ds, SearchOptions(student_id='DEMO0001'))
    assert len(rows) == 1 and rows[0]['Student_ID'] == 'DEMO0001'

def test_program_filter(ds):
    rows = search_students(ds, SearchOptions(program='Cybersecurity'))
    assert len(rows) == 8 and all(r['Program'] == 'Cybersecurity' for r in rows)

def test_year_grade_filter(ds):
    rows = search_students(ds, SearchOptions(academic_year='2', grade='C'))
    assert all(r['Academic_Year'] == '2' and r['Grade'] == 'C' for r in rows)

def test_score_sort_descending(ds):
    vals = [float(r['Overall_Score']) for r in search_students(ds, SearchOptions())]
    assert vals == sorted(vals, reverse=True)

def test_hours_sort_ascending(ds):
    vals = [int(r['Study_Hours_Per_Week']) for r in search_students(ds, SearchOptions(sort_by='Study_Hours_Per_Week', direction='asc'))]
    assert vals == sorted(vals)

def test_reset_returns_all(ds):
    assert len(search_students(ds, SearchOptions())) == 32

def test_no_results(ds):
    assert search_students(ds, SearchOptions(student_id='MISSING-ID')) == []

@pytest.mark.parametrize('opts', [SearchOptions(academic_year='9'), SearchOptions(sort_by='Grade'), SearchOptions(grade='Z'), SearchOptions(direction='sideways')])
def test_bad_filters(ds, opts):
    with pytest.raises(ValueError):
        search_students(ds, opts)

def test_wrong_extension():
    with pytest.raises(DatasetError, match='Unsupported format'):
        StudentDataset.from_bytes(b'x,y\n1,2\n', 'students.xlsx')

def test_empty_file():
    with pytest.raises(DatasetError, match='empty'):
        StudentDataset.from_bytes(b'', 'students.csv')

def test_missing_columns():
    with pytest.raises(DatasetError, match='Required column'):
        StudentDataset.from_bytes(b'Student_ID,Program\n1,A\n', 'students.csv')

def test_duplicate_and_invalid_numeric(ds):
    rows = [dict(ds.rows[0]), dict(ds.rows[0]), dict(ds.rows[1])]
    rows[2]['Overall_Score'] = '-6'
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=REQUIRED)
    writer.writeheader()
    writer.writerows(rows)
    result = StudentDataset.from_bytes(buf.getvalue().encode(), 'check.csv')
    assert result.row_count == 2 and result.duplicates == 1
    assert result.invalid_cells == 1 and result.rows[1]['Overall_Score'] == ''

def test_missing_id_discarded(ds):
    empty_id = dict(ds.rows[0])
    empty_id['Student_ID'] = ''
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=REQUIRED)
    writer.writeheader()
    writer.writerow(empty_id)
    writer.writerow(ds.rows[0])
    result = StudentDataset.from_bytes(buf.getvalue().encode(), 'check.csv')
    assert result.discarded_rows == 1 and result.row_count == 1

def test_statistics(ds):
    stats = summarize_students(ds.rows)
    avg = sum(float(r['Overall_Score']) for r in ds.rows) / ds.row_count
    assert stats['total_students'] == 32
    assert stats['average_score'] == round(avg, 2)
    assert stats['passing_count'] == sum(float(r['Overall_Score']) >= 60 for r in ds.rows)
    assert len(stats['programs']) == 4
    assert sum(stats['grades'].values()) == 32

@pytest.mark.parametrize('kind', ['program', 'grade', 'scatter'])
def test_png(kind, ds):
    assert chart_bytes(ds.rows, kind).startswith(b'\x89PNG\r\n\x1a\n')

def test_bad_chart(ds):
    with pytest.raises(ValueError):
        chart_bytes(ds.rows, 'wrong')

def test_200_synthetic_records(ds):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=REQUIRED)
    writer.writeheader()
    for i in range(200):
        row = dict(ds.rows[i % ds.row_count])
        row['Student_ID'] = f'TEST{i:04d}'
        writer.writerow(row)
    result = StudentDataset.from_bytes(stream.getvalue().encode(), 'stress.csv', is_demo=True)
    assert result.row_count == 200 and result.duplicates == 0
