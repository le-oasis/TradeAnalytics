# Data Dictionary - Quick Reference Guide

**Quick lookup for column names, types, and key constraints**

---

## Table: users (300 records)

| Column | Type | Key | Sample Value | Description |
|--------|------|-----|--------------|-------------|
| user_id | TEXT | PK | U00001 | Unique user identifier |
| tier | TEXT | - | Retail | User tier: Retail, Advanced, Institutional, VIP |
| created_at | TEXT | - | 2024-10-13 00:00:00 | Account creation timestamp |

**Tier Distribution:**
- Retail: 224 (74.67%) - Fee: 0.10%
- Advanced: 55 (18.33%) - Fee: 0.07%
- Institutional: 11 (3.67%) - Fee: 0.03%
- VIP: 10 (3.33%) - Fee: 0.02%

---

## Table: pairs (8 records)

| Column | Type | Key | Sample Value | Description |
|--------|------|-----|--------------|-------------|
| pair_id | TEXT | PK | BTC-ZAR | Trading pair identifier |
| base_currency | TEXT | - | BTC | Cryptocurrency symbol |
| quote_currency | TEXT | - | ZAR | Quote currency (always ZAR) |

**Available Pairs:**
1. BTC-ZAR - Bitcoin
2. ETH-ZAR - Ethereum
3. USDT-ZAR - Tether (stablecoin)
4. XRP-ZAR - Ripple
5. SOL-ZAR - Solana
6. ADA-ZAR - Cardano
7. DOGE-ZAR - Dogecoin
8. MATIC-ZAR - Polygon

---

## Table: trades (7,392 records)

| Column | Type | Key | Sample Value | Description |
|--------|------|-----|--------------|-------------|
| trade_id | TEXT | PK | T0000001 | Unique trade identifier |
| user_id | TEXT | FK | U00072 | References users.user_id |
| pair_id | TEXT | FK | BTC-ZAR | References pairs.pair_id |
| timestamp | TEXT | - | 2024-10-15 00:00:36 | Trade execution time |
| side | TEXT | - | buy | Trade direction: 'buy' or 'sell' |
| quantity | REAL | - | 0.00225161 | Amount of base currency |
| price | REAL | - | 1196418.737854 | Price per unit in ZAR |
| fee_paid | REAL | - | 2.693868 | Trading fee in ZAR |

**Key Stats:**
- Date Range: 2024-10-15 to 2024-11-12 (29 days)
- Buy/Sell Split: 50.08% buy, 49.92% sell
- Total Volume: ZAR 149,370,853.63
- Total Revenue: ZAR 67,229.14

---

## Fee Calculation Formula

```
trade_value = quantity × price
fee_paid = trade_value × fee_rate

Fee Rates:
- Retail:        0.10% (0.001)
- Advanced:      0.07% (0.0007)
- Institutional: 0.03% (0.0003)
- VIP:           0.02% (0.0002)
```

---

## Common Joins

### Get trades with user tier information:
```sql
SELECT t.*, u.tier, u.created_at
FROM trades t
JOIN users u ON t.user_id = u.user_id;
```

### Get trades with full pair details:
```sql
SELECT t.*, p.base_currency, p.quote_currency
FROM trades t
JOIN pairs p ON t.pair_id = p.pair_id;
```

### Get complete trade information:
```sql
SELECT
    t.*,
    u.tier,
    p.base_currency,
    p.quote_currency,
    (t.quantity * t.price) as trade_value
FROM trades t
JOIN users u ON t.user_id = u.user_id
JOIN pairs p ON t.pair_id = p.pair_id;
```

---

## Key Metrics (Quick Lookup)

| Metric | Value |
|--------|-------|
| Total Users | 300 |
| Total Trading Pairs | 8 |
| Total Trades | 7,392 |
| Data Period | 29 days |
| Total Volume | ZAR 149,370,853.63 |
| Total Revenue | ZAR 67,229.14 |
| Avg Daily Volume | ZAR 5,150,719.09 |
| Avg Daily Revenue | ZAR 2,318.25 |
| Avg Trades/User | 24.6 |
| Avg Pairs/User | 5.1 |
| Top 10% Revenue Share | 55.97% |

---

## Data Quality Checklist

- [x] No NULL values in any table
- [x] No duplicate primary keys
- [x] 100% referential integrity (all FKs valid)
- [x] All quantity values > 0
- [x] All price values > 0
- [x] All timestamps properly formatted
- [x] All tier values valid
- [x] All side values valid ('buy' or 'sell')
- [x] Fee calculations match tier rates
- [x] No orphaned records

---

## Entity Relationship Diagram (ERD)

```
┌─────────────────┐
│     users       │
├─────────────────┤
│ PK user_id      │──┐
│    tier         │  │
│    created_at   │  │
└─────────────────┘  │
                     │
                     │ 1:N
                     │
┌─────────────────┐  │  ┌─────────────────────────┐
│     pairs       │  │  │        trades           │
├─────────────────┤  │  ├─────────────────────────┤
│ PK pair_id      │──┼─>│ PK trade_id             │
│    base_currency│  │  │ FK user_id              │<─┘
│    quote_currency│ │  │ FK pair_id              │
└─────────────────┘  │  │    timestamp            │
         1:N         │  │    side                 │
                     └──│    quantity             │
                        │    price                │
                        │    fee_paid             │
                        └─────────────────────────┘
```

**Relationships:**
- users → trades: One user can have many trades (1:N)
- pairs → trades: One pair can have many trades (1:N)

---

## Common Filters & WHERE Clauses

### Filter by tier:
```sql
WHERE tier = 'VIP'
WHERE tier IN ('Advanced', 'Institutional', 'VIP')
```

### Filter by date range:
```sql
WHERE timestamp >= '2024-11-01'
WHERE DATE(timestamp) BETWEEN '2024-10-15' AND '2024-10-31'
```

### Filter by trade side:
```sql
WHERE side = 'buy'
WHERE side = 'sell'
```

### Filter by trading pair:
```sql
WHERE pair_id = 'BTC-ZAR'
WHERE pair_id IN ('BTC-ZAR', 'ETH-ZAR', 'SOL-ZAR')
```

### Filter high-value trades:
```sql
WHERE (quantity * price) > 10000  -- trades > ZAR 10,000
WHERE fee_paid > 100  -- fees > ZAR 100
```

---

## Data Formats & Conventions

### ID Formats:
- **user_id:** 'U' + 5-digit number (U00001 - U00300)
- **pair_id:** BASE-QUOTE format (BTC-ZAR, ETH-ZAR)
- **trade_id:** 'T' + 7-digit number (T0000001 - T0007392)

### Timestamps:
- **Format:** YYYY-MM-DD HH:MM:SS
- **Timezone:** SAST (South Africa Standard Time, UTC+2)
- **Example:** 2024-10-15 00:00:36

### Monetary Values:
- **Currency:** ZAR (South African Rand)
- **Precision:** Up to 8 decimal places for crypto quantities
- **Precision:** 2 decimal places for ZAR amounts (fees)

### Case Sensitivity:
- **Tier values:** First letter capitalized (Retail, Advanced, Institutional, VIP)
- **Side values:** Lowercase ('buy', 'sell')
- **Currency codes:** Uppercase (BTC, ETH, ZAR)

---

*For complete details, see DATA_DICTIONARY.md*
