"""Compare CSV outturn with published NAO DCMS overviews.

Source: https://www.nao.org.uk/wp-content/uploads/2026/01/DCMSBBC-2024-25.pdf#page=8
Printed page 8 gives both annual totals, the decrease and its percentage.
Earlier sources:
https://www.nao.org.uk/wp-content/uploads/2024/12/culture-media-sport-bbc-overview-2023-24.pdf#page=10
https://www.nao.org.uk/wp-content/uploads/2024/01/dcms-departmental-overview-2022-23.pdf#page=7
See pm/sometime-soon/17-nao-category-differences.md for unmatched categories.
"""

import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import unittest


CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "outturn.csv"
NAO_TOTALS_M = {"2023-24": Decimal("7899"), "2024-25": Decimal("7640")}
NAO_DECREASE_M = Decimal("259")
NAO_DECREASE_PCT = Decimal("3.3")


class NaoOutturnTests(unittest.TestCase):
    def setUp(self):
        with CSV_PATH.open(encoding="utf-8", newline="") as stream:
            self.rows = list(csv.DictReader(stream))
        self.totals = {}
        for year in NAO_TOTALS_M:
            matches = [row for row in self.rows
                       if row["year"] == year and row["area"] == "Total outturn"]
            self.assertEqual(len(matches), 1, f"Expected one total for {year}")
            self.totals[year] = Decimal(matches[0]["amount_m"])

    def test_department_totals(self):
        for year, published in NAO_TOTALS_M.items():
            with self.subTest(year=year):
                actual = self.totals[year].quantize(Decimal("1"), ROUND_HALF_UP)
                self.assertEqual(actual, published)

    def test_department_decrease_in_pounds(self):
        decrease = self.totals["2023-24"] - self.totals["2024-25"]
        self.assertEqual(decrease.quantize(Decimal("1"), ROUND_HALF_UP),
                         NAO_DECREASE_M)

    def test_department_decrease_in_percent(self):
        prior = self.totals["2023-24"]
        decrease_pct = (prior - self.totals["2024-25"]) / prior * 100
        self.assertEqual(decrease_pct.quantize(Decimal("0.1"), ROUND_HALF_UP),
                         NAO_DECREASE_PCT)

    def test_2022_23_original_total(self):
        original, = [row for row in self.rows if row["year"] == "2022-23"
                     and row["area"] == "Total outturn"]
        self.assertEqual(Decimal(original["amount_m"]).quantize(Decimal("1"), ROUND_HALF_UP),
                         Decimal("8485"))

    def test_2022_23_restated_total_and_following_percentage(self):
        restated, = [row for row in self.rows if row["year"] == "2022-23"
                     and row["area"] == "Total outturn (restated)"]
        prior = Decimal(restated["amount_m"])
        decrease_pct = (prior - self.totals["2023-24"]) / prior * 100
        self.assertEqual(prior.quantize(Decimal("1"), ROUND_HALF_UP), Decimal("8190"))
        self.assertEqual(decrease_pct.quantize(Decimal("0.1"), ROUND_HALF_UP),
                         Decimal("3.6"))

    def test_2023_24_decrease_at_published_total_precision(self):
        # The NAO headline agrees with the difference of its whole-million
        # totals. Subtracting the exact CSV totals first gives £291.500m.
        restated, = [row for row in self.rows if row["year"] == "2022-23"
                     and row["area"] == "Total outturn (restated)"]
        prior = Decimal(restated["amount_m"]).quantize(Decimal("1"), ROUND_HALF_UP)
        current = self.totals["2023-24"].quantize(Decimal("1"), ROUND_HALF_UP)
        self.assertEqual(prior - current, Decimal("291"))
