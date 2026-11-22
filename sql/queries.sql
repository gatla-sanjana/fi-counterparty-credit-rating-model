-- FI Counterparty Credit Rating Model - SQL analysis (SQLite)
-- Tables created by run_queries.py:
--   banks  : raw inputs from data/banks_data.csv
--   scores : output of score_banks.py (Bank_Name, ROA_Percent, Score, Grade)

-- Q1. All banks ranked by score (highest score = lowest risk)
SELECT Bank_Name, Score, Grade
FROM scores
ORDER BY Score DESC, Bank_Name;

-- Q2. Banks with CET1 below 14% (thinner capital buffer)
SELECT Bank_Name, Country, CET1_Percent
FROM banks
WHERE CET1_Percent < 14
ORDER BY CET1_Percent;

-- Q3. Average NPL ratio, CET1 and number of banks by country
SELECT Country,
       COUNT(*)                        AS banks,
       ROUND(AVG(NPA_Percent), 2)      AS avg_npl_pct,
       ROUND(AVG(CET1_Percent), 2)     AS avg_cet1_pct
FROM banks
GROUP BY Country
ORDER BY avg_npl_pct DESC;

-- Q4. Number of banks in each internal grade
SELECT Grade, COUNT(*) AS banks
FROM scores
GROUP BY Grade
ORDER BY Grade;

-- Q5. Watchlist: worse-than-average asset quality AND lower-than-average capital
SELECT Bank_Name, NPA_Percent, CET1_Percent
FROM banks
WHERE NPA_Percent  > (SELECT AVG(NPA_Percent)  FROM banks)
  AND CET1_Percent < (SELECT AVG(CET1_Percent) FROM banks)
ORDER BY NPA_Percent DESC;

-- Q6. JOIN: raw inputs next to the final grade
SELECT b.Bank_Name, b.Country, b.NPA_Percent, b.CET1_Percent, s.Score, s.Grade
FROM banks b
JOIN scores s ON s.Bank_Name = b.Bank_Name
ORDER BY s.Score DESC, b.Bank_Name;

-- Q7. Window function: rank of each bank within its own country
SELECT b.Country, b.Bank_Name, s.Score,
       RANK() OVER (PARTITION BY b.Country ORDER BY s.Score DESC) AS rank_in_country
FROM banks b
JOIN scores s ON s.Bank_Name = b.Bank_Name
ORDER BY b.Country, rank_in_country, b.Bank_Name;

-- Q8. Return on assets (profit / assets) - five most profitable banks
SELECT Bank_Name, ROUND(Net_Profit_Bn / Total_Assets_Bn * 100, 2) AS roa_pct
FROM banks
ORDER BY roa_pct DESC
LIMIT 5;
