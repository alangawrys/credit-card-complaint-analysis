-- Headline numbers for credit card complaints, September 2023 to August 2026
-- Card issuers and the three credit bureaus are shown separately
SELECT
    CASE WHEN is_credit_bureau THEN 'Credit bureaus' ELSE 'Card issuers' END AS company_type,
    COUNT(*) AS complaints,
    COUNT(DISTINCT company) AS companies,
    ROUND(AVG(has_narrative::INT) * 100, 1) AS pct_with_narrative,
    ROUND(AVG(is_timely::INT) * 100, 1) AS pct_timely,
    ROUND(AVG(got_relief::INT)
          FILTER (WHERE in_relief_window) * 100, 1) AS pct_relief,
    ROUND(AVG(got_monetary_relief::INT)
          FILTER (WHERE in_relief_window) * 100, 1) AS pct_monetary_relief
FROM complaints
GROUP BY 1
ORDER BY complaints DESC;