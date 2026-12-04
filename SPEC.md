# DCMS spending dashboard specification

The DCMS finance team uses the dashboard to brief senior officials deciding how to allocate next year’s budget across business areas. The briefing identifies where spending increased or decreased and how much each area contributed to the overall movement. The dashboard carries the presenter’s agreed name.

## What the dashboard must show

- A department-wide spending trend and a business-area breakdown. Start with financial years 2022–23, 2023–24 and 2024–25, using the DCMS Annual Report and Accounts. Show which financial years each view covers.
- An overview showing total spending for each year, followed by a table with rows for museums and galleries, heritage, arts, libraries, broadcasting and other areas supported by the source. Provide a way to select an area and follow its spending across years. Show where an area sits within a broader reported category when a standalone figure is unavailable.
- Reported spending in nominal pounds, with the units and accounting basis displayed. Show year-on-year change in pounds and percent wherever a comparable prior year exists and the percentage has a positive baseline. Calculate percentage change as (current year minus prior year) divided by prior year, using the underlying figures before display rounding.
- An explanation of how the business-area figures relate to the department-wide total. Show any unallocated amounts or reconciliation items separately and label any difference that cannot be explained from the source. Use a prior-year comparator restated on the same basis when the accounts provide one, and identify the restatement alongside the comparison.
- A source reference for each figure, including the report year, table or note, and page. Make the definitions of spending, business-area groupings and year-on-year change accessible from the dashboard.

## What the dashboard must never do

- Present historical spending as a forecast, a proposed allocation or a recommended budget decision.
- Mix budget plans with actual spending or combine amounts drawn from different accounting bases in a single comparison.
- Count a business-area subtotal and its component rows twice, or use an unexplained difference as an estimate for an area.
- Treat missing or suppressed figures as zero, calculate percentage change from a zero or negative baseline, or calculate a change across years that cannot be put on a comparable basis.
- Imply that an increase or decrease establishes a cause or measures how well an area performed.

## Acceptance checks

Check: On open, the dashboard identifies DCMS, displays the agreed presenter name and shows the department-wide spending trend for 2022–23 to 2024–25, with financial years and units visible.

Check: The business-area view accounts for museums and galleries, heritage, arts, libraries and broadcasting. Other reported areas appear by name or in a documented grouping. Selecting one area shows its reported spending across the available years and identifies any gaps.

Check: For a test case where comparable spending rises from £80m to £100m, the dashboard shows +£20m and +25%. For the reverse comparison, it shows −£20m and −20%.

Check: For a comparison from £0m to £10m, the dashboard shows +£10m and explains why percentage change is unavailable. A missing comparator displays as missing, with both change fields unavailable. A break in comparability also makes both changes unavailable and carries an explanation.

Check: For each year, add the displayed business-area amounts and reconciliation items using the underlying values. The result matches the reported department-wide total or the dashboard shows the remaining difference and labels it as unexplained.

Check: Pick a department total and a business-area figure and trace each to the stated report, table or note, and page. For a comparison using a restated prior year, verify the calculation against the restated figure and confirm that the restatement is visible.

Check: Review the dashboard headings, figures and annotations. They describe historical actual spending and its movement without presenting forecasts, recommended allocations, causal claims or performance judgments.

## Exercise 3 acceptance results

- Opening view. Generated HTML identifies DCMS, shows the three financial years, reports nominal £m on the SOPS basis and accepts the presenter name. The agreed name remains pending.
- Business areas. The area table and selectable histories cover the required categories. The HTML fixture preserves a missing middle year and suppresses changes across it.
- Movement. Automated fixtures cover the £80m/£100m comparisons, zero and negative baselines, missing figures, different scopes, and the use of the restated comparator.
- Reconciliation. Each original department total is shown with its area roll-up and residual. Tests verify the arithmetic for all three years and that component rows are counted once.
- Sources. Tests check that linked PDFs exist and that the printed and physical pages resolve correctly for the restated total and representative 2024–25 figures.
- Briefing language. The dashboard headings and explanatory text describe historical actual outturn and observed change.
