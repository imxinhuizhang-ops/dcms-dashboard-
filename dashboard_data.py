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
