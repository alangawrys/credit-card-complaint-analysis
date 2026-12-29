-- Headline numbers for credit card complaints, September 2023 to August 2026
SELECT
    COUNT(*) AS complaints,
    COUNT(DISTINCT company) AS companies,
    MIN(date_received) AS first_date,
    MAX(date_received) AS last_date,
    ROUND(AVG(has_narrative::INT) * 100, 1) AS pct_with_narrative,
    ROUND(AVG(is_timely::INT) * 100, 1) AS pct_timely,
    ROUND(AVG(got_relief::INT)
          FILTER (WHERE in_relief_window) * 100, 1) AS pct_relief,
    ROUND(AVG(got_monetary_relief::INT)
          FILTER (WHERE in_relief_window) * 100, 1) AS pct_monetary_relief
FROM complaints;