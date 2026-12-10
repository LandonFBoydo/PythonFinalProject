"""Parse, validate, clean and describe the required ten-column student CSV."""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass, field
import csv
import io
from pathlib import Path

REQUIRED = ('Student_ID', 'Program', 'Academic_Year', 'Study_Hours_Per_Week',
            'Attendance_Percent', 'Assignment_Score', 'Midterm_Score',
            'Final_Exam_Score', 'Overall_Score', 'Grade')
NUMERICS = ('Academic_Year', 'Study_Hours_Per_Week', 'Attendance_Percent',
            'Assignment_Score', 'Midterm_Score', 'Final_Exam_Score', 'Overall_Score')
PROGRAMS = ('Computer Science', 'Information Technology', 'Cybersecurity', 'Data Science')
GRADES = ('A', 'B', 'C', 'D', 'F')
MAX_BYTES = 5_000_000
MAX_RECORDS = 10000

class DatasetError(ValueError):
    """A user-readable import problem."""

@dataclass
class StudentDataset:
    name: str
    rows: list[dict[str, str]]
    is_demo: bool
    input_rows: int
    duplicates: int = 0
    invalid_cells: int = 0
    missing_cells: int = 0
    discarded_rows: int = 0
    issues: list[str] = field(default_factory=list)

    @property
    def row_count(self):
        return len(self.rows)

    @property
    def columns(self):
        return list(REQUIRED)

    @staticmethod
    def _number(value: str):
        try:
            x = float(value)
            if not (-float('inf') < x < float('inf')):
                return None
            return x
        except (TypeError, ValueError):
            return None

    @classmethod
    def from_bytes(cls, contents: bytes, filename: str, *, is_demo: bool = False):
        if not filename.lower().endswith('.csv'):
            raise DatasetError('Unsupported format: select a .csv file (not Excel or PDF).')
        if not contents or not contents.strip():
            raise DatasetError('The CSV is empty. Select a file with headers and student records.')
        if len(contents) > MAX_BYTES:
            raise DatasetError('File is too large; the maximum is 5 MB.')
        try:
            text = contents.decode('utf-8-sig')
        except UnicodeDecodeError as exc:
            raise DatasetError('Please save the CSV using UTF-8 encoding.') from exc
        if '\x00' in text:
            raise DatasetError('The CSV contains invalid null bytes.')
        try:
            reader = csv.DictReader(io.StringIO(text, newline=''), strict=True)
            headers = reader.fieldnames
            if not headers:
                raise DatasetError('Missing CSV header row.')
            headers = [x.strip() for x in headers]
            if not all(headers) or len(set(headers)) != len(headers):
                raise DatasetError('CSV headers must be nonblank and unique.')
            missing_headers = [c for c in REQUIRED if c not in headers]
            if missing_headers:
                raise DatasetError('Required column(s) missing: ' + ', '.join(missing_headers))
            if len(headers) != len(REQUIRED):
                extra = [c for c in headers if c not in REQUIRED]
                if extra:
                    raise DatasetError('Unexpected column(s): ' + ', '.join(extra))
            reader.fieldnames = headers
            result = []
            seen = set()
            total = dup = bad = empty = dropped = 0
            issues = Counter()
            for line, raw in enumerate(reader, 2):
                total += 1
                if total > MAX_RECORDS:
                    raise DatasetError('Dataset exceeds the 10,000-record classroom limit.')
                if None in raw or any(v is None for v in raw.values()):
                    raise DatasetError(f'Row {line} has a different number of columns than its header.')
                row = {col: raw[col].strip() for col in REQUIRED}
                sid = row['Student_ID']
                if not sid:
                    dropped += 1
                    issues['Missing Student_ID: discarded record'] += 1
                    continue
                if sid.casefold() in seen:
                    dup += 1
                    issues['Duplicate Student_ID: kept the first occurrence'] += 1
                    continue
                seen.add(sid.casefold())
                row['Program'] = next((x for x in PROGRAMS if row['Program'].casefold() == x.casefold()), row['Program'])
                if row['Program'] and row['Program'] not in PROGRAMS:
                    issues['Unrecognized program (retained for review)'] += 1
                grade = row['Grade'].upper()
                if grade and grade not in GRADES:
                    bad += 1
                    issues['Invalid Grade: cleared value'] += 1
                    grade = ''
                row['Grade'] = grade
                for col in NUMERICS:
                    value = row[col]
                    if not value:
                        continue
                    n = cls._number(value)
                    integral = col != 'Overall_Score'
                    low, high = (1, 4) if col == 'Academic_Year' else (0, 168) if col == 'Study_Hours_Per_Week' else (0, 100)
                    if n is None or n < low or n > high or (integral and n != int(n)):
                        bad += 1
                        issues[f'Invalid {col}: cleared value'] += 1
                        row[col] = ''
                    elif integral:
                        row[col] = str(int(n))
                    else:
                        row[col] = str(round(n, 3)).rstrip('0').rstrip('.') if '.' in str(round(n, 3)) else str(int(n))
                empty += sum(not row[c] for c in REQUIRED)
                result.append(row)
        except csv.Error as exc:
            raise DatasetError('Malformed CSV: check quotes, commas, and row lengths.') from exc
        if not result:
            raise DatasetError('No valid student records remain after checking Student_ID values.')
        return cls(name=Path(filename).name, rows=result, is_demo=is_demo, input_rows=total,
                   duplicates=dup, invalid_cells=bad, missing_cells=empty, discarded_rows=dropped,
                   issues=[f'{name} ({count})' for name, count in sorted(issues.items())])

    @classmethod
    def from_path(cls, path: Path, *, is_demo: bool = False):
        try:
            return cls.from_bytes(path.read_bytes(), path.name, is_demo=is_demo)
        except OSError as exc:
            raise DatasetError('Cannot open the dataset file: ' + str(exc)) from exc

def startup_dataset():
    root = Path(__file__).parent
    instructor = root / 'data' / 'Student_Performance_Dataset.csv'
    if instructor.is_file():
        return StudentDataset.from_path(instructor, is_demo=False)
    return StudentDataset.from_path(root / 'demo_data' / 'DEMO_student_records.csv', is_demo=True)
