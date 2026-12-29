-- Share of credit card complaints by issue and quarter
-- Card issuers only (the three credit bureaus are excluded)
WITH quarterly AS (
    SELECT
        DATE_TRUNC('quarter', date_received) AS quarter,
        issue,
        COUNT(*) AS complaints
    FROM issuers
    GROUP BY 1, 2
),
quarter_info AS (
    SELECT
        DATE_TRUNC('quarter', date_received) AS quarter,
        COUNT(DISTINCT month_received) AS months_in_data
    FROM issuers
    GROUP BY 1
)
SELECT q.quarter, i.months_in_data, q.issue, q.complaints,
    ROUND(q.complaints * 100.0 / SUM(q.complaints) OVER (PARTITION BY q.quarter), 1) AS pct_of_quarter
FROM quarterly q
JOIN quarter_info i ON q.quarter = i.quarter
ORDER BY q.quarter, q.complaints DESC;