"""Release tests for the original instructor-provided 200-row course dataset."""
from student_data import startup_dataset, REQUIRED
from student_queries import search_students, SearchOptions
from student_analysis import summarize_students, chart_bytes

def test_instructor_dataset_loaded():
    ds=startup_dataset()
    assert ds.name=='Student_Performance_Dataset.csv' and not ds.is_demo
    assert ds.row_count==200 and tuple(ds.columns)==REQUIRED

def test_clean_instructor_data():
    ds=startup_dataset()
    assert ds.input_rows==200 and ds.duplicates==0 and ds.invalid_cells==0
    assert ds.missing_cells==0 and ds.discarded_rows==0
    assert len({r['Student_ID'] for r in ds.rows})==200

def test_instructor_statistics():
    s=summarize_students(startup_dataset().rows)
    assert s['average_score']==70.24 and s['average_attendance']==78.74
    assert s['average_study_hours']==16.17 and s['highest_score']==94.1
    assert s['lowest_score']==44.1 and s['passing_count']==166
    assert s['passing_percent']==83.0
    assert s['grades']=={'A':8,'B':31,'C':53,'D':74,'F':34}
    assert sum(p['count'] for p in s['programs'].values())==200

def test_instructor_student_id():
    r=search_students(startup_dataset(),SearchOptions(student_id='S0001'))
    assert len(r)==1 and r[0]['Student_ID']=='S0001'

def test_real_combined_filter_sorted():
    rows=search_students(startup_dataset(),SearchOptions(program='Cybersecurity',academic_year='3'))
    assert len(rows)==13
    assert all(r['Program']=='Cybersecurity' and r['Academic_Year']=='3' for r in rows)
    vals=[float(r['Overall_Score']) for r in rows]
    assert vals==sorted(vals,reverse=True)

def test_three_real_csv_charts():
    ds=startup_dataset()
    for kind in ('program','grade','scatter'):
        assert chart_bytes(ds.rows,kind).startswith(b'\x89PNG\r\n\x1a\n')

def test_real_reset_unfiltered():
    assert len(search_students(startup_dataset(),SearchOptions()))==200
