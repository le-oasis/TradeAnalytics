# Core Questions Results
## Part 1: Required SQL Analysis

**Database:** `valr_analysis.db`
**Data Period:** October 15 - November 12, 2024 (29 days)
**Total Trades:** 7,392
**Total Users:** 300
**Trading Pairs:** 8

---

## Question 1: Average Daily Trading Volume

**Query:**
```sql
SELECT
    ROUND(AVG(daily_volume), 2) as avg_daily_volume_zar,
    COUNT(*) as trading_days,
    ROUND(SUM(daily_volume), 2) as total_volume_zar
FROM gold_daily_metrics;
```

**Results:**

| Metric | Value |
|--------|-------|
| **Average Daily Volume** | **ZAR 5,150,719.48** |
| Trading Days | 29 days |
| Total Volume | ZAR 149,370,864.85 |

**Interpretation:**
- Platform processes approximately **ZAR 5.15 million** in trading volume per day
- Over the 29-day analysis period, total volume reached **ZAR 149.4 million**
- Consistent daily trading activity across the entire period

---

## Question 2: Average Daily Revenue from Trading Fees

**Query:**
```sql
SELECT
    ROUND(AVG(daily_revenue), 2) as avg_daily_revenue_zar,
    COUNT(*) as trading_days,
    ROUND(SUM(daily_revenue), 2) as total_revenue_zar
FROM gold_daily_metrics;
```

**Results:**

| Metric | Value |
|--------|-------|
| **Average Daily Revenue** | **ZAR 2,318.12** |
| Trading Days | 29 days |
| Total Revenue | ZAR 67,225.49 |

**Interpretation:**
- Platform earns approximately **ZAR 2,318** per day in trading fees
- Over the 29-day period, total revenue was **ZAR 67,225**
- Average effective fee rate: ~0.045% (R 67,225 / R 149.4M)
- This reflects the tiered fee structure (Retail 0.10% → VIP 0.02%)

---

## Question 3: Top 3 Trading Pairs by Revenue

**Query:**
```sql
SELECT
    pair_id,
    num_trades,
    total_volume as volume_zar,
    total_revenue as revenue_zar
FROM gold_pair_revenue
ORDER BY total_revenue DESC
LIMIT 3;
```

**Results:**

| Rank | Pair | Trades | Volume (ZAR) | Revenue (ZAR) | % of Total Revenue |
|------|------|--------|--------------|---------------|-------------------|
| **1** | **BTC-ZAR** | 1,612 | 55,142,403.08 | **27,443.17** | **40.8%** |
| **2** | **SOL-ZAR** | 729 | 63,277,560.70 | **23,364.91** | **34.8%** |
| **3** | **ETH-ZAR** | 1,353 | 18,990,406.67 | **9,753.03** | **14.5%** |
| | **TOTAL (Top 3)** | **3,694** | **137,410,370.45** | **60,561.11** | **90.1%** |

**Interpretation:**
- **BTC-ZAR leads in revenue** with ZAR 27,443 (40.8% of total)
- **SOL-ZAR** is a close second with ZAR 23,365 (34.8%)
  - Note: SOL-ZAR has highest volume (ZAR 63.3M) but lower revenue than BTC-ZAR
  - This suggests SOL traders may be in higher tiers with lower fee rates
- **Top 3 pairs account for 90.1% of total revenue** - high concentration
- These three pairs are critical to platform revenue and require priority focus

---

## Question 4: Revenue Concentration Analysis

**Query:**
```sql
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
```

**Results - Top 10% Analysis:**

| Segment | Users | Revenue (ZAR) | % of Total Revenue |
|---------|-------|---------------|-------------------|
| **Top 10%** | **30 users** | **37,626.35** | **55.97%** |

**Results - Revenue by Decile:**

| Decile | Users | Revenue (ZAR) | % of Total | Cumulative % |
|--------|-------|---------------|-----------|--------------|
| **1 (Top 10%)** | 30 | 37,626.35 | **55.97%** | 55.97% |
| 2 | 30 | 8,772.92 | 13.05% | 69.02% |
| 3 | 30 | 5,641.49 | 8.39% | 77.41% |
| 4 | 30 | 4,122.46 | 6.13% | 83.54% |
| 5 | 30 | 3,249.13 | 4.83% | 88.37% |
| 6 | 30 | 2,646.59 | 3.94% | 92.31% |
| 7 | 30 | 2,079.83 | 3.09% | 95.40% |
| 8 | 30 | 1,540.76 | 2.29% | 97.69% |
| 9 | 30 | 1,028.63 | 1.53% | 99.22% |
| 10 (Bottom 10%) | 30 | 517.35 | 0.77% | 100.00% |

**Interpretation:**

**Revenue Concentration is HIGH:**
- **Top 10% of users (30 users) generate 55.97% of total revenue**
- **Top 20% of users generate 69.02% of revenue**
- **Top 30% of users generate 77.41% of revenue**
- **Bottom 60% of users contribute only 12% of revenue**

**Gini Coefficient:** 0.644 (HIGH inequality - calculated separately)

**Business Implications:**
- **High dependency on small user base** - losing even 5 top users would significantly impact revenue
- **VIP retention is critical** - these users are disproportionately valuable
- **Concentration risk** - revenue volatility tied to behavior of few users
- **Growth opportunity** - vast majority of users (bottom 90%) have potential to increase contribution

---

## Summary of Findings

| Question | Key Finding | Value |
|----------|-------------|-------|
| **Q1** | Avg Daily Volume | **ZAR 5,150,719** |
| **Q2** | Avg Daily Revenue | **ZAR 2,318** |
| **Q3** | Top Pair (BTC-ZAR) | **40.8% of revenue** |
| **Q3** | Top 3 Pairs Combined | **90.1% of revenue** |
| **Q4** | Top 10% Users | **55.97% of revenue** |
| **Q4** | Gini Coefficient | **0.644 (HIGH)** |

**Critical Insights:**
1. ✅ Healthy daily trading volume (~ZAR 5.15M)
2. ⚠️ Revenue highly concentrated in top users (55.97% from 10%)
3. ⚠️ Pair revenue also concentrated (BTC + SOL = 75.6%)
4. 💡 Strong potential to grow revenue from broader user base

---

## Files Referenced

**SQL Queries:**
- Source: `02_part_one_required/sql_queries/05_answer_questions.sql`
- Database: `04_database_store/valr_analysis.db`

**Gold Layer Tables Used:**
- `gold_daily_metrics` - Pre-aggregated daily statistics
- `gold_pair_revenue` - Revenue by trading pair
- `gold_user_revenue` - Revenue by user

**Raw Output:**
- `query_results/core_questions_results.txt` - Raw SQL output

---

**Generated:** November 16, 2024
**Analyst:** Mahmud
