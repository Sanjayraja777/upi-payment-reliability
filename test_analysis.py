"""Regression checks plus independent calculations from the snapshot."""
import tempfile
import unittest
from pathlib import Path

from analyze import SOURCE, analyze, read_data


class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports = analyze()

    def test_weighted_rates(self):
        for s in self.reports['summary']:
            rows = [r for r in read_data() if r[0] == s['role']]
            self.assertEqual(len(rows), 50)
            for index, key in enumerate(('approval_pct','business_pct','technical_pct'), 4):
                expected = sum(r[3]*r[index] for r in rows) / sum(r[3] for r in rows)
                self.assertAlmostEqual(s[key], expected)

    def test_two_independent_rankings(self):
        for s in self.reports['summary']:
            rows = [r for r in read_data() if r[0] == s['role']]
            counts = {r[2]: r[3]*r[6]/100 for r in rows}
            for key, metric in [('top3_by_count', lambda r: counts[r[2]]),
                                ('top3_by_rate', lambda r: r[6])]:
                top = sorted(rows, key=metric, reverse=True)[:3]
                self.assertAlmostEqual(s[key], 100*sum(counts[r[2]] for r in top)/sum(counts.values()))

    def test_coverage_for_every_list_size(self):
        for role in ('Remitter','Beneficiary'):
            rows = [r for r in self.reports['ranked'] if r['role'] == role]
            rate_rows = sorted(rows,key=lambda r:r['rate_rank'])
            for i, r in enumerate(rows, 1):
                self.assertAlmostEqual(r['coverage_by_count'],sum(x['share_pct'] for x in rows[:i]))
                by_rate = sum(x['share_pct'] for x in rate_rows[:i])
                self.assertAlmostEqual(rate_rows[i-1]['coverage_by_rate'],by_rate)
                self.assertGreaterEqual(r['coverage_by_count'] + 1e-8, by_rate)
            self.assertAlmostEqual(rows[-1]['coverage_by_count'],100)

    def test_snapshot(self):
        s = {r['role']: r for r in self.reports['summary']}
        self.assertAlmostEqual(s['Remitter']['volume_m'],20779.42)
        self.assertAlmostEqual(s['Beneficiary']['volume_m'],19801.02)
        self.assertAlmostEqual(s['Remitter']['declines_m'],112.820682)
        self.assertEqual(len(self.reports['paired']),46)
        self.assertEqual(len(set(r['member'] for r in self.reports['paired'])),46)

    def test_invalid_inputs(self):
        text = SOURCE.read_text(encoding='utf-8')
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp)/'bad.csv'
            for corrupted in (text.replace('93.66','81.66',1), text.replace('5368.74','nan',1),
                              text + text.splitlines()[1] + '\n', '\n'.join(text.splitlines()[:-1])):
                bad.write_text(corrupted,encoding='utf-8')
                with self.assertRaises(ValueError):
                    read_data(bad)


if __name__ == '__main__':
    unittest.main()
