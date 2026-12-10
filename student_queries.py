"""Student ID search, program/year/grade filtering and numeric sorting."""
from dataclasses import dataclass
from student_data import StudentDataset, PROGRAMS, GRADES

SORT_FIELDS = ('Overall_Score', 'Attendance_Percent', 'Study_Hours_Per_Week')

@dataclass
class SearchOptions:
    student_id: str = ''
    program: str = ''
    academic_year: str = ''
    grade: str = ''
    sort_by: str = 'Overall_Score'
    direction: str = 'desc'

    @classmethod
    def from_mapping(cls, data):
        return cls(**{key: str(data.get(key, getattr(cls(), key))).strip() for key in cls.__dataclass_fields__})

    def as_dict(self):
        return {k: getattr(self, k) for k in self.__dataclass_fields__}

def search_students(ds: StudentDataset, options: SearchOptions):
    if len(options.student_id) > 80:
        raise ValueError('Student ID search is too long (80 characters maximum).')
    if options.program and options.program not in PROGRAMS:
        raise ValueError('Choose a valid academic program.')
    if options.academic_year and options.academic_year not in ('1', '2', '3', '4'):
        raise ValueError('Academic year must be between 1 and 4.')
    if options.grade and options.grade not in GRADES:
        raise ValueError('Choose a valid letter grade.')
    if options.sort_by not in SORT_FIELDS:
        raise ValueError('Choose a valid sorting field.')
    if options.direction not in ('asc', 'desc'):
        raise ValueError('Sorting direction must be ascending or descending.')
    selected = []
    for row in ds.rows:
        if options.student_id and options.student_id.casefold() not in row['Student_ID'].casefold():
            continue
        if options.program and options.program != row['Program']:
            continue
        if options.academic_year and options.academic_year != row['Academic_Year']:
            continue
        if options.grade and options.grade != row['Grade']:
            continue
        selected.append(row)
    valid = [r for r in selected if r[options.sort_by]]
    missing = [r for r in selected if not r[options.sort_by]]
    valid.sort(key=lambda row: float(row[options.sort_by]), reverse=options.direction == 'desc')
    return valid + missing
