-- 1. Revenue per menu category, highest first.
SELECT
    m.category,
    ROUND(SUM(o.quantity * m.price), 2) AS revenue
FROM orders o
JOIN menu m ON o.item = m.item
GROUP BY m.category
ORDER BY revenue DESC;

-- 2. The top 5 students by money spent, highest first.
SELECT
    o.student_id,
    ROUND(SUM(o.quantity * o.price), 2) AS total_spent
FROM orders o
WHERE o.student_id IS NOT NULL AND o.student_id != ''
GROUP BY o.student_id
ORDER BY total_spent DESC
LIMIT 5;

-- 3. The menu items nobody ordered.
SELECT
    m.item
FROM menu m
LEFT JOIN orders o ON m.item = o.item
WHERE o.item IS NULL
ORDER BY m.item ASC;

-- 4. For each day, the item sold most (by quantity).
WITH daily_item_totals AS (
    SELECT
        DATE(timestamp) AS order_date,
        item,
        SUM(quantity) AS total_qty,
        RANK() OVER (
            PARTITION BY DATE(timestamp)
            ORDER BY SUM(quantity) DESC, item ASC
        ) AS rnk
    FROM orders
    GROUP BY DATE(timestamp), item
)
SELECT
    order_date,
    item,
    total_qty
FROM daily_item_totals
WHERE rnk = 1
ORDER BY order_date ASC;

-- 5. The share of orders paid by each payment method, as a percentage rounded to 1 decimal.
SELECT
    payment_method,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM orders), 1) AS order_share_pct
FROM orders
GROUP BY payment_method
ORDER BY order_share_pct DESC;