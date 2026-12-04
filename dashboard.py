"""Generate a local DCMS dashboard with links to the source PDFs."""

import argparse
from html import escape
from pathlib import Path
from tempfile import mkdtemp
import webbrowser

from dashboard_data import RESTATED, amount, department_series, load_outturn, year_on_year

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
small { display: block; color: #435957; margin-top: .25rem; }
meter { display: block; width: 100%; min-width: 8rem; height: 1.1rem; }
"""


def financial_year(year):
    return year.replace("-", "–")


def change_text(current, prior, reason=None):
    pounds, percent, note = year_on_year(current, prior, reason)
    if pounds is None:
        return f"Unavailable<small>{escape(note)}</small>"
    percentage = f"{percent:+.2f}%" if percent is not None else "percentage unavailable"
    detail = f"<small>{escape(note)}</small>" if note else ""
    return f"{pounds:+,}m · {percentage}{detail}"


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
            f'<td>£{value:,}m{note}</td><td>{change}</td>'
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
<main>{overview(rows)}</main>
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
