# Data Dictionary

This folder contains comprehensive documentation of the VALR trading platform dataset structure.

---

## Files in This Folder

### 1. DATA_DICTIONARY.md (Complete Reference)
**Purpose:** Comprehensive documentation of all tables, columns, relationships, and business rules

**Contains:**

- Detailed schema for all 3 tables (users, pairs, trades)
- Column-level documentation with data types, constraints, examples
- Entity relationship diagrams
- Business rules and fee structure
- Data quality notes and statistics
- Key metrics and platform summary
- Sample records for each table

**Use this when:** You need detailed information about any field, relationship, or business rule

---

### 2. QUICK_REFERENCE.md (At-a-Glance Guide)

**Purpose:** Quick lookup for common queries, joins, and metrics

**Contains:**

- Condensed table schemas with sample values
- Common SQL join patterns
- Key metrics summary
- Fee calculation formulas
- Data format conventions
- Entity relationship diagram (text-based)
- Common WHERE clause filters

**Use this when:** You need a quick reminder of column names, relationships, or common queries

---

## Dataset Overview

- Tables: 3 (users, pairs, trades)
- Total Records: 7,700 (300 users + 8 pairs + 7,392 trades)
- Data Period: October 15 - November 12, 2024 (29 days)
- Total Volume (ZAR): R 149,370,864.58
- Total Fees Collected (ZAR): R 67,225.48

---

## Table Relationships

```
users (300) ──┐
              ├──> trades (7,392)
pairs (8) ────┘
```

- **users → trades:** 1:N (one user can have many trades)
- **pairs → trades:** 1:N (one pair can have many trades)

---

## Quick Schema Reference

### users

- `user_id` (PK) - TEXT - U00001 format
- `tier` - TEXT - Retail, Advanced, Institutional, VIP
- `created_at` - TEXT - ISO 8601 timestamp

### pairs

- `pair_id` (PK) - TEXT - BTC-ZAR format
- `base_currency` - TEXT - BTC, ETH, USDT, etc.
- `quote_currency` - TEXT - Always ZAR

### trades

- `trade_id` (PK) - TEXT - T0000001 format
- `user_id` (FK) - TEXT - References users.user_id
- `pair_id` (FK) - TEXT - References pairs.pair_id
- `timestamp` - TEXT - ISO 8601 timestamp
- `side` - TEXT - 'buy' or 'sell'
- `quantity` - REAL - Amount of base currency
- `price` - REAL - Price per unit in ZAR
- `fee_paid` - REAL - Trading fee in ZAR

---

## Fee Structure

| Tier | Fee Rate | Users | Avg Revenue/User |
|------|----------|-------|------------------|
| Retail | 0.10% | 224 | ZAR 68 |
| Advanced | 0.07% | 55 | ZAR 335 |
| Institutional | 0.03% | 11 | ZAR 1,348 |
| VIP | 0.02% | 10 | ZAR 9,842 |

**Formula:** `fee_paid = (quantity × price) × fee_rate`

---

## Data Quality

✅ **100% Clean Data**

- No NULL values
- No duplicates
- No orphaned records
- All foreign keys valid
- All constraints satisfied

---

## Usage Examples

### Get user's total revenue:

```sql
SELECT u.user_id, u.tier, SUM(t.fee_paid) as total_revenue
FROM users u
JOIN trades t ON u.user_id = t.user_id
GROUP BY u.user_id, u.tier
ORDER BY total_revenue DESC;
```

### Get daily trading volume:

```sql
SELECT DATE(timestamp) as trade_date,
       COUNT(*) as num_trades,
       SUM(quantity * price) as daily_volume,
       SUM(fee_paid) as daily_revenue
FROM trades
GROUP BY DATE(timestamp)
ORDER BY trade_date;
```

### Get pair performance:

```sql
SELECT p.pair_id, p.base_currency,
       COUNT(t.trade_id) as num_trades,
       SUM(t.quantity * t.price) as total_volume,
       SUM(t.fee_paid) as total_revenue
FROM pairs p
JOIN trades t ON p.pair_id = t.pair_id
GROUP BY p.pair_id
ORDER BY total_revenue DESC;
```

---

## For More Information

- **Complete details:** See DATA_DICTIONARY.md
- **Quick lookup:** See QUICK_REFERENCE.md
- **SQL queries:** See ../02_part_one_required/sql_queries/

---

*This data dictionary is part of the VALR Data Analyst Assessment submission by Mahmud (November 17, 2024)*
