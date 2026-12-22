-- B4: Calculate excess late orders across day-part, cluster and city-category segments.
WITH overall AS (
    SELECT
        1.0 * SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END)
        / COUNT(*) AS overall_late_rate
    FROM orders
    WHERE status = 'delivered'
),

daypart AS (
    SELECT
        CASE
            WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 7 AND 10 THEN 'Morning'
            WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 11 AND 14 THEN 'Midday'
            WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 15 AND 18 THEN 'Afternoon'
            WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21 THEN 'Evening'
            WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 22 AND 23 THEN 'Night'
            ELSE 'Other'
        END AS segment,
        COUNT(*) AS delivered_orders,
        SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders
    FROM orders
    WHERE status = 'delivered'
    GROUP BY segment
)

SELECT
    segment,
    delivered_orders,
    late_orders,
    ROUND(late_orders - delivered_orders * overall_late_rate, 2) AS excess_late_orders
FROM daypart
CROSS JOIN overall
ORDER BY excess_late_orders DESC;


WITH overall AS (
    SELECT
        1.0 * SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END)
        / COUNT(*) AS overall_late_rate
    FROM orders
    WHERE status = 'delivered'
),

cluster_data AS (
    SELECT
        city,
        cluster,
        COUNT(*) AS delivered_orders,
        SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders
    FROM orders
    WHERE status = 'delivered'
    GROUP BY city, cluster
)

SELECT
    city,
    cluster,
    delivered_orders,
    late_orders,
    ROUND(
        late_orders - delivered_orders * overall_late_rate, 2
    ) AS excess_late_orders
FROM cluster_data
CROSS JOIN overall
ORDER BY excess_late_orders DESC;


WITH overall AS (
    SELECT
        1.0 * SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END)
        / COUNT(*) AS overall_late_rate
    FROM orders
    WHERE status = 'delivered'
),

city_category AS (
    SELECT
        city,
        category,
        COUNT(*) AS delivered_orders,
        SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders
    FROM orders
    WHERE status = 'delivered'
    GROUP BY city, category
)

SELECT
    city,
    category,
    delivered_orders,
    late_orders,
    ROUND(
        late_orders - delivered_orders * overall_late_rate, 2
    ) AS excess_late_orders
FROM city_category
CROSS JOIN overall
ORDER BY excess_late_orders DESC;
