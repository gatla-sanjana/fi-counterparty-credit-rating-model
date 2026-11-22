"""
Loads the two CSV files into an in-memory SQLite database and runs every
query in sql/queries.sql, printing the results.

Run from the project folder:  python sql/run_queries.py
"""
import re
import sqlite3
import pandas as pd

con = sqlite3.connect(":memory:")
pd.read_csv("data/banks_data.csv").to_sql("banks", con, index=False)
pd.read_csv("data/scored_banks.csv")[["Bank_Name", "ROA_Percent", "Score", "Grade"]].to_sql("scores", con, index=False)

text = open("sql/queries.sql").read()
# split into queries; each starts with a "-- Qn." comment line
blocks = re.split(r"(?m)^-- (Q\d+\..*)$", text)[1:]
for title, body in zip(blocks[0::2], blocks[1::2]):
    sql = "\n".join(l for l in body.splitlines() if not l.startswith("--")).strip()
    print(f"\n=== {title} ===")
    print(pd.read_sql_query(sql, con).to_string(index=False))
