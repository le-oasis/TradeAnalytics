-- ================================
-- RESET BRONZE LAYER
-- ================================
DROP VIEW IF EXISTS users;
DROP VIEW IF EXISTS pairs;
DROP VIEW IF EXISTS trades;

DROP TABLE IF EXISTS bronze_trades;
DROP TABLE IF EXISTS bronze_pairs;
DROP TABLE IF EXISTS bronze_users;

DROP TABLE IF EXISTS temp_trades;
DROP TABLE IF EXISTS temp_pairs;
DROP TABLE IF EXISTS temp_users;

-- ================================
-- TEMP TABLES FOR CSV IMPORT
-- ================================
CREATE TABLE temp_users (
    user_id TEXT,
    tier TEXT,
    created_at TEXT
);

CREATE TABLE temp_pairs (
    pair_id TEXT,
    base_currency TEXT,
    quote_currency TEXT
);

CREATE TABLE temp_trades (
    trade_id TEXT,
    user_id TEXT,
    pair_id TEXT,
    timestamp TEXT,
    side TEXT,
    quantity REAL,
    price REAL,
    fee_paid REAL
);

-- ================================
-- IMPORT CSV (RELATIVE PATHS FOR NOTEBOOK)
-- NOTE:
-- Notebook is in: 05_general_notebook/
-- CSVs live in:   ../00_data/
-- ================================
.mode csv
.import ../00_data/users.csv temp_users
.import ../00_data/pairs.csv temp_pairs
.import ../00_data/trades.csv temp_trades

-- ================================
-- CLEAN HEADER ROWS
-- ================================
DELETE FROM temp_users WHERE user_id = 'user_id';
DELETE FROM temp_pairs WHERE pair_id = 'pair_id';
DELETE FROM temp_trades WHERE trade_id = 'trade_id';

-- ================================
-- CREATE BRONZE TABLES
-- ================================
CREATE TABLE bronze_users (
    user_id TEXT PRIMARY KEY,
    tier TEXT,
    created_at TEXT,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE bronze_pairs (
    pair_id TEXT PRIMARY KEY,
    base_currency TEXT,
    quote_currency TEXT,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE bronze_trades (
    trade_id TEXT PRIMARY KEY,
    user_id TEXT,
    pair_id TEXT,
    timestamp TEXT,
    side TEXT,
    quantity REAL,
    price REAL,
    fee_paid REAL,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ================================
-- LOAD INTO BRONZE
-- ================================
INSERT INTO bronze_users (user_id, tier, created_at)
SELECT user_id, tier, created_at FROM temp_users;

INSERT INTO bronze_pairs (pair_id, base_currency, quote_currency)
SELECT pair_id, base_currency, quote_currency FROM temp_pairs;

INSERT INTO bronze_trades (trade_id, user_id, pair_id, timestamp, side, quantity, price, fee_paid)
SELECT trade_id, user_id, pair_id, timestamp, side, quantity, price, fee_paid FROM temp_trades;

-- ================================
-- DROP TEMP TABLES
-- ================================
DROP TABLE temp_users;
DROP TABLE temp_pairs;
DROP TABLE temp_trades;

-- ================================
-- BACKWARD COMPATIBILITY VIEWS
-- ================================
CREATE VIEW users AS 
SELECT user_id, tier, created_at FROM bronze_users;

CREATE VIEW pairs AS 
SELECT pair_id, base_currency, quote_currency FROM bronze_pairs;

CREATE VIEW trades AS 
SELECT trade_id, user_id, pair_id, timestamp, side, quantity, price, fee_paid 
FROM bronze_trades;

-- ================================
-- VERIFY LOAD
-- ================================
SELECT '=== Bronze Layer Load Summary ===' as stage;
SELECT COUNT(*) as users_count FROM bronze_users;
SELECT COUNT(*) as pairs_count FROM bronze_pairs;
SELECT COUNT(*) as trades_count FROM bronze_trades;

SELECT 'Bronze users loaded at:', MIN(loaded_at) FROM bronze_users;
SELECT 'Bronze pairs loaded at:', MIN(loaded_at) FROM bronze_pairs;
SELECT 'Bronze trades loaded at:', MIN(loaded_at) FROM bronze_trades;

SELECT '=== Bronze Layer Complete ===' AS status;