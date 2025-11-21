# VALR Trading Platform - Data Dictionary

**Version:** 1.0
**Date:** November 15, 2024
**Author:** Mahmud
**Database:** valr_analysis.db

---

## Overview

This data dictionary documents the structure, relationships, and business rules for the VALR trading platform dataset used in the Data Analyst assessment. The database contains information about users, trading pairs, and individual trades executed on the platform.

**Data Period:** October 15, 2024 - November 12, 2024 (29 days)
**Total Records:** 7,692 trades across 300 users and 8 trading pairs

---

## Table Relationships

```
users (1) ----< trades (N)
            |
pairs (1) --+
```

**Relationship Description:**
- One user can have many trades (1:N)
- One trading pair can have many trades (1:N)
- Each trade belongs to exactly one user and one trading pair

---

## Table 1: users

**Purpose:** Stores user account information including tier classification and registration date.

**Record Count:** 300 users

### Schema

| Column Name | Data Type | Nullable | Primary Key | Description |
|------------|-----------|----------|-------------|-------------|
| user_id | TEXT | NO | YES | Unique identifier for each user (format: U00001 - U00300) |
| tier | TEXT | NO | NO | User tier classification determining fee structure |
| created_at | TEXT | NO | NO | Timestamp when user account was created (ISO 8601 format) |

### Column Details

#### user_id
- **Format:** 'U' + 5-digit zero-padded number
- **Example:** U00001, U00072, U00266
- **Uniqueness:** 100% unique (300 unique values for 300 records)
- **Business Rule:** Sequential identifier assigned at account creation

#### tier
- **Values:** Retail, Advanced, Institutional, VIP
- **Distribution:**
  - Retail: 224 users (74.67%)
  - Advanced: 55 users (18.33%)
  - Institutional: 11 users (3.67%)
  - VIP: 10 users (3.33%)
- **Business Impact:** Determines trading fee rate
  - Retail: 0.10% fee
  - Advanced: 0.07% fee
  - Institutional: 0.03% fee
  - VIP: 0.02% fee
- **Constraints:** Must be one of the four defined tiers

#### created_at
- **Format:** YYYY-MM-DD HH:MM:SS (ISO 8601)
- **Example:** 2024-10-13 00:00:00
- **Range:** Account creation dates span multiple months
- **Timezone:** Assumed to be South Africa Standard Time (SAST, UTC+2)
- **Business Rule:** Set once at account creation, immutable

### Sample Records

```
user_id | tier         | created_at
--------|--------------|--------------------
U00001  | Retail       | 2024-10-13 00:00:00
U00003  | Advanced     | 2024-10-07 00:00:00
U00089  | Institutional| 2024-08-15 00:00:00
U00012  | VIP          | 2024-09-20 00:00:00
```

### Data Quality Notes

- No NULL values
- No duplicate user_ids
- All tier values valid
- All timestamps properly formatted

---

## Table 2: pairs

**Purpose:** Defines available cryptocurrency trading pairs on the platform.

**Record Count:** 8 trading pairs

### Schema

| Column Name | Data Type | Nullable | Primary Key | Description |
|------------|-----------|----------|-------------|-------------|
| pair_id | TEXT | NO | YES | Unique identifier for trading pair (format: BASE-QUOTE) |
| base_currency | TEXT | NO | NO | The cryptocurrency being traded |
| quote_currency | TEXT | NO | NO | The currency used for pricing (always ZAR) |

### Column Details

#### pair_id

- **Format:** [BASE_CURRENCY]-[QUOTE_CURRENCY]
- **Example:** BTC-ZAR, ETH-ZAR, USDT-ZAR
- **Uniqueness:** 100% unique (8 unique values)
- **Available Pairs:**
  1. BTC-ZAR (Bitcoin)
  2. ETH-ZAR (Ethereum)
  3. USDT-ZAR (Tether)
  4. XRP-ZAR (Ripple)
  5. SOL-ZAR (Solana)
  6. ADA-ZAR (Cardano)
  7. DOGE-ZAR (Dogecoin)
  8. MATIC-ZAR (Polygon)
- **Business Rule:** Pair ID must match format BASE-QUOTE

#### base_currency

- **Values:** BTC, ETH, USDT, XRP, SOL, ADA, DOGE, MATIC
- **Description:** Ticker symbol of the cryptocurrency being bought/sold
- **Length:** 3-5 characters (uppercase)
- **Constraints:** Must be recognized cryptocurrency ticker

#### quote_currency

- **Values:** ZAR (South African Rand)
- **Description:** All trading pairs are quoted in ZAR
- **Business Rule:** Currently fixed to ZAR for all pairs
- **Note:** ZAR is the fiat currency for South African market

### Sample Records

```
pair_id   | base_currency | quote_currency
----------|---------------|---------------
BTC-ZAR   | BTC           | ZAR
ETH-ZAR   | ETH           | ZAR
USDT-ZAR  | USDT          | ZAR
SOL-ZAR   | SOL           | ZAR
```

### Trading Pair Performance (from analysis)

| Pair | Revenue Share | Volume Share | Avg Trade Size (ZAR) |
|------|---------------|--------------|----------------------|
| BTC-ZAR | 40.8% | High | 1,196,418 |
| SOL-ZAR | 34.8% | High | 32,847 |
| ETH-ZAR | 14.5% | Medium | 44,913 |
| Others | 9.9% | Low | Various |

### Data Quality Notes

- No NULL values
- No duplicate pair_ids
- Consistent naming convention
- All pairs have ZAR as quote currency

---

## Table 3: trades

**Purpose:** Records every trade execution on the platform with full transaction details.

**Record Count:** 7,392 trades

### Schema

| Column Name | Data Type | Nullable | Primary Key | Foreign Key | Description |
|------------|-----------|----------|-------------|-------------|-------------|
| trade_id | TEXT | NO | YES | - | Unique identifier for each trade |
| user_id | TEXT | NO | NO | users.user_id | User who executed the trade |
| pair_id | TEXT | NO | NO | pairs.pair_id | Trading pair for this trade |
| timestamp | TEXT | NO | NO | - | Date and time when trade was executed |
| side | TEXT | NO | NO | - | Trade direction: 'buy' or 'sell' |
| quantity | REAL | NO | NO | - | Amount of base currency traded |
| price | REAL | NO | NO | - | Price per unit of base currency in ZAR |
| fee_paid | REAL | NO | NO | - | Trading fee paid in ZAR |

### Column Details

#### trade_id

- **Format:** 'T' + 7-digit zero-padded number
- **Example:** T0000001, T0000002, T0007392
- **Uniqueness:** 100% unique (7,392 unique values)
- **Business Rule:** Sequential identifier assigned when trade executes
- **Range:** T0000001 to T0007392

#### user_id (Foreign Key)

- **Format:** 'U' + 5-digit zero-padded number
- **References:** users.user_id
- **Referential Integrity:**  All user_ids exist in users table (no orphans)
- **Business Rule:** Must be active user account
- **Distribution:** 300 unique users across 7,392 trades (avg 24.6 trades/user)

#### pair_id (Foreign Key)

- **Format:** [BASE]-[QUOTE]
- **References:** pairs.pair_id
- **Referential Integrity:** All pair_ids exist in pairs table (no orphans)
- **Business Rule:** Must be available trading pair
- **Distribution:** 8 unique pairs across 7,392 trades

#### timestamp

- **Format:** YYYY-MM-DD HH:MM:SS (ISO 8601)
- **Example:** 2024-10-15 00:00:36
- **Range:** 2024-10-15 00:00:36 to 2024-11-12 16:32:48
- **Duration:** 29 days of trading data
- **Precision:** Second-level granularity
- **Timezone:** Assumed SAST (UTC+2)
- **Business Rule:** Cannot be in future, must be after account creation
- **Temporal Patterns:**
  - Peak hours: 8am-12pm, 5pm-8pm (51.7% of trades)
  - Weekend volume: 27% lower than weekdays
  - Wednesday spike: 10% more trades than other weekdays

#### side

- **Values:** 'buy' or 'sell'
- **Distribution:**
  - Buy: 3,702 trades (50.08%)
  - Sell: 3,690 trades (49.92%)
- **Balance:** Nearly perfectly balanced buy/sell ratio
- **Business Rule:** Must be either 'buy' or 'sell' (lowercase)
- **Note:** Buy = user purchasing base currency with ZAR
        Sell = user selling base currency for ZAR

#### quantity

- **Data Type:** REAL (floating-point number)
- **Unit:** Amount of base currency (e.g., BTC, ETH, USDT)
- **Example:** 0.00225161 (BTC), 79.88936041 (ADA), 10.88185613 (USDT)
- **Precision:** Up to 8 decimal places (crypto standard)
- **Constraints:** Must be > 0
- **Range:** Varies significantly by pair (BTC: 0.0001-1.0, USDT: 1-10,000)
- **Business Rule:** Must meet minimum order size for pair

#### price

- **Data Type:** REAL (floating-point number)
- **Unit:** ZAR per 1 unit of base currency
- **Example:** 1,196,418.73785416 (ZAR per BTC)
- **Precision:** Up to 8 decimal places
- **Constraints:** Must be > 0
- **Range:** Varies by asset
  - BTC-ZAR: ~1,000,000 - 1,300,000 ZAR
  - ETH-ZAR: ~40,000 - 50,000 ZAR
  - USDT-ZAR: ~18 - 19 ZAR (stablecoin)
- **Business Rule:** Market price at execution time

#### fee_paid

- **Data Type:** REAL (floating-point number)
- **Unit:** ZAR
- **Calculation:** fee_paid = (quantity × price) × fee_rate
- **Fee Rates by Tier:**
  - Retail: 0.10% (0.001)
  - Advanced: 0.07% (0.0007)
  - Institutional: 0.03% (0.0003)
  - VIP: 0.02% (0.0002)
- **Example:** For 0.00225161 BTC @ 1,196,418.73 ZAR
  - Trade Value: 2,693.87 ZAR
  - Fee (0.10%): 2.69 ZAR
- **Range:** 0.01 ZAR to 1,000+ ZAR (depends on trade size and tier)
- **Precision:** Typically 2 decimal places (ZAR cents)
- **Constraints:** Must be >= 0, should match calculated fee
- **Total Revenue:** Sum of all fee_paid = ZAR 67,229.14 (29 days)

### Calculated Fields (Derived)

#### trade_value

- **Formula:** quantity × price
- **Unit:** ZAR
- **Description:** Total value of trade before fees
- **Total Platform Volume:** ZAR 149,370,853.63 (29 days)
- **Average Daily Volume:** ZAR 5,150,719.09

#### effective_fee_rate

- **Formula:** fee_paid / trade_value
- **Unit:** Percentage
- **Description:** Actual fee rate applied to trade
- **Verification:** Should match user's tier fee rate

### Sample Records

```
trade_id | user_id | pair_id  | timestamp           | side | quantity      | price          | fee_paid
---------|---------|----------|---------------------|------|---------------|----------------|----------
T0000001 | U00072  | BTC-ZAR  | 2024-10-15 00:00:36 | buy  | 0.00225161    | 1196418.737854 | 2.693868
T0000002 | U00061  | ADA-ZAR  | 2024-10-15 00:18:01 | sell | 79.88936041   | 6.7987659      | 0.543149
T0000003 | U00266  | USDT-ZAR | 2024-10-15 00:25:17 | buy  | 10.88185613   | 18.4984492     | 0.140908
T0000004 | U00170  | ETH-ZAR  | 2024-10-15 00:49:47 | buy  | 0.32246528    | 44913.116168   | 14.482921
```

### Data Quality Notes

- No NULL values in any column
- No duplicate trade_ids
- All foreign keys valid (100% referential integrity)
- All quantity values > 0
- All price values > 0
- All fee_paid values >= 0
- All timestamps in valid range
- Side values only 'buy' or 'sell'
- No orphaned records
- Fee calculations consistent with tier rates

---

## Business Rules & Constraints

### User Tier Assignment

1. Users are assigned one of four tiers: Retail, Advanced, Institutional, VIP
2. Tier determines trading fee rate (lower tier = higher fees)
3. Tier can change over time (e.g., volume-based upgrades)
4. Current analysis identified 34 Retail users eligible for Advanced tier upgrade

### Trading Fees

1. **Fee Structure:**
   - Retail: 0.10% of trade value
   - Advanced: 0.07% of trade value
   - Institutional: 0.03% of trade value
   - VIP: 0.02% of trade value
2. **Fee Calculation:** fee_paid = quantity × price × fee_rate
3. **Fee Application:** Applied to both buy and sell sides
4. **Revenue Impact:** VIP users generate 144x more revenue per user than Retail

### Trade Execution

1. Each trade must reference valid user_id and pair_id
2. Timestamp must be after user's created_at date
3. Quantity and price must be positive numbers
4. Side must be either 'buy' or 'sell'
5. Fee must be calculated according to user's tier

### Platform Constraints

1. All trading pairs are quoted in ZAR (South African market)
2. No fractional cent fees (fees rounded to 2 decimal places)
3. Minimum order sizes apply per pair (not documented in this dataset)
4. Trading occurs 24/7 with peak hours 8am-12pm and 5pm-8pm SAST

---

## Key Metrics & Statistics

### Platform Summary (29 Days)

- **Total Volume:** ZAR 149,370,853.63
- **Total Revenue:** ZAR 67,229.14
- **Average Daily Volume:** ZAR 5,150,719.09
- **Average Daily Revenue:** ZAR 2,318.25
- **Total Trades:** 7,392
- **Average Trades/Day:** 254.9
- **Active Users:** 300 (100% activation rate)

### User Metrics

- **Average Trades per User:** 24.6
- **Average Revenue per User:** ZAR 224.10
- **Trading Pair Diversity:** 5.1 pairs per user (avg)
- **Multi-Pair Traders:** 99.7% (299/300 users)

### Revenue Concentration

- **Top 10% Users:** 55.97% of revenue
- **Top 1 User:** 12.3% of revenue (ZAR 8,289)
- **Top 10 Users:** 35.6% of revenue
- **Gini Coefficient:** 0.644 (moderate-high concentration)

### Trading Pair Distribution

- **Top 3 Pairs:** BTC-ZAR (40.8%), SOL-ZAR (34.8%), ETH-ZAR (14.5%)
- **Top 3 Share:** 90.1% of total revenue
- **Most Traded:** BTC-ZAR and SOL-ZAR
- **Gateway Pairs:** USDT-ZAR (29.7% first trades), BTC-ZAR (28.7% first trades)

---

## Data Lineage

### Source Files

1. **users.csv**
   - Format: CSV with header row
   - Delimiter: Comma (,)
   - Encoding: UTF-8
   - Record Count: 301 rows (300 data + 1 header)

2. **pairs.csv**
   - Format: CSV with header row
   - Delimiter: Comma (,)
   - Encoding: UTF-8
   - Record Count: 9 rows (8 data + 1 header)

3. **trades.csv**
   - Format: CSV with header row
   - Delimiter: Comma (,)
   - Encoding: UTF-8
   - Record Count: 7,393 rows (7,392 data + 1 header)

### Database Tables

- **Bronze Layer:** Raw CSV data loaded as-is (bronze_users, bronze_pairs, bronze_trades)
- **Silver Layer:** Cleaned and enriched data with calculated fields (silver_*)
- **Gold Layer:** Pre-aggregated business metrics (gold_daily_metrics, gold_user_revenue, gold_pair_revenue)

### Transformations

1. **Bronze → Silver:**
   - Remove header rows
   - Add fee_rate based on tier
   - Calculate trade_value (quantity × price)
   - Validate data types and constraints

2. **Silver → Gold:**
   - Daily aggregations (volume, revenue, trade counts)
   - User-level aggregations (lifetime revenue, trade counts)
   - Pair-level aggregations (pair revenue, volumes)

---

## Usage Notes

### For Analysts

- All monetary values are in ZAR (South African Rand)
- Timestamps are in SAST timezone (UTC+2)
- Fee rates are stored as decimals (0.001 = 0.10%)
- Use foreign key relationships to join tables
- Verify referential integrity before analysis

### For Developers

- trade_id is sequential but may have gaps
- user_id format is U + 5 digits (U00001-U00300)
- pair_id follows BASE-QUOTE convention
- All numeric fields use REAL type (floating-point)
- TEXT fields are case-sensitive

### For Business Users

- Retail tier = highest fees (0.10%)
- VIP tier = lowest fees (0.02%)
- Top 3 pairs generate 90% of revenue
- Peak trading: weekday mornings and evenings
- Revenue highly concentrated (top 10% = 56% of revenue)

---

## Change Log

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2024-11-15 | Mahmud | Initial data dictionary creation |

---

## Contact & Support

For questions about this data dictionary or the underlying dataset:

**Analyst:** Mahmud
**Project:** VALR Data Analyst Assessment
**Date:** November 15, 2024

---

*This data dictionary is part of the VALR Data Analyst Assessment submission and documents the complete structure of the trading platform dataset used for analysis.*
