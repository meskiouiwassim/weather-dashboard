"""Tests use a saved sample response, so they work offline. Run: python -m unittest"""
import unittest
from datetime import date

from weather import parse_forecast, pick_place, rain_verdict

SAMPLE = {
    "daily": {
        "time": ["2026-12-12", "2026-12-13"],
        "temperature_2m_max": [9.1, 7.4],
        "temperature_2m_min": [2.0, 1.3],
        "precipitation_probability_max": [80, None],
    }
}


class TestWeather(unittest.TestCase):
    def test_parse_forecast(self):
        days = parse_forecast(SAMPLE)
        self.assertEqual(len(days), 2)
        self.assertEqual(days[0], {"date": date(2026, 12, 12), "high": 9.1, "low": 2.0, "rain": 80})

    def test_missing_rain_counts_as_zero(self):
        self.assertEqual(parse_forecast(SAMPLE)[1]["rain"], 0)

    def test_rain_verdict(self):
        self.assertEqual(rain_verdict(85), "bring an umbrella")
        self.assertEqual(rain_verdict(50), "maybe")
        self.assertEqual(rain_verdict(10), "nope")

    def test_pick_place_prefers_exact_name(self):
        results = [
            {"name": "Comoros", "country": "Comoros"},
            {"name": "Como", "country": "Italy"},
            {"name": "Como", "country": "United States"},
        ]
        self.assertEqual(pick_place(results, "Como")["country"], "Italy")
        self.assertEqual(pick_place(results, "Como", "united")["country"], "United States")


if __name__ == "__main__":
    unittest.main()
