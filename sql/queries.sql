-- FI Counterparty Credit Rating Model - SQL analysis (SQLite)

SELECT Bank_Name, Score, Grade
FROM scores
ORDER BY Score DESC, Bank_Name;

SELECT Bank_Name, Country, CET1_Percent
FROM banks
WHERE CET1_Percent < 14
ORDER BY CET1_Percent;

SELECT Country,
       COUNT(*)                        AS banks,
       ROUND(AVG(NPA_Percent), 2)      AS avg_npl_pct,
       ROUND(AVG(CET1_Percent), 2)     AS avg_cet1_pct
FROM banks
GROUP BY Country
ORDER BY avg_npl_pct DESC;

SELECT Grade, COUNT(*) AS banks
FROM scores
GROUP BY Grade
ORDER BY Grade;

SELECT Bank_Name, NPA_Percent, CET1_Percent
FROM banks
WHERE NPA_Percent  > (SELECT AVG(NPA_Percent)  FROM banks)
  AND CET1_Percent < (SELECT AVG(CET1_Percent) FROM banks)
ORDER BY NPA_Percent DESC;

SELECT b.Bank_Name, b.Country, b.NPA_Percent, b.CET1_Percent, s.Score, s.Grade
FROM banks b
JOIN scores s ON s.Bank_Name = b.Bank_Name
ORDER BY s.Score DESC, b.Bank_Name;

SELECT b.Country, b.Bank_Name, s.Score,
       RANK() OVER (PARTITION BY b.Country ORDER BY s.Score DESC) AS rank_in_country
FROM banks b
JOIN scores s ON s.Bank_Name = b.Bank_Name
ORDER BY b.Country, rank_in_country, b.Bank_Name;

SELECT Bank_Name, ROUND(Net_Profit_Bn / Total_Assets_Bn * 100, 2) AS roa_pct
FROM banks
ORDER BY roa_pct DESC
LIMIT 5;
