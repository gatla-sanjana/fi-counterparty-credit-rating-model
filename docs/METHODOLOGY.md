# Methodology note

## Purpose
This project builds an illustrative internal scorecard that grades 15 large banks by credit risk, the kind of first-pass screen an analyst might use when reviewing financial-institution (FI) counterparties. It is a learning project and is not an official credit rating.

## Data
- 15 banks across India, Europe, the UK and the US, using FY2024 results (HDFC Bank and Axis Bank use FY2025).
- Inputs: NPL/NPA ratio, CET1 capital ratio, total assets and net profit, taken from each bank's published results. Source links and a verification note for every bank are in `data/banks_data.csv`.
- Amounts in other currencies are converted to USD approximately. The same rate is used for assets and profit, so return on assets is not affected.

## Metrics and why
| Metric | Weight | What it tells us |
|---|---|---|
| NPL / NPA ratio | 40% | Asset quality: how much of the loan book is in trouble |
| CET1 ratio | 40% | Capital strength: the buffer available to absorb losses |
| Return on assets | 20% | Profitability: the ability to build capital from earnings |

CET1 is used for every bank because it is reported on a common basis across jurisdictions, unlike "total capital", which differs by country.

## Scoring
Each metric earns 0 to 4 points against four cut-off values. The score is the weighted sum, scaled to 100. Grades: 75 or more = Grade 1 (very low risk), 55 to 74 = Grade 2, 35 to 54 = Grade 3, below 35 = Grade 4 (high risk). All cut-offs and weights are set by judgement and can be edited in the Methodology sheet of `rating_report.xlsx`.

## Results
Grade 1: HDFC Bank, JPMorgan Chase, Axis Bank. Grade 2: six banks. Grade 3: four banks. Grade 4: Deutsche Bank and State Bank of India. Grades are relative to this sample of 15 banks.

## Limitations
- NPL definitions differ between banks (Gross NPA, NPL, NPE, Stage 3, non-accrual), so asset quality is not perfectly comparable.
- Only three quantitative factors. A real FI credit assessment also considers liquidity and funding, country risk, ownership and government support, business model and governance.
- Cut-offs and weights are judgement-based, and a small change can move a bank to a different grade.
- The model has not been back-tested against defaults or compared with published agency ratings.

## Possible next steps
1. Compare the internal grades with public agency ratings and explain differences.
2. Test how stable the ranking is when thresholds and weights change.
3. Add liquidity and country-risk factors.

## How AI tools were used
An AI assistant helped with data lookup, drafting the code and structuring the documentation. The scorecard design, the data checks against company reports and the final review were done by me, and I take responsibility for the content.
