-- Reported relief rate by issue
-- Card issuers only (the three credit bureaus are excluded)
-- Closed complaints received September 2023 to June 2026 only
SELECT issue,
    COUNT(*) AS closed_complaints,
    ROUND(AVG(got_relief::INT) * 100, 1) AS pct_relief,
    ROUND(AVG(got_monetary_relief::INT) * 100, 1) AS pct_monetary_relief
FROM issuers
WHERE in_relief_window AND is_closed
GROUP BY issue
ORDER BY closed_complaints DESC;