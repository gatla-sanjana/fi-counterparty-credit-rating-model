# FI Counterparty Credit Rating Model

An illustrative internal scorecard that grades 15 large banks (India, Europe, UK, US) on asset quality, capital strength and profitability, using public annual-report data. Built to practise financial-institution (FI) credit risk analysis.

> **Learning project. The grades are an internal, relative scorecard, not official credit ratings (not S&P, Moody's or Fitch).**

## What it does
1. Reads bank data from `data/banks_data.csv`. Every row has a source URL and a `Data_Check` note describing what was verified.
2. Scores each bank 0-100 with transparent rules (below).
3. Maps scores to Internal Grades 1 (very low risk) to 4 (high risk).
4. Writes `rating_report.xlsx` (Excel formulas; thresholds editable on the Methodology sheet) and `data/scored_banks.csv`.

A companion project, **fi-credit-risk-dashboard**, visualises the results.

## Method
| Metric | Weight | Points (0-4) |
|---|---|---|
| NPL / NPA ratio (lower is better) | 40 | below 1.0% = 4, 1.5% = 3, 2.5% = 2, 3.5% = 1, else 0 |
| CET1 capital ratio (higher is better) | 40 | 16%+ = 4, 14% = 3, 12.5% = 2, 11% = 1, else 0 |
| ROA = net profit / total assets (higher is better) | 20 | 1.5%+ = 4, 1.0% = 3, 0.6% = 2, 0.3% = 1, else 0 |

Score = sum of (weight x points / 4). Grade 1 if score is 75 or more, Grade 2 if 55 or more, Grade 3 if 35 or more, otherwise Grade 4.

## Results
Grade 1: HDFC Bank, JPMorgan Chase, Axis Bank. Grade 2: six banks. Grade 3: four banks. Grade 4: Deutsche Bank and State Bank of India (low capital and weaker asset quality or profitability on these inputs). Average score 58.3.

## Data and verification
All four scoring inputs (NPL ratio, CET1 ratio, total assets, net profit) for all 15 banks were checked against company annual or quarterly results. The `Data_Check` column records how, including where a ratio was computed (Deutsche Bank Stage 3 ratio = EUR 15.6bn / EUR 485bn) or taken from a secondary summary (HSBC, Barclays). Euro amounts use ~1.08 USD/EUR, sterling ~1.27, rupees at the fiscal-year rate: approximate, but the same rate is used for assets and profit so ROA is unaffected.

## Limitations (please read)
- Small sample of 15 large banks; grades are relative to this sample only.
- "NPL" definitions differ: Gross NPA (India), NPL, NPE, Stage 3, non-accrual. They are not perfectly comparable.
- Reporting year differs slightly (HDFC and Axis are FY2025, the rest FY2024). Capital uses CET1 for every bank.
- Simple three-factor model with judgement-based thresholds; it has not been back-tested or validated, and results are sensitive to the thresholds chosen.

## Skills demonstrated
- **Python (pandas):** data loading, calculation, scoring logic (`score_banks.py`)
- **SQL:** 8 queries with aggregation, subqueries, JOIN and a window function (`sql/queries.sql`)
- **Excel:** formula-driven report with an editable methodology sheet (`rating_report.xlsx`)
- **Credit-risk analysis:** asset quality, capital and profitability metrics for banks, with documented limitations
- **AI tools:** used to speed up lookup and drafting; how is described in `docs/METHODOLOGY.md`

## Run it
```
pip install -r requirements.txt
python score_banks.py          # builds rating_report.xlsx and data/scored_banks.csv
python sql/run_queries.py      # runs the SQL analysis
```

## Files
`score_banks.py` | `rating_report.xlsx` | `data/` (input and scored output) | `sql/` (queries, runner, sample output) | `docs/` (methodology note, code walkthrough)
