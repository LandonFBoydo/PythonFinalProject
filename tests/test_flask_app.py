"""Flask test client integration tests. Run after installing requirements.txt."""
import csv
import io
from pathlib import Path
import pytest

pytest.importorskip('flask')
from app import app
from student_data import REQUIRED, startup_dataset, StudentDataset

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_five_views(client):
    for path in ['/', '/upload', '/explore', '/analyze', '/export']:
        assert client.get(path).status_code == 200

def test_wrong_upload(client):
    response = client.post('/upload',
        data={'dataset_file': (io.BytesIO(b'bad'), 'bad.xlsx')},
        content_type='multipart/form-data')
    assert response.status_code == 400
    assert b'Unsupported format' in response.data

def test_upload_filter_export(client):
    ds = StudentDataset.from_path(Path(__file__).resolve().parents[1] / 'demo_data' / 'DEMO_student_records.csv', is_demo=True)
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=REQUIRED)
    writer.writeheader()
    writer.writerows(ds.rows)
    response = client.post('/upload',
        data={'dataset_file': (io.BytesIO(stream.getvalue().encode()), 'students.csv')},
        content_type='multipart/form-data', follow_redirects=True)
    assert response.status_code == 200
    assert b'Loaded 32 student records' in response.data
    options = {'program': 'Cybersecurity', 'sort_by': 'Overall_Score', 'direction': 'desc'}
    assert b'8 matching students' in client.get('/explore', query_string=options).data
    exported = client.post('/export', data=options)
    assert exported.status_code == 200
    assert len(list(csv.DictReader(io.StringIO(exported.get_data(as_text=True))))) == 8

def test_chart_routes(client):
    for kind in ['program', 'grade', 'scatter']:
        response = client.get('/chart/' + kind + '.png')
        assert response.status_code == 200
        assert response.data.startswith(b'\x89PNG')

def test_no_results(client):
    response = client.get('/explore?student_id=NOT-EXISTS')
    assert response.status_code == 200 and b'No matching students' in response.data

def test_invalid_year(client):
    response = client.get('/explore?academic_year=9')
    assert response.status_code == 400 and b'between 1 and 4' in response.data
