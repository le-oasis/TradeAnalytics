-- ==============================================================================
-- GROWTH INSIGHTS SQL QUERIES
-- Part 2: Beyond Required Questions - 4 Key Insights
-- ==============================================================================
-- Database: valr_analysis.db
-- Period: October 15 - November 12, 2024 (29 days)
-- Purpose: Support growth team analysis and decision-making
-- ==============================================================================

-- ==============================================================================
-- INSIGHT 1: USER ENGAGEMENT LEVELS & SEGMENTATION
-- ==============================================================================
-- Purpose: Segment users by trading activity to identify power users, active,
--          moderate, and low-activity segments for targeted strategies

SELECT '=== INSIGHT 1: User Engagement Levels ===' as insight;

-- User segmentation by trades
WITH user_activity AS (
    SELECT
        u.user_id,
        u.tier,
        COUNT(t.trade_id) as num_trades,
        ROUND(SUM(t.fee_paid), 2) as total_revenue,
        CASE
            WHEN COUNT(t.trade_id) >= 50 THEN 'Power User'
            WHEN COUNT(t.trade_id) BETWEEN 21 AND 49 THEN 'Active'
            WHEN COUNT(t.trade_id) BETWEEN 6 AND 20 THEN 'Moderate'
            ELSE 'Low Activity'
        END as engagement_segment
    FROM silver_users u
    LEFT JOIN silver_trades t ON u.user_id = t.user_id
    GROUP BY u.user_id, u.tier
),
segment_summary AS (
    SELECT
        engagement_segment,
        COUNT(*) as num_users,
        ROUND(SUM(total_revenue), 2) as segment_revenue,
        ROUND(AVG(total_revenue), 2) as avg_revenue_per_user,
        ROUND(AVG(num_trades), 1) as avg_trades_per_user
    FROM user_activity
    GROUP BY engagement_segment
),
totals AS (
    SELECT
        SUM(total_revenue) as platform_total,
        COUNT(DISTINCT user_id) as total_users
    FROM user_activity
)
SELECT
    ss.engagement_segment,
    ss.num_users,
    ROUND(ss.num_users * 100.0 / t.total_users, 1) as pct_of_users,
    ss.segment_revenue,
    ROUND(ss.segment_revenue * 100.0 / t.platform_total, 1) as pct_of_revenue,
    ss.avg_revenue_per_user,
    ss.avg_trades_per_user,
    ROUND(ss.avg_revenue_per_user / (SELECT avg_revenue_per_user FROM segment_summary WHERE engagement_segment = 'Moderate'), 1) as value_multiplier_vs_moderate
FROM segment_summary ss, totals t
ORDER BY
    CASE ss.engagement_segment
        WHEN 'Power User' THEN 1
        WHEN 'Active' THEN 2
        WHEN 'Moderate' THEN 3
        ELSE 4
    END;

-- Detailed user list with engagement levels (sample top 20)
SELECT '=== Top 20 Users by Revenue ===' as detail;
SELECT
    u.user_id,
    u.tier,
    COUNT(t.trade_id) as num_trades,
    ROUND(SUM(t.fee_paid), 2) as total_revenue,
    CASE
        WHEN COUNT(t.trade_id) >= 50 THEN 'Power User'
        WHEN COUNT(t.trade_id) BETWEEN 21 AND 49 THEN 'Active'
        WHEN COUNT(t.trade_id) BETWEEN 6 AND 20 THEN 'Moderate'
        ELSE 'Low Activity'
    END as engagement_segment
FROM silver_users u
LEFT JOIN silver_trades t ON u.user_id = t.user_id
GROUP BY u.user_id, u.tier
ORDER BY total_revenue DESC
LIMIT 20;

-- ==============================================================================
-- INSIGHT 2: ACTIVATION FRICTION & TIMELINE
-- ==============================================================================
-- Purpose: Identify how long it takes users to make their first trade after
--          registration to measure onboarding effectiveness

SELECT '=== INSIGHT 2: Activation Friction Analysis ===' as insight;

-- Activation timeline by user
WITH user_activation AS (
    SELECT
        u.user_id,
        u.tier,
        u.created_at,
        MIN(t.timestamp) as first_trade_date,
        JULIANDAY(MIN(t.timestamp)) - JULIANDAY(u.created_at) as days_to_first_trade
    FROM silver_users u
    INNER JOIN silver_trades t ON u.user_id = t.user_id
    GROUP BY u.user_id, u.tier, u.created_at
),
activation_buckets AS (
    SELECT
        user_id,
        tier,
        days_to_first_trade,
        CASE
            WHEN days_to_first_trade < 1 THEN 'Same day'
            WHEN days_to_first_trade BETWEEN 1 AND 7 THEN '1-7 days'
            WHEN days_to_first_trade BETWEEN 8 AND 30 THEN '8-30 days'
            ELSE '30+ days'
        END as activation_timeframe,
        CASE
            WHEN days_to_first_trade < 1 THEN 'Exceptional'
            WHEN days_to_first_trade BETWEEN 1 AND 7 THEN 'Good'
            WHEN days_to_first_trade BETWEEN 8 AND 30 THEN 'Acceptable'
            ELSE 'Problem'
        END as status
    FROM user_activation
)
SELECT
    activation_timeframe,
    status,
    COUNT(*) as num_users,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM activation_buckets), 1) as pct_of_users
FROM activation_buckets
GROUP BY activation_timeframe, status
ORDER BY
    CASE activation_timeframe
        WHEN 'Same day' THEN 1
        WHEN '1-7 days' THEN 2
        WHEN '8-30 days' THEN 3
        ELSE 4
    END;

-- Activation statistics
SELECT '=== Activation Statistics ===' as detail;
SELECT
    COUNT(*) as total_users,
    ROUND(AVG(days_to_first_trade), 1) as avg_days_to_first_trade,
    ROUND(MIN(days_to_first_trade), 1) as min_days,
    ROUND(MAX(days_to_first_trade), 1) as max_days,
    -- Approximate median (using percentile)
    (SELECT ROUND(days_to_first_trade, 1)
     FROM user_activation
     ORDER BY days_to_first_trade
     LIMIT 1 OFFSET (SELECT COUNT(*) FROM user_activation) / 2) as median_days
FROM user_activation;

-- Activation by tier
SELECT '=== Activation by Tier ===' as detail;
SELECT
    u.tier,
    COUNT(*) as num_users,
    ROUND(AVG(ua.days_to_first_trade), 1) as avg_days_to_first_trade,
    SUM(CASE WHEN ua.days_to_first_trade < 7 THEN 1 ELSE 0 END) as activated_within_week,
    ROUND(SUM(CASE WHEN ua.days_to_first_trade < 7 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) as pct_week_activation
FROM user_activation ua
JOIN silver_users u ON ua.user_id = u.user_id
GROUP BY u.tier
ORDER BY avg_days_to_first_trade;

-- ==============================================================================
-- INSIGHT 3: REVENUE CONCENTRATION & RISK
-- ==============================================================================
-- Purpose: Quantify revenue concentration to identify dependency risk on
--          small number of high-value users

SELECT '=== INSIGHT 3: Revenue Concentration Analysis ===' as insight;

-- Top 10% revenue contribution
WITH ranked_users AS (
    SELECT
        user_id,
        total_revenue,
        ROW_NUMBER() OVER (ORDER BY total_revenue DESC) as revenue_rank,
        (SELECT COUNT(*) FROM gold_user_revenue) as total_users,
        (SELECT SUM(total_revenue) FROM gold_user_revenue) as platform_total
    FROM gold_user_revenue
)
SELECT
    'Top 10% (30 users)' as segment,
    COUNT(*) as num_users,
    ROUND(SUM(total_revenue), 2) as revenue_zar,
    ROUND(SUM(total_revenue) * 100.0 / MAX(platform_total), 2) as pct_of_total,
    ROUND(AVG(total_revenue), 2) as avg_revenue_per_user
FROM ranked_users
WHERE revenue_rank <= CAST(0.10 * total_users AS INTEGER)

UNION ALL

SELECT
    'Top 20 users' as segment,
    COUNT(*) as num_users,
    ROUND(SUM(total_revenue), 2) as revenue_zar,
    ROUND(SUM(total_revenue) * 100.0 / MAX(platform_total), 2) as pct_of_total,
    ROUND(AVG(total_revenue), 2) as avg_revenue_per_user
FROM ranked_users
WHERE revenue_rank <= 20

UNION ALL

SELECT
    'Top 5 users' as segment,
    COUNT(*) as num_users,
    ROUND(SUM(total_revenue), 2) as revenue_zar,
    ROUND(SUM(total_revenue) * 100.0 / MAX(platform_total), 2) as pct_of_total,
    ROUND(AVG(total_revenue), 2) as avg_revenue_per_user
FROM ranked_users
WHERE revenue_rank <= 5;

-- Revenue distribution by decile
SELECT '=== Revenue by Decile ===' as detail;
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
    ROUND(SUM(total_revenue) * 100.0 / MAX(platform_total), 2) as pct_of_total,
    ROUND(AVG(total_revenue), 2) as avg_revenue_per_user
FROM user_deciles
GROUP BY decile
ORDER BY decile;

-- Top 20 individual users
SELECT '=== Top 20 Individual Users ===' as detail;
SELECT
    u.user_id,
    u.tier,
    g.num_trades,
    ROUND(g.total_revenue, 2) as revenue_zar,
    ROUND(g.total_revenue * 100.0 / (SELECT SUM(total_revenue) FROM gold_user_revenue), 2) as pct_of_platform,
    ROW_NUMBER() OVER (ORDER BY g.total_revenue DESC) as revenue_rank
FROM gold_user_revenue g
JOIN silver_users u ON g.user_id = u.user_id
ORDER BY g.total_revenue DESC
LIMIT 20;

-- ==============================================================================
-- INSIGHT 4: TIER PERFORMANCE & EFFICIENCY
-- ==============================================================================
-- Purpose: Compare performance across user tiers to validate pricing strategy
--          and identify tier-specific opportunities

SELECT '=== INSIGHT 4: Tier Performance Analysis ===' as insight;

-- Tier-level statistics
WITH tier_stats AS (
    SELECT
        u.tier,
        COUNT(DISTINCT u.user_id) as num_users,
        COUNT(t.trade_id) as num_trades,
        ROUND(SUM(t.fee_paid), 2) as total_revenue,
        ROUND(SUM(t.trade_value), 2) as total_volume
    FROM silver_users u
    LEFT JOIN silver_trades t ON u.user_id = t.user_id
    GROUP BY u.tier
),
platform_totals AS (
    SELECT
        COUNT(DISTINCT user_id) as total_users,
        SUM(revenue) as total_revenue
    FROM silver_trades
)
SELECT
    ts.tier,
    ts.num_users,
    ROUND(ts.num_users * 100.0 / pt.total_users, 1) as pct_of_users,
    ts.num_trades,
    ROUND(ts.num_trades * 1.0 / ts.num_users, 1) as avg_trades_per_user,
    ts.total_revenue as revenue_zar,
    ROUND(ts.total_revenue * 100.0 / pt.total_revenue, 1) as pct_of_revenue,
    ROUND(ts.total_revenue / ts.num_users, 2) as avg_revenue_per_user,
    ROUND(ts.total_volume, 2) as volume_zar,
    ROUND(ts.total_volume / ts.num_users, 2) as avg_volume_per_user
FROM tier_stats ts, platform_totals pt
ORDER BY ts.tier;

-- Tier efficiency metrics
SELECT '=== Tier Efficiency vs Retail Baseline ===' as detail;
WITH tier_metrics AS (
    SELECT
        u.tier,
        ROUND(AVG(user_revenue.total_revenue), 2) as avg_revenue_per_user
    FROM silver_users u
    JOIN (
        SELECT user_id, SUM(revenue) as total_revenue
        FROM silver_trades
        GROUP BY user_id
    ) user_revenue ON u.user_id = user_revenue.user_id
    GROUP BY u.tier
),
retail_baseline AS (
    SELECT avg_revenue_per_user
    FROM tier_metrics
    WHERE tier_id = 'Retail'
)
SELECT
    tm.tier,
    tm.avg_revenue_per_user,
    rb.avg_revenue_per_user as retail_baseline,
    ROUND(tm.avg_revenue_per_user / rb.avg_revenue_per_user, 1) as multiplier_vs_retail
FROM tier_metrics tm, retail_baseline rb
ORDER BY tm.tier;

-- ==============================================================================
-- SUPPORTING QUERIES
-- ==============================================================================

-- Platform overview
SELECT '=== Platform Overview ===' as summary;
SELECT
    COUNT(DISTINCT u.user_id) as total_users,
    COUNT(DISTINCT t.trade_id) as total_trades,
    COUNT(DISTINCT p.pair_id) as total_pairs,
    ROUND(SUM(t.trade_value), 2) as total_volume_zar,
    ROUND(SUM(t.fee_paid), 2) as total_revenue_zar,
    ROUND(AVG(t.fee_paid), 2) as avg_revenue_per_trade,
    MIN(DATE(t.timestamp)) as period_start,
    MAX(DATE(t.timestamp)) as period_end,
    JULIANDAY(MAX(t.timestamp)) - JULIANDAY(MIN(t.timestamp)) + 1 as days_in_period
FROM silver_users u, silver_trades t, silver_pairs p
WHERE t.user_id = u.user_id AND t.pair_id = p.pair_id;

-- ==============================================================================
-- NOTES ON USAGE
-- ==============================================================================
--
-- To run these queries:
--   cd /path/to/Mahmud_VALR_Submission
--   sqlite3 04_database_store/valr_analysis.db < 03_part_two_growth/sql_queries/core_sql_insights.sql
--
-- Or run individual sections by copying specific queries into SQLite CLI
--
-- All queries use the Silver layer (cleaned data) or Gold layer (pre-aggregated)
-- from the medallion architecture for optimal performance and consistency
--
-- ==============================================================================
