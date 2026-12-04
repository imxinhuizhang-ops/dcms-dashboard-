"""Generate a local DCMS dashboard with links to the source PDFs."""

import argparse
from html import escape
from pathlib import Path
from tempfile import mkdtemp
import webbrowser

from dashboard_data import (
    AREA_PARENT, DATA, RESTATED, TOTAL, amount, area_comparability, business_areas,
    department_series, load_outturn, reconciliation, year_on_year,
)

STYLE = """
:root { color-scheme: light; font-family: system-ui, sans-serif; color: #172e33;
        background: #f5f7f4; }
body { max-width: 75rem; margin: auto; padding: 3rem clamp(1rem, 4vw, 3rem); }
header { border-top: .4rem solid #176052; padding: 1rem 0; }
h1 { font-size: clamp(2rem, 5vw, 3.5rem); margin: .2rem 0; letter-spacing: -.04em; }
h2 { margin-top: 2rem; }
p { line-height: 1.55; }
a { color: #145848; text-underline-offset: .18em; }
.scroll { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; background: white; }
th, td { text-align: left; padding: .7rem .85rem; border-bottom: 1px solid #d5dfd8;
         vertical-align: top; font-variant-numeric: tabular-nums; }
thead th, tfoot th, tfoot td { background: #e6efe9; }
.movement { margin-top: .55rem; }
small { display: block; color: #435957; margin-top: .25rem; }
details { background: white; border-bottom: 1px solid #d5dfd8; padding: .65rem .85rem; }
summary { cursor: pointer; font-weight: 600; }
meter { display: block; width: 100%; min-width: 8rem; height: 1.1rem; }
"""


def financial_year(year):
    return year.replace("-", "–")


def source_link(row, label=None):
    report = row["source_report"]
    restated = row["area"] == RESTATED
    report_year = "2023-24" if restated else row["year"]
    table = ("SOPS summary of resource and capital outturn"
             if row["area"] in (TOTAL, RESTATED) else "Outturn by business area")
    printed_page = int(row["page"])
    # The 2024–25 PDF's printed folio starts one ahead of its physical page.
    pdf_page = printed_page - int(report_year == "2024-25")
    url = (DATA / "originals" / report).as_uri() + f"#page={pdf_page}"
    citation = f"{financial_year(report_year)} accounts · {table} · p. {printed_page}"
    text = escape(label or citation)
    accessible = escape(f"{label}: {citation}" if label else citation)
    return f'<a href="{escape(url)}" title="{escape(citation)}" aria-label="{accessible}">{text}</a>'


def change_text(current, prior, reason=None):
    pounds, percent, note = year_on_year(current, prior, reason)
    if pounds is None:
        return f"Unavailable<small>{escape(note)}</small>"
    percentage = f"{percent:+.2f}%" if percent is not None else "percentage unavailable"
    detail = f"<small>{escape(note)}</small>" if note else ""
    return (
        f"{pounds:+,}m · {percentage}{detail}"
        f'<small>{source_link(current, "Current source")} · {source_link(prior, "Prior source")}</small>'
    )


def overview(rows):
    series = department_series(rows)
    peak = max(amount(row) for row in series.values())
    entries = []
    prior = None
    for year, row in series.items():
        value = amount(row)
        change = change_text(row, prior) if prior else "—"
        note = ""
        if row["area"] == RESTATED:
            note = "<small>Restated to the post-transfer DCMS remit.</small>"
        elif prior and prior["area"] == RESTATED:
            note = "<small>Change uses the restated prior year.</small>"
        entries.append(
            f'<tr><th scope="row">{financial_year(year)}</th>'
            f'<td>£{value:,}m{note}<small>{source_link(row)}</small></td><td>{change}</td>'
            f'<td><meter min="0" max="{peak}" value="{value}" '
            f'aria-label="{financial_year(year)} total outturn"></meter></td></tr>'
        )
        prior = row
    return """
        <section aria-labelledby="total">
        <h2 id="total">Department-wide spending</h2>
        <div class="scroll"><table>
        <thead><tr><th>Financial year</th><th>Actual outturn</th>
        <th>Change from prior year (£m · %)</th><th>Relative outturn</th></tr></thead>
        <tbody>
    """ + "".join(entries) + "</tbody></table></div></section>"


def area_label(area):
    parent = AREA_PARENT.get(area)
    return escape(area) + (f"<small>Included in {escape(parent)}</small>" if parent else "")


def area_cells(rows, area, years):
    cells = []
    prior = None
    for year in years:
        row = rows[area, year]
        value = amount(row)
        displayed = f"£{value:,}m" if value is not None else "Not reported separately"
        change = change_text(row, prior, area_comparability(area, prior["year"])) if prior else ""
        source = f'<small>{source_link(row)}</small>'
        movement = f'<div class="movement">{change}</div>' if change else ""
        cells.append(f"<td>{displayed}{source}{movement}</td>")
        prior = row
    return cells


def breakdown(rows):
    years = tuple(department_series(rows))
    headings = "".join(f'<th scope="col">{financial_year(year)}</th>' for year in years)
    entries = "".join(
        f'<tr><th scope="row">{area_label(area)}</th>{"".join(area_cells(rows, area, years))}</tr>'
        for area in business_areas(rows)
    )
    annual = [reconciliation(rows, year) for year in years]
    published = [amount(rows[TOTAL, year]) for year in years]
    categories = business_areas(rows)
    totals = [source_link(rows[TOTAL, year]) for year in years]
    charts = [source_link(rows[categories[0], year]) for year in years]
    foot = "".join(
        f'<tr><th scope="row">{label}</th>'
        + "".join(f"<td>£{value:,}m<small>{source}</small></td>"
                  for value, source in zip(values, sources)) + "</tr>"
        for label, values, sources in (
            ("Sum of reported areas", [total for total, _ in annual], charts),
            ("Unexplained difference", [residual for _, residual in annual],
             [f"{chart}<br>{total}" for chart, total in zip(charts, totals)]),
            ("Department total as originally reported", published, totals),
        )
    )
    return f'''
        <section aria-labelledby="areas">
        <h2 id="areas">Spending by business area</h2>
        <p>Nominal £m on the SOPS basis. Changes compare consecutive financial years
        where a comparable prior figure is available.</p>
        <p>Compare signed area changes with the department change above. Area movements
        alone cannot explain the full change where coverage or allocations are unverified.</p>
        <div class="scroll"><table>
        <thead><tr><th scope="col">Area</th>{headings}</tr></thead>
        <tbody>{entries}</tbody><tfoot>{foot}</tfoot>
        </table></div>
        <p>Area figures are published to whole £m. The reconciliation uses the original
        department total for each year to match the scope of that year’s area chart.
        Arts and Libraries are represented within the combined row.
        The residual is the published total minus the sum of reported areas.</p>
        </section>
    '''

def area_history(rows):
    years = tuple(department_series(rows))
    panels = []
    for area in business_areas(rows):
        history = "".join(
            f'<tr><th scope="row">{financial_year(year)}</th>{cell}</tr>'
            for year, cell in zip(years, area_cells(rows, area, years))
        )
        panels.append(f'''
            <details name="area-history">
            <summary>{escape(area)}</summary>
            <p>{area_label(area)}</p>
            <table><thead><tr><th>Financial year</th>
            <th>Actual outturn and change (£m · %)</th></tr></thead>
            <tbody>{history}</tbody></table>
            </details>
        ''')
    return (
        '<section aria-labelledby="history"><h2 id="history">Explore an area</h2>'
        '<p>Choose an area to see nominal £m and year-on-year change on the SOPS basis.</p>'
        + "".join(panels) + "</section>"
    )


def render_dashboard(rows, presenter):
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DCMS spending dashboard</title>
<style>{STYLE}</style>
<body>
<header>
<h1>DCMS spending dashboard</h1>
<p>2022–23 to 2024–25 · Historical actual net outturn · Nominal £m</p>
<p>Statement of Outturn against Parliamentary Supply (SOPS) basis</p>
<p>Presenter: {escape(presenter)}</p>
</header>
<main>{overview(rows)}{breakdown(rows)}{area_history(rows)}<section aria-labelledby="definitions">
<h2 id="definitions">Definitions</h2>
<dl>
<dt>Spending</dt><dd>Historical net resource and capital outturn, including voted
and non-voted spending under DEL and AME, in pounds of the year reported.</dd>
<dt>Business areas</dt><dd>Groupings in the annual reports’ business-area charts.
Arts and Libraries sit within Arts, Culture and Libraries. A blank amount indicates
that the chart supplies no standalone figure.</dd>
<dt>Year-on-year change</dt><dd>Current actual minus comparable prior actual.
Percentage change divides that difference by the prior amount when it is positive.
Only the displayed percentage is rounded.</dd>
</dl>
</section>
</main>
</body>
</html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--presenter", default="To be confirmed")
    parser.add_argument("--output", type=Path, help="Optional HTML output path")
    parser.add_argument("--no-open", action="store_true", help="Generate HTML without opening it")
    args = parser.parse_args()
    output = args.output or Path(mkdtemp(prefix="dcms-dashboard-")) / "index.html"
    output.write_text(render_dashboard(load_outturn(), args.presenter), encoding="utf-8")
    print(output.resolve())
    if not args.no_open:
        webbrowser.open(output.resolve().as_uri())
