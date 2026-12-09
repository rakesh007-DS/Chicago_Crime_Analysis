"""Preserve Chi's original dashboard and check the new offline map."""
import ast
import json
from pathlib import Path
import unittest

from dashboards import weather


class WeatherDashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.crimes = weather.remove_incomplete_days(weather.load_and_clean_data(weather.ROOT / 'data/chicago_crimes.csv'))

    def test_original_functions_preserved(self):
        notebook = json.loads((weather.ROOT / 'notebooks/03_weather_and_dashboard.ipynb').read_text())
        original = {}
        for idx in (1, 2, 4, 8, 12, 14):
            for node in ast.parse(''.join(notebook['cells'][idx]['source'])).body:
                if isinstance(node, ast.FunctionDef):
                    original[node.name] = ast.dump(node, include_attributes=False)
        actual = {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(Path(weather.__file__).read_text()).body if isinstance(node, ast.FunctionDef)}
        for name, definition in original.items():
            self.assertEqual(actual[name], definition, name)

    def test_density_counts(self):
        self.assertEqual(len(self.crimes), 229278)
        selected = self.crimes.loc[self.crimes['PRIMARY DESCRIPTION'].eq('THEFT')]
        for records in (self.crimes, selected):
            fig = weather.offline_density_map(records)
            self.assertEqual(sum(fig.data[1].customdata), len(records))

    def test_app(self):
        app = weather.create_app()
        self.assertEqual(app.server.test_client().get('/').status_code, 200)
        self.assertEqual(len(app.callback_map), 1)


if __name__ == '__main__':
    unittest.main()
