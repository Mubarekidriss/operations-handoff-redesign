import unittest
from handoff_checker import validate


def request(**changes):
    row = dict(request_id='T1', route='Blue', impact='Planned', needed_by='2026-12-06', owner='Example planner', summary='Synthetic test')
    row.update(changes)
    return row


class HandoffTests(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(validate([request()])[0]['ready_for_human_review'])
    def test_blank(self):
        self.assertIn('missing_owner', validate([request(owner='   ')])[0]['issues'])
    def test_bad_date(self):
        self.assertIn('invalid_date', validate([request(needed_by='2026-02-30')])[0]['issues'])
    def test_duplicate(self):
        self.assertIn('duplicate_id', validate([request(), request()])[1]['issues'])
    def test_impact(self):
        self.assertIn('invalid_impact', validate([request(impact='Maybe')])[0]['issues'])
    def test_urgent_incomplete(self):
        result = validate([request(impact='Urgent', owner='')])[0]
        self.assertTrue(result['human_escalation_required'])
        self.assertFalse(result['ready_for_human_review'])
    def test_multiple_errors(self):
        self.assertEqual(len(validate([request(route='', owner='', needed_by='x')])[0]['issues']), 3)
    def test_known_limit(self):
        # Format and date checks are not business approval; unknown routes and owners still pass.
        self.assertTrue(validate([request(route='Route 999', owner='No such employee')])[0]['ready_for_human_review'])
    def test_same_day_review_date_valid(self):
        self.assertTrue(validate([request(needed_by='2026-11-20')])[0]['ready_for_human_review'])
    def test_past_due_date_rejected(self):
        result = validate([request(needed_by='2026-11-19')])[0]
        self.assertIn('past_due_date', result['issues'])
        self.assertFalse(result['ready_for_human_review'])
    def test_past_due_urgent_still_escalates(self):
        result = validate([request(impact='Urgent', needed_by='2026-11-15')])[0]
        self.assertIn('past_due_date', result['issues'])
        self.assertFalse(result['ready_for_human_review'])
        self.assertTrue(result['human_escalation_required'])
    def test_lowercase_impact_limitation(self):
        # Known limitation: impact validation is case-sensitive, so lowercase 'urgent' does not escalate.
        result = validate([request(impact='urgent')])[0]
        self.assertIn('invalid_impact', result['issues'])
        self.assertFalse(result['human_escalation_required'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
