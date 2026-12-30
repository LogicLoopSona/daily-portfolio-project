-- Run one transition at a time; all amounts are integer cents.
WITH ids AS (
    SELECT customer FROM snapshots WHERE month = :previous
    UNION
    SELECT customer FROM snapshots WHERE month = :current
),
joined AS (
    SELECT i.customer, COALESCE(p.mrr_cents, 0) AS opening,
           COALESCE(c.mrr_cents, 0) AS closing,
           EXISTS (SELECT 1 FROM snapshots h
                   WHERE h.customer = i.customer AND h.month < :previous) AS earlier
    FROM ids i
    LEFT JOIN snapshots p ON p.customer = i.customer AND p.month = :previous
    LEFT JOIN snapshots c ON c.customer = i.customer AND c.month = :current
),
classified AS (
    SELECT customer, opening, closing,
           CASE WHEN opening = 0 AND closing > 0 AND earlier THEN 'reactivation'
                WHEN opening = 0 AND closing > 0 THEN 'new'
                WHEN opening > 0 AND closing = 0 THEN 'churn'
                WHEN closing > opening THEN 'expansion'
                WHEN closing < opening THEN 'contraction'
                ELSE 'unchanged' END AS movement
    FROM joined
)
SELECT customer, opening, closing, closing - opening AS delta, movement
FROM classified ORDER BY customer;
