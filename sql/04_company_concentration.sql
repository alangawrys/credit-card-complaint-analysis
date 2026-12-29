-- Complaint volume by company, and the share of each company's complaints in the two candidate themes
-- Card issuers only (the three credit bureaus are excluded)
WITH by_company AS (
    SELECT company,
        COUNT(*) AS complaints,
        AVG((issue = 'Problem with a purchase shown on your statement')::INT) AS share_purchase,
        AVG((issue = 'Fees or interest')::INT) AS share_fees
    FROM issuers
    GROUP BY company
)
SELECT company, complaints,
    ROUND(complaints * 100.0 / SUM(complaints) OVER (), 1) AS pct_of_all,
    ROUND(SUM(complaints) OVER (ORDER BY complaints DESC ROWS UNBOUNDED PRECEDING)
          * 100.0 / SUM(complaints) OVER (), 1) AS cumulative_pct,
    ROUND(share_purchase * 100, 1) AS pct_purchase,
    ROUND(share_fees * 100, 1) AS pct_fees
FROM by_company
ORDER BY complaints DESC
LIMIT 15;