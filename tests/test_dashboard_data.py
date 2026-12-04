from decimal import Decimal
import unittest

from dashboard_data import TOTAL, department_series, load_outturn, year_on_year


def row(value):
    return {"amount_m": value}


class ChangeTests(unittest.TestCase):
    def test_changes(self):
        for current, prior, pounds, percent in (
            ("100", "80", 20, 25),
            ("80", "100", -20, -20),
            ("10", "0", 10, None),
            ("10", "-5", 15, None),
            ("1.004", "1.003", Decimal("0.001"), Decimal("0.1") / Decimal("1.003")),
        ):
            with self.subTest(current=current, prior=prior):
                result = year_on_year(row(current), row(prior))
                self.assertEqual(result[:2], (pounds, percent))
                self.assertEqual(bool(result[2]), percent is None)

    def test_missing_and_incomparable(self):
        for prior, reason in ((row(""), None), (row("80"), "Remit changed")):
            with self.subTest(prior=prior, reason=reason):
                pounds, percent, explanation = year_on_year(row("100"), prior, reason)
                self.assertEqual((pounds, percent), (None, None))
                self.assertTrue(explanation)

    def test_restated_comparator(self):
        records = load_outturn()
        totals = department_series(records)
        pounds, _, _ = year_on_year(totals["2023-24"], totals["2022-23"])
        self.assertEqual(pounds, Decimal("-291.500"))
        self.assertNotEqual(totals["2022-23"], records[TOTAL, "2022-23"])


class ReconciliationTests(unittest.TestCase):
    def test_subtotal_components_are_not_counted_twice(self):
        from dashboard_data import reconciliation

        year = "2024-25"
        rows = {
            (TOTAL, year): row("120"),
            ("Arts, Culture and Libraries", year): row("100"),
            ("Libraries", year): row("20"),
            ("Sports", year): row("15"),
            ("Tourism", year): row(""),
        }
        self.assertEqual(reconciliation(rows, year), (115, 5))

    def test_each_annual_reconciliation_uses_the_original_scope(self):
        from dashboard_data import reconciliation

        rows = load_outturn()
        for year in department_series(rows):
            area_sum, residual = reconciliation(rows, year)
            self.assertEqual(area_sum + residual, Decimal(rows[TOTAL, year]["amount_m"]))
