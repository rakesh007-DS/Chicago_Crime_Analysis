"""Regression checks for the final status and filtered charts; run from repo root."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pandas as pd

from mj.website import data, figures


class DashboardRegressionTests(unittest.TestCase):
    def test_notebook_evidence(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notebook.ipynb'
            self.assertEqual(data.notebook_status(path), 'pending')
            path.write_text('broken JSON')
            self.assertEqual(data.notebook_status(path), 'review')
            main = {'cell_type': 'code', 'source': ['results = main()'], 'execution_count': None, 'outputs': []}
            nb = {'nbformat': 4, 'cells': [main]}
            path.write_text(json.dumps(nb))
            self.assertEqual(data.notebook_status(path), 'review')
            main.update(execution_count=1, outputs=[{'output_type': 'stream', 'text': 'complete'}])
            path.write_text(json.dumps(nb))
            self.assertEqual(data.notebook_status(path), 'integrated')
            main['outputs'].append({'output_type': 'error'})
            path.write_text(json.dumps(nb))
            self.assertEqual(data.notebook_status(path), 'review')

    def test_final_deliverable(self):
        rows = data.analysis_status()
        self.assertEqual(rows[-1][2], 'integrated')
        self.assertNotIn('pending', [r[2] for r in rows])
        for row in rows:
            for path, _ in row[3]:
                self.assertTrue((data.ROOT / path).is_file(), path)

    def test_sparse_calendar(self):
        day = pd.Timestamp('2026-01-15')
        one = data.crimes().loc[lambda d: d.DAY.eq(day)].head(1)
        days = data.per_day(one, '2026-01-01', '2026-01-31')
        self.assertEqual(len(days), 31)
        self.assertEqual(days.sum(), 1)
        self.assertEqual(int((days == 0).sum()), 30)
        joined = data.weather_daily(one, '2026-01-01', '2026-01-31')
        self.assertEqual(len(joined), 31)
        self.assertEqual(joined.CRIMES.sum(), 1)
        self.assertEqual(int((joined.CRIMES == 0).sum()), 30)

    def test_forecast_scope(self):
        fc = data.forecast()
        self.assertEqual(len(fc['future']), 30)
        self.assertEqual(fc['metrics']['mae'], 58.2)
        self.assertEqual(fc['metrics']['mape'], 10.1)
        self.assertTrue(any(t.name == 'Prophet forecast' for t in figures.prophet_forecast_figure().data))
        self.assertFalse(any('Prophet' in t.name for t in figures.timeline(data.crimes(), show_forecast_zone=False, include_forecast=False).data))

    def test_full_weather_counts(self):
        w = data.weather_daily(data.crimes(), '2025-11-26', '2026-11-25')
        self.assertEqual(len(w), 363)
        self.assertEqual(w.CRIMES.sum(), 229278)
        self.assertAlmostEqual(data.weather_results()['indicators']['correlation'], 0.72)


if __name__ == '__main__':
    unittest.main()
