"""DataVista Final: local Flask website for the 10-column student CSV."""
from __future__ import annotations
import csv
import io
import os
import secrets
from flask import Flask, Response, redirect, render_template, request, session, url_for, flash
from student_data import StudentDataset, DatasetError, REQUIRED, NUMERICS, PROGRAMS, GRADES, MAX_BYTES, startup_dataset
from student_queries import SearchOptions, search_students, SORT_FIELDS
from student_analysis import summarize_students, chart_bytes

app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ.get('DATAVISTA_SECRET_KEY') or secrets.token_hex(32),
                  MAX_CONTENT_LENGTH=MAX_BYTES + 100_000,
                  SESSION_COOKIE_HTTPONLY=True,
                  SESSION_COOKIE_SAMESITE='Lax')
DATASETS: dict[str, StudentDataset] = {}
STARTUP = startup_dataset()
PAGE_SIZE = 15

def active_dataset() -> StudentDataset:
    key = session.get('dataset_key')
    return DATASETS.get(key, STARTUP)

@app.context_processor
def site_context():
    ds = active_dataset()
    return dict(dataset=ds, required_columns=REQUIRED, programs=PROGRAMS, grades=GRADES,
                numbers=NUMERICS, sort_fields=SORT_FIELDS, total=ds.row_count)

@app.errorhandler(413)
def file_limit(_):
    return render_template('upload.html', active='upload', error='Upload exceeds the 5 MB file-size limit.'), 413

@app.get('/')
def home():
    return render_template('home.html', active='home', stats=summarize_students(active_dataset().rows))

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    error = None
    if request.method == 'POST':
        f = request.files.get('dataset_file')
        try:
            if f is None or not f.filename:
                raise DatasetError('Select a CSV file before choosing Load dataset.')
            ds = StudentDataset.from_bytes(f.read(MAX_BYTES + 1), f.filename)
            old = session.pop('dataset_key', None)
            if old:
                DATASETS.pop(old, None)
            key = secrets.token_urlsafe(24)
            DATASETS[key] = ds
            session['dataset_key'] = key
            flash(f'Loaded {ds.row_count} student records from {ds.name}.', 'success')
            return redirect(url_for('explore'))
        except DatasetError as e:
            error = str(e)
    return render_template('upload.html', active='upload', error=error), (400 if error else 200)

@app.post('/reset-data')
def reset_data():
    old = session.pop('dataset_key', None)
    if old:
        DATASETS.pop(old, None)
    flash('Restored the startup dataset.', 'success')
    return redirect(url_for('home'))

def filtered(options):
    return search_students(active_dataset(), options)

@app.get('/explore')
def explore():
    ds = active_dataset()
    options = SearchOptions.from_mapping(request.args)
    error = None
    try:
        result = filtered(options)
    except ValueError as exc:
        error = str(exc)
        result = ds.rows
    try:
        page = int(request.args.get('page', '1'))
        if page < 1 or page > max(1, (len(result) + PAGE_SIZE - 1) // PAGE_SIZE):
            raise ValueError()
    except ValueError:
        error = 'Page number is invalid.'
        page = 1
    page_count = max(1, (len(result) + PAGE_SIZE - 1) // PAGE_SIZE)
    visible = result[(page-1)*PAGE_SIZE:page*PAGE_SIZE]
    return render_template('explore.html', active='explore', options=options, rows=visible, error=error,
                           matched=len(result), page=page, page_count=page_count, page_size=PAGE_SIZE,
                           status=400 if error else 200), (400 if error else 200)

@app.get('/analyze')
def analyze():
    rows = active_dataset().rows
    stats = summarize_students(rows)
    available = {'program': any(v['average'] is not None for v in stats['programs'].values()),
                 'grade': any(stats['grades'].values()),
                 'scatter': any(r['Study_Hours_Per_Week'] and r['Overall_Score'] for r in rows)}
    return render_template('analyze.html', active='analyze', stats=stats, chart_available=available)

@app.get('/chart/<kind>.png')
def chart(kind):
    try:
        body = chart_bytes(active_dataset().rows, kind)
    except ValueError as exc:
        return Response(str(exc), status=400, mimetype='text/plain')
    headers = {'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff'}
    if request.args.get('download') == '1':
        headers['Content-Disposition'] = f'attachment; filename="datavista_{kind}.png"'
    return Response(body, mimetype='image/png', headers=headers)

@app.route('/export', methods=['GET', 'POST'])
def export():
    options = SearchOptions.from_mapping(request.values)
    try:
        rows = filtered(options)
        error = None
    except ValueError as exc:
        error, rows = str(exc), []
    if request.method == 'POST' and not error:
        out = io.StringIO(newline='')
        writer = csv.DictWriter(out, fieldnames=REQUIRED, extrasaction='ignore')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: ("'" + v if v and v[0] in '=+-@\t\r' and k in ('Student_ID', 'Program') else v)
                             for k,v in row.items()})
        return Response(out.getvalue(), mimetype='text/csv; charset=utf-8',
                        headers={'Content-Disposition': 'attachment; filename="datavista_student_export.csv"',
                                 'Cache-Control': 'private, no-store'})
    return render_template('export.html', active='export', options=options,
                           match_count=len(rows), preview=rows[:6], error=error), (400 if error else 200)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=int(os.getenv('PORT','5000')), debug=False)
