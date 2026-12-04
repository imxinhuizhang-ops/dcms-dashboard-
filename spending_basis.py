"""DCMS spending basis and record examples.

Run from the project folder with python3 spending_basis.py. The output is JSON.

Use historical actual net outturn on the Statement of Outturn against
Parliamentary Supply (SOPS) basis. Department totals include resource and
capital, DEL and AME, and voted and non-voted amounts. Express every amount
in nominal GBP millions. Convert source £000 to £m exactly. Preserve the
precision published by the source, including whole £m for chart figures.
Budget plans, estimates and forecast amounts are outside this format.

Each record has an observation year, category, optional parent category,
amount, unit, basis, reporting scope, availability, and a source (report
year, PDF filename, printed page, and table or chart). Amounts are decimal
strings to preserve precision. A reported zero is "0". A missing or
suppressed amount is null with the corresponding availability status.

A restated prior-year figure has the observation year it measures and the
later source report year that published it. Its comparator_for field names
the current year it can accompany. Keep it alongside the original record.
Compare matching categories, accounting bases and verified reporting scopes
only. A comparability_break records why the original scope cannot be used
for a particular comparison. A matching category name alone is insufficient.
"""

import csv
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
BASIS = "SOPS historical actual net outturn"


def example_records():
    with (DATA / "outturn.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))

    original = next(row for row in rows
                    if row["year"] == "2022-23" and row["area"] == "Total outturn")
    missing = next(row for row in rows
                   if row["year"] == "2022-23" and row["area"] == "Libraries")
    comparator = next(row for row in rows
                      if row["year"] == "2022-23" and row["area"] == "Total outturn (restated)")

    common = {
        "financial_year": "2022-23",
        "units": "GBP million, nominal",
        "accounting_basis": BASIS,
        "reporting_scope": "DCMS before the transfer of functions to DSIT",
        "comparator_for": None,
        "comparability_break": None,
    }
    total = {
        **common,
        "category": "Total outturn",
        "parent_category": None,
        "amount": original["amount_m"],
        "availability": "reported",
        "source": {
            "report_year": original["year"],
            "report": original["source_report"],
            "table": "SOPS Summary of Resource and Capital Outturn",
            "page": int(original["page"]),
        },
        "comparability_break": (
            "The original scope includes functions transferred to DSIT. "
            "Use the published restatement for comparison with 2023-24."
        ),
    }
    libraries = {
        **common,
        "category": missing["area"],
        "parent_category": "Arts, Culture and Libraries",
        "amount": missing["amount_m"] or None,
        "availability": "missing",
        "source": {
            "report_year": missing["year"],
            "report": missing["source_report"],
            "table": "Outturn by business area",
            "page": int(missing["page"]),
        },
    }
    restated = {
        **total,
        "amount": comparator["amount_m"],
        "reporting_scope": "DCMS after the transfer of functions to DSIT",
        "comparator_for": "2023-24",
        "comparability_break": None,
        "source": {
            **total["source"],
            "report_year": "2023-24",
            "report": comparator["source_report"],
            "page": int(comparator["page"]),
        },
    }
    return {
        "published_examples": [total, libraries, restated],
        "format_examples_only": {
            "reported_zero": {"amount": "0", "availability": "reported"},
            "suppressed": {"amount": None, "availability": "suppressed"},
        },
    }


if __name__ == "__main__":
    print(json.dumps(example_records(), indent=2))
