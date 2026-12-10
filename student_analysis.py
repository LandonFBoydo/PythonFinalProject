"""CSV-derived student statistics and three downloadable Matplotlib charts."""
from collections import Counter
from statistics import mean
import io
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from student_data import PROGRAMS, GRADES

def _numbers(rows, field):
    return [float(r[field]) for r in rows if r.get(field)]

def summarize_students(rows):
    overall = _numbers(rows, 'Overall_Score')
    attendance = _numbers(rows, 'Attendance_Percent')
    hours = _numbers(rows, 'Study_Hours_Per_Week')
    passed = sum(x >= 60 for x in overall)
    by_program = {}
    for program in PROGRAMS:
        group = [r for r in rows if r['Program'] == program]
        scores = _numbers(group, 'Overall_Score')
        by_program[program] = {'count': len(group), 'average': round(mean(scores), 2) if scores else None}
    grades = Counter(r['Grade'] for r in rows if r['Grade'] in GRADES)
    return {
        'total_students': len(rows),
        'average_score': round(mean(overall), 2) if overall else None,
        'average_attendance': round(mean(attendance), 2) if attendance else None,
        'average_study_hours': round(mean(hours), 2) if hours else None,
        'highest_score': round(max(overall), 2) if overall else None,
        'lowest_score': round(min(overall), 2) if overall else None,
        'passing_count': passed,
        'failing_count': len(overall) - passed,
        'passing_percent': round(100 * passed / len(overall), 1) if overall else None,
        'valid_score_count': len(overall),
        'programs': by_program,
        'grades': {g: grades[g] for g in GRADES},
        'missing_values': sum(1 for r in rows for value in r.values() if not value),
    }

def chart_bytes(rows, kind):
    """Return PNG bytes generated from current loaded rows."""
    if kind not in ('program', 'grade', 'scatter'):
        raise ValueError('Invalid chart: choose program, grade, or scatter.')
    if not rows:
        raise ValueError('No records are available for visualization.')
    plt.rcParams.update({'font.size': 10})
    fig, ax = plt.subplots(figsize=(8.2, 4.1), dpi=120)
    fig.patch.set_facecolor('white')
    try:
        if kind == 'program':
            stats = summarize_students(rows)['programs']
            series = [(p, stats[p]['average']) for p in PROGRAMS if stats[p]['average'] is not None]
            if not series:
                raise ValueError('No valid scores are available for the program chart.')
            labels, values = zip(*series)
            bars = ax.bar(range(len(values)), values, color='#07828b', label='Mean overall score')
            ax.set_xticks(range(len(labels)), [p.replace('Information ', 'Info. ').replace('Computer ', 'Comp. ') for p in labels], rotation=14, ha='right')
            ax.set_ylim(0, 100)
            ax.set(title='Average Overall Score by Academic Program', xlabel='Academic program', ylabel='Average overall score (0–100)')
            ax.bar_label(bars, fmt='%.1f', padding=3, fontsize=9)
            ax.legend(loc='upper right')
        elif kind == 'grade':
            grades = summarize_students(rows)['grades']
            values = [grades[g] for g in GRADES if grades[g]]
            labels = [g for g in GRADES if grades[g]]
            if not values:
                raise ValueError('No valid grades are available for the grade chart.')
            ax.pie(values, labels=labels, autopct='%1.1f%%', startangle=90,
                   colors=plt.get_cmap('Set2').colors[:len(values)], wedgeprops={'edgecolor': 'white'})
            ax.set_title('Student Grade Distribution')
            ax.legend(title='Grade', loc='upper right', bbox_to_anchor=(1.12, 1))
        else:
            points = [(float(r['Study_Hours_Per_Week']), float(r['Overall_Score']))
                      for r in rows if r['Study_Hours_Per_Week'] and r['Overall_Score']]
            if not points:
                raise ValueError('No valid study-hours/score pairs are available for scatter plot.')
            xs, ys = zip(*points)
            ax.scatter(xs, ys, alpha=.72, color='#087e88', edgecolors='#fff', s=48, label=f'Students (n={len(points)})')
            ax.set(title='Weekly Study Hours vs. Overall Score', xlabel='Study hours per week', ylabel='Overall score (0–100)')
            ax.set_ylim(0, 100)
            ax.grid(alpha=.15)
            ax.legend()
        fig.tight_layout(pad=1.6)
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', dpi=120)
        return buf.getvalue()
    finally:
        plt.close(fig)
