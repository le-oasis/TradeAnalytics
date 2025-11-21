-- ===========================================================
--  GOLD LAYER — BUSINESS-READY AGGREGATED TABLES
--  Safe for full pipeline re-runs (DROP IF EXISTS included)
--  Answers Q1–Q4 from the assessment
-- ===========================================================

-- ---------------- RESET OLD GOLD TABLES --------------------
DROP TABLE IF EXISTS gold_daily_metrics;
DROP TABLE IF EXISTS gold_pair_revenue;
DROP TABLE IF EXISTS gold_user_revenue;

-- ===========================================================
-- 1. GOLD DAILY METRICS  (Q1 & Q2)
-- ===========================================================
CREATE TABLE gold_daily_metrics AS
SELECT
    trade_date,
    COUNT(*) AS num_trades,
    ROUND(SUM(trade_value), 2) AS daily_volume,
    ROUND(SUM(fee_paid), 2) AS daily_revenue
FROM silver_trades
GROUP BY trade_date
ORDER BY trade_date;

-- ===========================================================
-- 2. GOLD PAIR REVENUE  (Q3)
-- ===========================================================
CREATE TABLE gold_pair_revenue AS
SELECT
    pair_id,
    COUNT(*) AS num_trades,
    ROUND(SUM(trade_value), 2) AS total_volume,
    ROUND(SUM(fee_paid), 2) AS total_revenue
FROM silver_trades
GROUP BY pair_id
ORDER BY total_revenue DESC;

-- ===========================================================
-- 3. GOLD USER REVENUE  (Q4)
-- ===========================================================
CREATE TABLE gold_user_revenue AS
SELECT
    user_id,
    user_tier,
    COUNT(*) AS num_trades,
    ROUND(SUM(trade_value), 2) AS total_volume,
    ROUND(SUM(fee_paid), 2) AS total_revenue
FROM silver_trades
GROUP BY user_id, user_tier
ORDER BY total_revenue DESC;

-- ===========================================================
-- 4. SUMMARY / SANITY CHECKS
-- ===========================================================
SELECT 'Gold tables created successfully' AS status;

SELECT COUNT(*) AS total_days FROM gold_daily_metrics;
SELECT COUNT(*) AS total_pairs FROM gold_pair_revenue;
SELECT COUNT(*) AS total_users FROM gold_user_revenue;