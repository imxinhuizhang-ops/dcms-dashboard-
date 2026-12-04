"""Read and compare published DCMS outturn in exact decimal millions."""

import csv
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
TOTAL = "Total outturn"
RESTATED = "Total outturn (restated)"


def load_outturn():
    with (DATA / "outturn.csv").open(newline="", encoding="utf-8") as stream:
        return {(row["area"], row["year"]): row for row in csv.DictReader(stream)}


def department_series(rows):
    return {
        year: rows.get((RESTATED, year), row)
        for (area, year), row in sorted(rows.items()) if area == TOTAL
    }

AREA_PARENT = {
    "Arts": "Arts, Culture and Libraries",
    "Libraries": "Arts, Culture and Libraries",
}


def business_areas(rows):
    return tuple(sorted({area for area, _ in rows} - {TOTAL, RESTATED}))


def area_comparability(area, prior_year):
    if prior_year == "2022-23":
        return "Comparable area figures on the post-transfer remit are unavailable."
    if area == "DCMS Core":
        return "The 2024–25 report includes sector support within Core; comparable allocation is unverified."
    return None


def amount(row):
    return Decimal(row["amount_m"]) if row and row["amount_m"] else None


def year_on_year(current, prior, break_reason=None):
    current_value, prior_value = amount(current), amount(prior)
    if current_value is None or prior_value is None:
        return None, None, "A reported amount is missing."
    if break_reason:
        return None, None, break_reason
    difference = current_value - prior_value
    if prior_value <= 0:
        return difference, None, "Percentage unavailable because the prior amount is zero or negative."
    return difference, difference * 100 / prior_value, None


def reconciliation(rows, year):
    published = amount(rows[TOTAL, year])
    included = (
        amount(rows[area, year]) for area in business_areas(rows)
        if area not in AREA_PARENT and (area, year) in rows
    )
    area_sum = sum((value for value in included if value is not None), Decimal(0))
    return area_sum, published - area_sum
