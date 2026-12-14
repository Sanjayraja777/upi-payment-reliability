"""Rebuild the CSV reports and standalone dashboard with the Python standard library."""
import csv
import json
import math
import sqlite3
from pathlib import Path
from chart import coverage_chart

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'data/npci_2025_08.csv'
ROLES = {'Remitter', 'Beneficiary'}


def read_data(path=SOURCE):
    with path.open(encoding='utf-8', newline='') as f:
        reader = csv.reader(f)
        if next(reader) != 'role,source_rank,member,volume_m,approved_pct,business_pct,technical_pct'.split(','):
            raise ValueError('Unexpected input schema')
        rows = []
        for role, rank, name, volume, approved, business, technical in reader:
            rates = [float(x) for x in (approved, business, technical)]
            volume = float(volume)
            if role not in ROLES or not name.strip() or not math.isfinite(volume) or volume <= 0:
                raise ValueError(f'Invalid member or volume for {role} {name}')
            if not all(0 <= r <= 100 for r in rates) or abs(sum(rates) - 100) > 0.015001:
                raise ValueError(f'Invalid outcome rates for {role} {name}')
            rows.append((role, int(rank), name.strip(), volume, *rates))
    for role in ROLES:
        cohort = [r for r in rows if r[0] == role]
        if sorted(r[1] for r in cohort) != list(range(1, 51)) or len({r[2] for r in cohort}) != 50:
            raise ValueError(f'Expected 50 unique members and ranks for {role}')
    return rows


def analyze(path=SOURCE):
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    try:
        db.execute("""CREATE TABLE members (
            role TEXT, source_rank INTEGER, member TEXT, volume_m REAL,
            approved_pct REAL, business_pct REAL, technical_pct REAL,
            PRIMARY KEY(role, member), UNIQUE(role, source_rank))""")
        db.executemany('INSERT INTO members VALUES (?,?,?,?,?,?,?)', read_data(path))
        db.executescript((ROOT / 'analysis.sql').read_text(encoding='utf-8'))
        queries = {
            'ranked': 'SELECT * FROM ranked ORDER BY role, count_rank',
            'summary': 'SELECT * FROM summary ORDER BY role',
            'paired': 'SELECT * FROM paired ORDER BY ABS(gap_pp) DESC, member',
        }
        return {key: [dict(row) for row in db.execute(sql)] for key, sql in queries.items()}
    finally:
        db.close()


def main():
    reports = analyze()
    output = ROOT / 'results'
    output.mkdir(exist_ok=True)
    for key, rows in reports.items():
        with (output / f'{key}.csv').open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
            writer.writeheader()
            for row in rows:
                writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})
    (output / 'coverage.svg').write_text(coverage_chart(reports['summary']), encoding='utf-8')
    template = (ROOT / 'template.html').read_text(encoding='utf-8')
    payload = json.dumps(reports, allow_nan=False).replace('<', r'\u003c')
    (ROOT / 'dashboard.html').write_text(template.replace('/*DATA*/', payload), encoding='utf-8')
    for row in reports['summary']:
        print(f"{row['role']}: top three by count {row['top3_by_count']:.2f}% "
              f"vs. by rate {row['top3_by_rate']:.2f}%")
    print('Open dashboard.html in your browser.')


if __name__ == '__main__':
    main()
