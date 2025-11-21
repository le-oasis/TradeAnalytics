-- =============================================
--  SILVER LAYER — CLEAN, TRANSFORMED TABLES
--  With safe DROP logic for repeated execution
-- =============================================

-- -------- RESET PREVIOUS SILVER TABLES --------
DROP INDEX IF EXISTS idx_silver_trades_user;
DROP INDEX IF EXISTS idx_silver_trades_pair;
DROP INDEX IF EXISTS idx_silver_trades_date;

DROP TABLE IF EXISTS silver_trades;
DROP TABLE IF EXISTS silver_pairs;
DROP TABLE IF EXISTS silver_users;

-- =============================================
--  CREATE SILVER TABLES 
-- =============================================

-- 1. Silver Users (with derived fee_rate)
CREATE TABLE silver_users AS
SELECT
    user_id,
    tier,
    created_at,
    CASE tier
        WHEN 'Retail' THEN 0.001
        WHEN 'Advanced' THEN 0.0007
        WHEN 'Institutional' THEN 0.0003
        WHEN 'VIP' THEN 0.0002
    END AS fee_rate
FROM bronze_users;

-- 2. Silver Pairs (unchanged from Bronze)
CREATE TABLE silver_pairs AS
SELECT * FROM bronze_pairs;

-- 3. Silver Trades (with enrichments)
CREATE TABLE silver_trades AS
SELECT
    t.trade_id,
    t.user_id,
    t.pair_id,
    t.timestamp,
    DATE(t.timestamp) AS trade_date,
    t.side,
    t.quantity,
    t.price,
    t.fee_paid,
    ROUND(t.quantity * t.price, 2) AS trade_value,
    u.tier AS user_tier,
    p.base_currency,
    p.quote_currency
FROM bronze_trades t
LEFT JOIN silver_users u 
    ON t.user_id = u.user_id
LEFT JOIN silver_pairs p
    ON t.pair_id = p.pair_id;

-- ---------------- INDEXES ---------------------
CREATE INDEX idx_silver_trades_user ON silver_trades(user_id);
CREATE INDEX idx_silver_trades_pair ON silver_trades(pair_id);
CREATE INDEX idx_silver_trades_date ON silver_trades(trade_date);

-- ---------------- VERIFY ----------------------
SELECT COUNT(*) AS silver_trades FROM silver_trades;
SELECT COUNT(DISTINCT user_id) AS active_users FROM silver_trades;