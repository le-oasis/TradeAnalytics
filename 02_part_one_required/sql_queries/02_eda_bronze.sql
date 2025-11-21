-- Exploratory Data Analysis on Bronze Layer
-- Understand the data before creating silver/gold

-- Basic counts
SELECT '=== RECORD COUNTS ===' as section;
SELECT 'Users' as table_name, COUNT(*) as records FROM bronze_users
UNION ALL
SELECT 'Pairs', COUNT(*) FROM bronze_pairs
UNION ALL
SELECT 'Trades', COUNT(*) FROM bronze_trades;

-- Check for nulls
SELECT '=== NULL CHECK ===' as section;
SELECT
    SUM(CASE WHEN user_id IS NULL THEN 1 ELSE 0 END) as null_user_id,
    SUM(CASE WHEN tier IS NULL THEN 1 ELSE 0 END) as null_tier
FROM bronze_users;

SELECT
    SUM(CASE WHEN trade_id IS NULL THEN 1 ELSE 0 END) as null_trade_id,
    SUM(CASE WHEN quantity IS NULL THEN 1 ELSE 0 END) as null_quantity,
    SUM(CASE WHEN price IS NULL THEN 1 ELSE 0 END) as null_price
FROM bronze_trades;

-- User tiers
SELECT '=== USER TIERS ===' as section;
SELECT tier, COUNT(*) as count
FROM bronze_users
GROUP BY tier;

-- Date range
SELECT '=== DATE RANGE ===' as section;
SELECT
    MIN(timestamp) as first_trade,
    MAX(timestamp) as last_trade
FROM bronze_trades;

-- Trades per pair
SELECT '=== TRADES BY PAIR ===' as section;
SELECT pair_id, COUNT(*) as trades
FROM bronze_trades
GROUP BY pair_id
ORDER BY trades DESC;

-- Sample trades to see data structure
SELECT '=== SAMPLE TRADES ===' as section;
SELECT * FROM bronze_trades LIMIT 5;

-- Fee analysis to understand pricing model
SELECT '=== FEE ANALYSIS ===' as section;
SELECT
    u.tier,
    AVG((t.fee_paid / (t.quantity * t.price)) * 100) as avg_fee_percent
FROM bronze_trades t
JOIN bronze_users u ON t.user_id = u.user_id
GROUP BY u.tier
ORDER BY avg_fee_percent DESC;

-- Daily stats
SELECT '=== DAILY PATTERNS ===' as section;
SELECT
    DATE(timestamp) as date,
    COUNT(*) as trades,
    ROUND(SUM(quantity * price), 2) as volume,
    ROUND(SUM(fee_paid), 2) as revenue
FROM bronze_trades
GROUP BY DATE(timestamp)
ORDER BY date
LIMIT 10;
