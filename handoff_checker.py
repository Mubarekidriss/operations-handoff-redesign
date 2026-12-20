"""Local intake validation prototype. All supplied requests are synthetic.
Ready means structurally valid for HUMAN REVIEW, never approved to change service.
Run python3 handoff_checker.py. Edit handoff_requests.csv for your own experiments.
No network, third-party packages or system changes.
"""
import csv
import json
from datetime import date
from pathlib import Path

REQUIRED = ('request_id', 'route', 'impact', 'needed_by', 'owner', 'summary')
DEFAULT_REVIEW_DATE = date(2026, 11, 20)


def validate(rows, review_date=DEFAULT_REVIEW_DATE):
    seen = set()
    results = []
    for row in rows:
        clean = {key: str(row.get(key) or '').strip() for key in REQUIRED}
        issues = ['missing_' + key for key in REQUIRED if not clean[key]]
        key = clean['request_id']
        if key and key in seen:
            issues.append('duplicate_id')
        if key:
            seen.add(key)
        if clean['needed_by']:
            try:
                needed_date = date.fromisoformat(clean['needed_by'])
                if review_date is not None and needed_date < review_date:
                    issues.append('past_due_date')
            except ValueError:
                issues.append('invalid_date')
        if clean['impact'] and clean['impact'] not in ('Planned', 'Urgent'):
            issues.append('invalid_impact')
        results.append({**clean, 'issues': issues, 'ready_for_human_review': not issues,
                        'human_escalation_required': clean['impact'] == 'Urgent'})
    return results


def main():
    here = Path(__file__).resolve().parent
    with (here / 'handoff_requests.csv').open(newline='') as f:
        reader = csv.DictReader(f)
        if not set(REQUIRED).issubset(reader.fieldnames or []):
            raise ValueError('CSV headers must include: ' + ', '.join(REQUIRED))
        results = validate(list(reader))
    ready = sum(r['ready_for_human_review'] for r in results)
    report = {'synthetic': True, 'records': len(results), 'ready': ready,
              'needs_correction': len(results) - ready, 'results': results}
    output = here / 'outputs'
    output.mkdir(exist_ok=True)
    (output / 'handoff_results.json').write_text(json.dumps(report, indent=2))
    print(f'SYNTHETIC: {len(results)} records; {ready} ready; {len(results)-ready} need correction.')
    print('Urgent records require human escalation even when fields are incomplete.')
    print('Saved outputs/handoff_results.json')


if __name__ == '__main__':
    main()
