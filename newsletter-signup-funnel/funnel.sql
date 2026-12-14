WITH first_visits AS (
    SELECT visitor, channel, MIN(occurred_at) AS first_visit
    FROM events
    WHERE event = 'visit'
    GROUP BY visitor, channel
), visitor_outcomes AS (
    SELECT visits.channel, EXISTS (
        SELECT 1
        FROM events AS signup
        WHERE signup.visitor = visits.visitor
          AND signup.channel = visits.channel
          AND signup.event = 'signup'
          AND signup.occurred_at >= visits.first_visit
    ) AS converted
    FROM first_visits AS visits
)
SELECT channel, COUNT(*) AS visitors, SUM(converted) AS signups,
       ROUND(100.0 * AVG(converted), 1) AS conversion_pct
FROM visitor_outcomes
GROUP BY channel
ORDER BY channel;
