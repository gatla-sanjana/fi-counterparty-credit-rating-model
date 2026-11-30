# Code walkthrough: `score_banks.py`

A plain-language guide to what each part of the script does, with a worked example and exercises.

## The idea in one sentence
The script gives every bank points for three things (asset quality, capital strength, profitability), adds them into a score out of 100, turns the score into a grade from 1 to 4, and saves the results to an Excel report and a CSV file.

## Part 1 - Imports
`pandas` reads and calculates on tables of data. `openpyxl` builds the Excel file. Nothing else is needed.

## Part 2 - The rules (constants at the top)
```python
NPL_UPPER  = [1.0, 1.5, 2.5, 3.5]   # lower NPL is better
CAP_LOWER  = [16, 14, 12.5, 11]     # higher CET1 is better
ROA_LOWER  = [1.5, 1.0, 0.6, 0.3]   # higher ROA is better
WEIGHTS    = {"npl": 40, "cap": 40, "roa": 20}
GRADE_CUTS = [75, 55, 35]
```
- Each list holds four cut-off values. A bank earns 4 points for beating the first cut-off, 3 for the second, 2 for the third, 1 for the fourth and 0 otherwise.
- The weights say how much each metric counts: 40% asset quality, 40% capital, 20% profitability.
- The grade cut-offs turn the final score into a grade: 75 or more is Grade 1, 55 or more is Grade 2, 35 or more is Grade 3, otherwise Grade 4.
- All the judgement lives here. Changing these numbers changes every result.

## Part 3 - The two helper functions
`pts_low_is_good(x, cuts)` is for NPL, where a smaller number is better. It walks down the list and returns 4 for the first cut-off that `x` is below, then 3, and so on.

`pts_high_is_good(x, cuts)` is for CET1 and ROA, where a bigger number is better. It returns 4 if `x` reaches the first cut-off, and so on.

`grade(score)` looks at the grade cut-offs and returns the matching label.

## Part 4 - Building the table
```python
df = pd.read_csv("data/banks_data.csv")
df["ROA_Percent"] = df.Net_Profit_Bn / df.Total_Assets_Bn * 100
```
This reads the bank data, then adds ROA (return on assets) = profit divided by assets, as a percentage. The script then creates `NPL_Pts`, `CET1_Pts` and `ROA_Pts` columns with the helper functions, computes `Score`, sorts the banks from best to worst, and saves `data/scored_banks.csv`.

## Worked example: HDFC Bank
| Input | Value | Points |
|---|---|---|
| NPL ratio | 1.33% | 3 (not below 1.0, but below 1.5) |
| CET1 ratio | 17.2% | 4 (at least 16) |
| ROA | 1.72% | 4 (at least 1.5) |

Score = 40 x 3/4 + 40 x 4/4 + 20 x 4/4 = 30 + 40 + 20 = **90** -> Grade 1.
## Questions an interviewer might ask
- Why these three metrics, and what is missing (liquidity, funding, country risk, ownership support)?
- Why are NPL ratios not perfectly comparable between banks?
- How would you test whether the grades are sensible (for example, compare with published agency ratings)?
- How sensitive are the results to your thresholds?
