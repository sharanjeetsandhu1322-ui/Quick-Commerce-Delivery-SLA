-- B2: Rank clusters by late-delivery rate within each city using DENSE_RANK().
WITH cluster_summary AS (
    SELECT
        city,
        cluster,
        COUNT(*) AS delivered_orders,

        SUM(CASE
            WHEN delivery_minutes > 10 THEN 1
            ELSE 0
        END) AS late_orders,

        ROUND(
            100.0 * SUM(CASE
                WHEN delivery_minutes > 10 THEN 1
                ELSE 0
            END) / COUNT(*), 2
        ) AS late_rate_pct,

        ROUND(
            100.0 * SUM(CASE
                WHEN delivery_minutes <= 10 THEN 1
                ELSE 0
            END) / COUNT(*), 2
        ) AS compliance_pct

    FROM orders
    WHERE status = 'delivered'
    GROUP BY city, cluster
),

ranked_clusters AS (
    SELECT
        *,
        DENSE_RANK() OVER (
            PARTITION BY city
            ORDER BY late_rate_pct DESC
        ) AS worst_rank
    FROM cluster_summary
)

SELECT *
FROM ranked_clusters
ORDER BY city, worst_rank;