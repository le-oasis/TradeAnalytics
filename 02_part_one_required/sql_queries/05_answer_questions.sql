-- Assessment Questions - Using Gold Layer

-- Q1: Average daily trading volume
SELECT '=== Q1: Average Daily Trading Volume ===' as question;
SELECT
    ROUND(AVG(daily_volume), 2) as avg_daily_volume_zar,
    COUNT(*) as trading_days,
    ROUND(SUM(daily_volume), 2) as total_volume_zar
FROM gold_daily_metrics;

-- Q2: Average daily revenue from trading fees
SELECT '=== Q2: Average Daily Revenue ===' as question;
SELECT
    ROUND(AVG(daily_revenue), 2) as avg_daily_revenue_zar,
    COUNT(*) as trading_days,
    ROUND(SUM(daily_revenue), 2) as total_revenue_zar
FROM gold_daily_metrics;

-- Q3: Top 3 trading pairs by revenue
SELECT '=== Q3: Top 3 Trading Pairs ===' as question;
SELECT
    pair_id,
    num_trades,
    total_volume as volume_zar,
    total_revenue as revenue_zar
FROM gold_pair_revenue
ORDER BY total_revenue DESC
LIMIT 3;

-- Q4: Revenue concentration
SELECT '=== Q4: Revenue Concentration ===' as question;

-- Top 10% analysis
WITH ranked_users AS (
    SELECT
        *,
        ROW_NUMBER() OVER (ORDER BY total_revenue DESC) as rank,
        (SELECT COUNT(*) FROM gold_user_revenue) as total_users,
        (SELECT SUM(total_revenue) FROM gold_user_revenue) as platform_total
    FROM gold_user_revenue
)
SELECT
    'Top 10%' as segment,
    COUNT(*) as num_users,
    ROUND(SUM(total_revenue), 2) as revenue_zar,
    ROUND(SUM(total_revenue) * 100.0 / MAX(platform_total), 2) as pct_of_total
FROM ranked_users
WHERE rank <= CAST(0.10 * total_users AS INTEGER);

-- Decile analysis
WITH user_deciles AS (
    SELECT
        user_id,
        total_revenue,
        NTILE(10) OVER (ORDER BY total_revenue DESC) as decile,
        (SELECT SUM(total_revenue) FROM gold_user_revenue) as platform_total
    FROM gold_user_revenue
)
SELECT
    decile,
    COUNT(*) as num_users,
    ROUND(SUM(total_revenue), 2) as revenue_zar,
    ROUND(SUM(total_revenue) * 100.0 / MAX(platform_total), 2) as pct_of_total
FROM user_deciles
GROUP BY decile
ORDER BY decile;
