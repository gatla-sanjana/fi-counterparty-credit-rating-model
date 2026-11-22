"""
FI Counterparty Credit Rating Model
-----------------------------------
Reads data/banks_data.csv, scores each bank with transparent rules and writes:
  - rating_report.xlsx   (Excel formulas, so every grade can be traced)
  - data/scored_banks.csv (scores + grades; used by the dashboard project)

Run:  python score_banks.py
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ---------------------------------------------------------------- rules
# Points 0-4 per metric. Weights add up to 100.
NPL_UPPER  = [1.0, 1.5, 2.5, 3.5]    # lower is better: <1.0 ->4, <1.5 ->3, <2.5 ->2, <3.5 ->1, else 0
CAP_LOWER  = [16, 14, 12.5, 11]      # CET1 %, higher is better: >=16 ->4, >=14 ->3, >=12.5 ->2, >=11 ->1, else 0
ROA_LOWER  = [1.5, 1.0, 0.6, 0.3]    # ROA % = net profit / total assets, higher is better
WEIGHTS    = {"npl": 40, "cap": 40, "roa": 20}
GRADE_CUTS = [75, 55, 35]            # score >=75 Grade 1, >=55 Grade 2, >=35 Grade 3, else Grade 4
GRADES = ["Grade 1 - Very Low Risk", "Grade 2 - Low Risk",
          "Grade 3 - Medium Risk", "Grade 4 - High Risk"]

def pts_low_is_good(x, cuts):  return next((4 - i for i, c in enumerate(cuts) if x < c), 0)
def pts_high_is_good(x, cuts): return next((4 - i for i, c in enumerate(cuts) if x >= c), 0)
def grade(score):              return next((GRADES[i] for i, c in enumerate(GRADE_CUTS) if score >= c), GRADES[3])

df = pd.read_csv("data/banks_data.csv")
df["ROA_Percent"] = df.Net_Profit_Bn / df.Total_Assets_Bn * 100
df["NPL_Pts"] = df.NPA_Percent.apply(pts_low_is_good, cuts=NPL_UPPER)
df["CET1_Pts"] = df.CET1_Percent.apply(pts_high_is_good, cuts=CAP_LOWER)
df["ROA_Pts"] = df.ROA_Percent.apply(pts_high_is_good, cuts=ROA_LOWER)
df["Score"] = (WEIGHTS["npl"] * df.NPL_Pts / 4 + WEIGHTS["cap"] * df.CET1_Pts / 4
               + WEIGHTS["roa"] * df.ROA_Pts / 4).round(1)
df["Grade"] = df.Score.apply(grade)
df = df.sort_values(["Score", "Bank_Name"], ascending=[False, True]).reset_index(drop=True)
df.to_csv("data/scored_banks.csv", index=False)

# ---------------------------------------------------------------- excel
F = "Arial"
hdr_font = Font(name=F, bold=True, color="FFFFFF")
hdr_fill = PatternFill("solid", start_color="1F3864")
inp_font = Font(name=F, color="0000FF")      # blue = typed input
calc_font = Font(name=F, color="000000")     # black = formula
note_font = Font(name=F, italic=True, color="595959")
thin = Side(style="thin", color="BFBFBF")
box = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()

# ---- Methodology sheet (all thresholds live here; formulas point to these cells)
ms = wb.active
ms.title = "Methodology"
ms["A1"] = "Methodology - illustrative internal scorecard (NOT an official credit rating)"
ms["A1"].font = Font(name=F, bold=True, size=13)
for col, v in zip("ABCDEF", ["Metric", "Cut 1", "Cut 2", "Cut 3", "Cut 4", "How points are given"]):
    ms[f"{col}3"] = v
    ms[f"{col}3"].font, ms[f"{col}3"].fill = hdr_font, hdr_fill
ms["A4"], ms["F4"] = "NPL / NPA ratio (%)", "Lower is better. Below Cut 1 = 4 pts, below Cut 2 = 3, below Cut 3 = 2, below Cut 4 = 1, else 0"
ms["A5"], ms["F5"] = "CET1 ratio (%)", "Higher is better. At/above Cut 1 = 4 pts, Cut 2 = 3, Cut 3 = 2, Cut 4 = 1, else 0"
ms["A6"], ms["F6"] = "ROA (%) = profit / assets", "Higher is better. At/above Cut 1 = 4 pts, Cut 2 = 3, Cut 3 = 2, Cut 4 = 1, else 0"
for r, cuts in zip((4, 5, 6), (NPL_UPPER, CAP_LOWER, ROA_LOWER)):
    for j, v in enumerate(cuts):
        c = ms.cell(row=r, column=2 + j, value=v); c.font = inp_font
ms["A8"] = "Weights (must total 100)"; ms["A8"].font = Font(name=F, bold=True)
for r, (lab, k) in zip((9, 10, 11), (("NPL / NPA ratio", "npl"), ("CET1 ratio", "cap"), ("ROA", "roa"))):
    ms[f"A{r}"] = lab; ms[f"B{r}"] = WEIGHTS[k]; ms[f"B{r}"].font = inp_font
ms["A12"] = "Total"; ms["B12"] = "=SUM(B9:B11)"
ms["A14"] = "Grade cut-offs (score out of 100)"; ms["A14"].font = Font(name=F, bold=True)
for r, (lab, v) in zip((15, 16, 17), (("Grade 1 - Very Low Risk if score >=", GRADE_CUTS[0]),
                                       ("Grade 2 - Low Risk if score >=", GRADE_CUTS[1]),
                                       ("Grade 3 - Medium Risk if score >=", GRADE_CUTS[2]))):
    ms[f"A{r}"] = lab; ms[f"B{r}"] = v; ms[f"B{r}"].font = inp_font
ms["A18"] = "Otherwise: Grade 4 - High Risk"
notes = [
    "Score = weight_NPL x NPL pts/4 + weight_CET1 x CET1 pts/4 + weight_ROA x ROA pts/4.",
    "Blue cells are inputs you can change; all grades and the Summary update automatically.",
    "Grades are RELATIVE to this small sample of 15 large banks. They are not S&P / Moody's / Fitch ratings.",
    "Limitations: NPL definitions differ by bank (Gross NPA, NPL, NPE, Stage 3, non-accrual); reporting years differ (HDFC and Axis are FY2025); amounts converted to USD approximately.",
    "The 'Data check' column on the Bank Ratings sheet says what was verified for each bank and how.",
]
for i, t in enumerate(notes):
    ms[f"A{20 + i}"] = t; ms[f"A{20 + i}"].font = note_font
for row in ms.iter_rows(min_row=4, max_row=18):
    for c in row:
        if c.font.name != F:
            c.font = Font(name=F)
ms.column_dimensions["A"].width = 38
for c in "BCDE": ms.column_dimensions[c].width = 9
ms.column_dimensions["F"].width = 95

# ---- Bank Ratings sheet
ws = wb.create_sheet("Bank Ratings", 0)
heads = ["Bank", "Country", "Reporting year", "NPL metric used", "NPL / NPA (%)", "CET1 ratio (%)",
         "Total assets (USD bn)", "Net profit (USD bn)", "ROA (%)", "NPL pts", "CET1 pts", "ROA pts",
         "Score (0-100)", "Internal grade", "Data check", "Source URL"]
for j, h in enumerate(heads, 1):
    c = ws.cell(row=1, column=j, value=h)
    c.font, c.fill, c.border = hdr_font, hdr_fill, box
    c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
ws.row_dimensions[1].height = 34
for i, r in df.iterrows():
    x = i + 2
    vals = [r.Bank_Name, r.Country, str(r.Reporting_Year), r.Metric_Definition, r.NPA_Percent,
            r.CET1_Percent, r.Total_Assets_Bn, r.Net_Profit_Bn]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=x, column=j, value=v); c.font = inp_font; c.border = box
    ws[f"I{x}"] = f"=H{x}/G{x}*100"
    ws[f"J{x}"] = (f"=IF(E{x}<Methodology!$B$4,4,IF(E{x}<Methodology!$C$4,3,IF(E{x}<Methodology!$D$4,2,"
                   f"IF(E{x}<Methodology!$E$4,1,0))))")
    ws[f"K{x}"] = (f"=IF(F{x}>=Methodology!$B$5,4,IF(F{x}>=Methodology!$C$5,3,IF(F{x}>=Methodology!$D$5,2,"
                   f"IF(F{x}>=Methodology!$E$5,1,0))))")
    ws[f"L{x}"] = (f"=IF(I{x}>=Methodology!$B$6,4,IF(I{x}>=Methodology!$C$6,3,IF(I{x}>=Methodology!$D$6,2,"
                   f"IF(I{x}>=Methodology!$E$6,1,0))))")
    ws[f"M{x}"] = f"=ROUND(Methodology!$B$9*J{x}/4+Methodology!$B$10*K{x}/4+Methodology!$B$11*L{x}/4,1)"
    ws[f"N{x}"] = (f'=IF(M{x}>=Methodology!$B$15,"{GRADES[0]}",IF(M{x}>=Methodology!$B$16,"{GRADES[1]}",'
                   f'IF(M{x}>=Methodology!$B$17,"{GRADES[2]}","{GRADES[3]}")))')
    ws[f"O{x}"] = r.Data_Check
    ws[f"P{x}"] = r.Source_URL
    for col in "IJKLMN": ws[f"{col}{x}"].font = calc_font
    for col in "OP": ws[f"{col}{x}"].font = Font(name=F)
    for col in "IJKLMNOP": ws[f"{col}{x}"].border = box
    ws[f"I{x}"].number_format = "0.00"
    for col in "EF": ws[f"{col}{x}"].number_format = "0.00"
    for col in "GH": ws[f"{col}{x}"].number_format = "#,##0.00"
last = len(df) + 1
ws[f"A{last + 2}"] = "Blue = typed input from company reports (see Source URL). Black = formula. Thresholds are on the Methodology sheet."
ws[f"A{last + 3}"] = "Illustrative internal scorecard for learning purposes. Not an official credit rating."
for k in (2, 3): ws[f"A{last + k}"].font = note_font
for j, w in enumerate([30, 15, 10, 38, 11, 11, 13, 12, 9, 8, 9, 8, 11, 26, 60, 60], 1):
    ws.column_dimensions[get_column_letter(j)].width = w
ws.freeze_panes = "B2"

# ---- Summary sheet
ss = wb.create_sheet("Summary")
ss["A1"], ss["B1"] = "Internal grade", "Number of banks"
for c in ("A1", "B1"): ss[c].font, ss[c].fill = hdr_font, hdr_fill
for i, g in enumerate(GRADES, 2):
    ss[f"A{i}"] = g
    ss[f"B{i}"] = f"=COUNTIF('Bank Ratings'!$N$2:$N${last},A{i})"
    ss[f"A{i}"].font = ss[f"B{i}"].font = Font(name=F)
ss["A6"], ss["B6"] = "Total banks", "=SUM(B2:B5)"
ss["A7"], ss["B7"] = "Average score", f"=ROUND(AVERAGE('Bank Ratings'!$M$2:$M${last}),1)"
for c in ("A6", "B6", "A7", "B7"): ss[c].font = Font(name=F, bold=True)
ss["A9"] = "All counts are formulas on the Bank Ratings sheet."; ss["A9"].font = note_font
ss.column_dimensions["A"].width = 30; ss.column_dimensions["B"].width = 16
wb.save("rating_report.xlsx")
print(df[["Bank_Name", "Score", "Grade"]].to_string())
