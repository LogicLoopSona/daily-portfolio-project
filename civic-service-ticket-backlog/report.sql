SELECT
    category,
    COUNT(*) AS tickets,
    SUM(CASE WHEN closed_on IS NULL THEN 1 ELSE 0 END) AS open_tickets,
    ROUND(AVG(JULIANDAY(closed_on) - JULIANDAY(opened_on)), 1) AS avg_days_to_close
FROM tickets
GROUP BY category
ORDER BY open_tickets DESC, category;
