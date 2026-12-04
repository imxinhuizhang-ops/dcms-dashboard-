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
