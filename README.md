# VALR Data Analyst Assessment - Mahmud

- **Contact:** oyinn@outlook.com
- **Submission Date:** November 17, 2024
- **Analysis Period:** October 15 - November 12, 2024 (29 days)

---

# Architecture: Medallion Architecture

![System Architecture](00_data/system_architecture/system_archi.png)

The project follows a Medallion Architecture (Bronze → Silver → Gold) to ensure data quality, reproducibility, and clear separation of concerns. Each layer serves a distinct purpose—from raw ingestion to business-ready analytics.

### Overview

This architecture provides a structured approach to building the analysis pipeline:

- Bronze Layer – Raw ingestion of users.csv, pairs.csv, and trades.csv with no transformations applied.

- Silver Layer – Cleaned and enriched data: fee rates, trade values, normalized timestamps, and validated relationships.

- Gold Layer – Aggregated business tables used to answer Part 1 and Part 2 questions (daily metrics, pair revenue, user revenue).

### Tech Stack & Requirements

| Category | Tools / Technologies | Purpose |
|---------|------------------------|---------|
| **Database** | SQLite 3 | Data storage for Bronze → Silver → Gold layers |
| **Language** | Python 3.9+ | Analysis, transformations, visualization scripts |
| **Query Engine** | SQL (CTEs, Window Functions) | ETL logic, aggregations, business metrics |
| **EDA Environment** | Jupyter Notebook | Exploratory data analysis & validation |
| **Python Libraries** | pandas, numpy, matplotlib, seaborn, scipy, sqlite3 | Data manipulation, statistics, plotting, DB connection |
| **System Requirements** | macOS / Linux / Windows, SQLite CLI, 1 GB RAM | Lightweight, no external dependencies |


---

### Why Medallion Architecture?

- Ensures data integrity by keeping raw and processed data separate
- Creates repeatable, transparent transformations
- Supports scalable analysis, enabling new tables and insights without reprocessing raw files
- Mirrors modern data engineering practices used in production pipelines
- Interactive Diagram: 🔗 https://app.eraser.io/workspace/LmhgfZJeqAJYZPwlTEHJ?origin=share
---

## PRIMARY SUBMISSION FILES (For Review)

**Notion Documentation:** https://www.notion.so/oasiscorp/Mahmud-VALR-Data-Analyst-Assessment-2acd3185c01781ca9feee1c1596901e3?source=copy_link

> **Note:** This repository contains the full reproducible submission. The Notion link provides a formatted version for easier reading, but all required deliverables are included locally.

### Part 1: Required Questions (SQL Analysis)

**Main Deliverable:** `02_part_one_required/PART1_INSIGHTS_SUMMARY.md`
- Executive summary of all 4 questions
- Key findings and business insights
- **START HERE for Part 1 review**

**SQL Queries:** `02_part_one_required/sql_queries/05_answer_questions.sql`
- All 4 required questions answered
- Executable against included database
- Commented with methodology

**Visualizations:** `02_part_one_required/visualizations/`
- `fig1_daily_trends.png` - Q1 & Q2 (volume, revenue trends)
- `fig2_pair_revenue.png` - Q3 (pair performance)
- `fig3_concentration.png` - Q4 (revenue distribution)
- `fig4_tier_analysis.png` - Tier breakdown

**Detailed Report:** `02_part_one_required/README.md`
- Complete narrative with data stories
- Methodology explanation
- Supporting analysis

---

### Part 2: Growth Team Insights (Bonus)

**Main Deliverable:** `03_part_two_growth/GROWTH_INSIGHTS_REPORT.md`
- 6 actionable insights for growth team
- Strategic recommendations (P0/P1/P2 framework)
- Implementation roadmap
- Risk analysis

**Quick Reference:** `03_part_two_growth/README.md`
- Summary of key insights
- Opportunities and risks
- Quick wins identified

**Visualizations:** `03_part_two_growth/visualizations/`
- `insight1_user_lifecycle.png` - User engagement & activation
- `insight2_temporal_anomalies.png` - Trading time patterns
- `insight3_tier_opportunities.png` - Tier performance analysis
- `insight4_cross_sell.png` - Cross-pair engagement
- `insight5_risk_analysis.png` - Revenue concentration curve
- `insight6_predictive_indicators.png` - Buy/sell balance

---

### Complete Analysis Notebook

**Jupyter Notebook:** `05_general_notebook/valr_data_analysis.ipynb`
- Full exploratory data analysis (EDA)
- All calculations and validations
- Reproducible methodology
- Generated charts in `05_general_notebook/eda_visuals/` and `analysis_visuals/`

---

### Data Dictionary

**Complete Reference:** `01_data_dictionary/DATA_DICTIONARY.md`
- All tables, fields, data types
- Business rules and constraints
- Quality checks performed

**Quick Reference:** `01_data_dictionary/QUICK_REFERENCE.md`
- One-page cheat sheet
- Key metrics and calculations

---

## SUPPORTING FILES

### Database

**Pre-Built Database:** `04_database_store/valr_analysis.db` (2.8 MB)
- Ready to query immediately
- No setup required
- Contains all Bronze-Silver-Gold layers

**Database Init Script:** `init_database.py`
- Rebuilds database from scratch (optional)
- Validates all layers
- See "Database Initialization" section below

### Source Data

**CSV Files:** `00_data/`
- `users.csv` - 300 users across 4 tiers
- `pairs.csv` - 8 trading pairs (BTC-ZAR, ETH-ZAR, etc.)
- `trades.csv` - 7,392 trades

### SQL Layer Setup

**Bronze Layer:** `02_part_one_required/sql_queries/01_setup_bronze.sql`
- Raw CSV import with timestamps
- Creates views for backward compatibility

**Silver Layer:** `02_part_one_required/sql_queries/03_create_silver.sql`
- Cleaned data with calculated fields
- Adds fee_rate, trade_value, revenue columns

**Gold Layer:** `02_part_one_required/sql_queries/04_create_gold.sql`
- Pre-aggregated business metrics
- Optimized for querying (answers Q1-Q4)

**Exploratory Analysis:** `02_part_one_required/sql_queries/02_eda_bronze.sql`
- Data quality checks
- Statistical summaries

### Python Analysis

**Part 1 Visualizations:** `02_part_one_required/python_analysis/visualizations_methodology.ipynb`
- Code that generated Part 1 charts
- Methodology documentation

**Part 2 Visualizations:** `03_part_two_growth/python_analysis/deep_analysis.py`
- Script to regenerate all 6 growth insights charts
- Run: `cd 03_part_two_growth && python python_analysis/deep_analysis.py`

**Growth Insights SQL:** `03_part_two_growth/sql_queries/core_sql_insights.sql`
- Additional analysis queries for Part 2

---

## QUICK REVIEW PATHS

### 5-Minute Review (Executives)
1. Read `02_part_one_required/PART1_INSIGHTS_SUMMARY.md`
2. View 4 visualizations in `02_part_one_required/visualizations/`
3. Skim `03_part_two_growth/README.md` for growth opportunities

**Key Findings:**
- Q1: Avg daily volume = **ZAR 5,150,719**
- Q2: Avg daily revenue = **ZAR 2,318**
- Q3: Top pair (SOL-ZAR) = **34.8%** of revenue
- Q4: Top 10% users = **55.97%** of revenue (HIGH concentration)

### 30-Minute Review (Technical)
1. Above, plus:
2. Review SQL queries in `02_part_one_required/sql_queries/05_answer_questions.sql`
3. Read `02_part_one_required/README.md` (data stories)
4. Read `03_part_two_growth/GROWTH_INSIGHTS_REPORT.md` (6 insights)

### Deep Dive (60+ minutes)
1. All above, plus:
2. Open `05_general_notebook/valr_data_analysis.ipynb`
3. Review all methodology sections
4. Examine database structure: `sqlite3 04_database_store/valr_analysis.db`
5. Review Python analysis code

---

## DATABASE INITIALIZATION (Optional)

The submission includes a **pre-built database** - no setup required!

### Option 1: Use Pre-Built Database (Recommended)
- Database is ready at `04_database_store/valr_analysis.db`
- All SQL queries work immediately
- Jupyter notebook runs without setup

### Option 2: Rebuild Database from Scratch

**Using Init Script (Automated):**
```bash
cd Mahmud_VALR_Submission
python init_database.py
```

**Expected Output:**
```
✓ bronze_users: 300 rows
✓ bronze_pairs: 8 rows
✓ bronze_trades: 7,392 rows
✓ silver_users: 300 rows
✓ silver_pairs: 8 rows
✓ silver_trades: 7,392 rows
✓ gold_daily_metrics: 29 rows
✓ gold_pair_revenue: 8 rows
✓gold_user_revenue: 300 rows
```

**Requirements:**
- Python 3.7+
- SQLite CLI tools (for CSV import)

**Manual SQL Execution (Alternative):**
```bash
cd 02_part_one_required/sql_queries

# Step 1: Bronze layer
sqlite3 ../../04_database_store/valr_analysis.db < 01_setup_bronze.sql

# Step 2: Silver layer
sqlite3 ../../04_database_store/valr_analysis.db < 03_create_silver.sql

# Step 3: Gold layer
sqlite3 ../../04_database_store/valr_analysis.db < 04_create_gold.sql
```

---

## FOLDER STRUCTURE

```
Mahmud_VALR_Submission/
│
├── 00_data/                              # Source CSV files
│   ├── users.csv                         # 300 users, 4 tiers
│   ├── pairs.csv                         # 8 trading pairs
│   └── trades.csv                        # 7,392 trades
│
├── 01_data_dictionary/                   # Data documentation
│   ├── DATA_DICTIONARY.md                # Complete field reference
│   ├── QUICK_REFERENCE.md                # One-page cheat sheet
│   └── README.md                         # Dictionary overview
│
├── 02_part_one_required/                 # PART 1 (Required Questions)
│   ├── PART1_INSIGHTS_SUMMARY.md         # PRIMARY DELIVERABLE
│   ├── README.md                         # Detailed insights + stories
│   ├── sql_queries/
│   │   ├── 01_setup_bronze.sql           # Database initialization
│   │   ├── 02_eda_bronze.sql             # Exploratory analysis
│   │   ├── 03_create_silver.sql          # Silver layer creation
│   │   ├── 04_create_gold.sql            # Gold layer creation
│   │   └── 05_answer_questions.sql       # 4 REQUIRED QUESTIONS
│   ├── python_analysis/
│   │   └── visualizations_methodology.ipynb
│   └── visualizations/                   #  4 CHARTS
│       ├── fig1_daily_trends.png
│       ├── fig2_pair_revenue.png
│       ├── fig3_concentration.png
│       └── fig4_tier_analysis.png
│
├── 03_part_two_growth/                   #  PART 2 (Growth Insights)
│   ├── GROWTH_INSIGHTS_REPORT.md         #  PRIMARY DELIVERABLE
│   ├── README.md                         # Quick reference guide
│   ├── sql_queries/
│   │   └── core_sql_insights.sql         # Growth analysis queries
│   ├── python_analysis/
│   │   └── deep_analysis.py              # Visualization generator
│   └── visualizations/                   #  6 INSIGHT CHARTS
│       ├── insight1_user_lifecycle.png
│       ├── insight2_temporal_anomalies.png
│       ├── insight3_tier_opportunities.png
│       ├── insight4_cross_sell.png
│       ├── insight5_risk_analysis.png
│       └── insight6_predictive_indicators.png
│
├── 04_database_store/
│   └── valr_analysis.db                  #  PRE-BUILT DATABASE (2.8 MB)
│
├── 05_general_notebook/                  #  COMPLETE ANALYSIS
│   ├── valr_data_analysis.ipynb          # Full EDA + methodology
│   ├── eda_visuals/                      # EDA charts
│   │   ├── eda_overview.png
│   │   └── time_analysis.png
│   └── analysis_visuals/                 # Additional charts
│       ├── revenue_concentration.png
│       └── additional_insights.png
│
├── init_database.py                      # Database rebuild script
└── README.md                             # This file
```

---

## ARCHITECTURE: BRONZE-SILVER-GOLD MEDALLION

### Bronze Layer (Raw Data)
**Tables:** `bronze_users`, `bronze_pairs`, `bronze_trades`
- Immutable copy of CSV data
- Added `loaded_at` timestamps for audit trail
- 9 total columns preserved exactly as source

**Views:** `users`, `pairs`, `trades` (backward compatibility)

### Silver Layer (Cleaned & Transformed)
**Tables:** `silver_users`, `silver_pairs`, `silver_trades`
- Type conversions (TEXT → REAL for dates, prices)
- Calculated columns: `fee_rate`, `trade_value`, `revenue`
- Indexed for query performance

### Gold Layer (Business Metrics)
**Tables:** `gold_daily_metrics`, `gold_pair_revenue`, `gold_user_revenue`
- Pre-aggregated business KPIs
- Optimized for reporting (answers Q1-Q4 directly)
- Reduced query complexity

**Database Verification:**
```bash
sqlite3 04_database_store/valr_analysis.db ".tables"
# Should show: 9 tables + 3 views
```

---

## DATA SUMMARY

**Dataset Overview:**
- **Period:** 29 days (Oct 15 - Nov 12, 2024)
- **Users:** 300 (74.7% Retail, 18.3% Advanced, 3.7% Institutional, 3.3% VIP)
- **Pairs:** 8 (BTC-ZAR, ETH-ZAR, SOL-ZAR, USDT-ZAR, DOT-ZAR, MATIC-ZAR, ADA-ZAR, XRP-ZAR)
- **Trades:** 7,392 total
- **Volume:** ZAR 149,457,878 (avg ZAR 5.15M/day)
- **Revenue:** ZAR 67,234 in fees (avg ZAR 2,318/day)

**Data Quality:** ✅ 100% complete
- No NULL values
- No duplicates
- No orphan records
- 100% user activation rate

---

## KEY INSIGHTS PREVIEW

### Part 1: Required Questions

**Q1: Average Daily Trading Volume**
→ **ZAR 5,150,719** across 29 days (stable trend)

**Q2: Average Daily Revenue**
→ **ZAR 2,318** with growth trend (+ZAR 127/week)

**Q3: Top Revenue-Generating Pair**
→ **SOL-ZAR** (34.8% of total revenue, ZAR 23,393)

**Q4: Revenue Concentration**
→ **HIGHLY CONCENTRATED**
- Top 10% of users = 55.97% of revenue
- Top 20% of users = 69.02% of revenue
- Gini coefficient: 0.644

### Part 2: Growth Opportunities

**Immediate Wins:**
- 34 Retail users ready for tier upgrade → +12-18% revenue potential
- Peak hours optimization (51.7% of trades in 8 hours)
- VIP retention program (3.3% of users = 21.4% of revenue)

**Risks Identified:**
- Activation friction: 68% take 30+ days to first trade
- Revenue concentration: Top 10 users = 35.6% of revenue
- High dependency on small user base

---

## RUNNING ANALYSIS

### Execute SQL Queries

```bash
# Answer the 4 required questions
cd 02_part_one_required/sql_queries
sqlite3 ../../04_database_store/valr_analysis.db < 05_answer_questions.sql

# Growth insights queries
cd 03_part_two_growth/sql_queries
sqlite3 ../../04_database_store/valr_analysis.db < core_sql_insights.sql
```

### Generate Visualizations

```bash
# Part 2 growth charts (regenerate all 6)
cd 03_part_two_growth
python python_analysis/deep_analysis.py
# Output: 6 PNG files in visualizations/
```

### Open Jupyter Notebook

```bash
cd 05_general_notebook
jupyter notebook valr_data_analysis.ipynb
# Full analysis with EDA, calculations, and methodology
```

---

## TECHNICAL DETAILS

**SQL Features Used:**
- Common Table Expressions (CTEs)
- Window functions (ROW_NUMBER, RANK, PERCENT_RANK)
- Complex aggregations and GROUP BY
- Self-joins and subqueries
- Statistical calculations (Gini coefficient)

**Python Libraries:**
- pandas, numpy (data manipulation)
- matplotlib, seaborn (visualization)
- sqlite3 (database connection)
- scipy (statistical tests)

**Design Patterns:**
- Medallion architecture (Bronze-Silver-Gold)
- Idempotent SQL scripts (DROP IF EXISTS)
- Reproducible analysis (documented notebooks)
- Separation of concerns (data/analysis/presentation)

---

## CONTACT

**Mahmud**
📧 oyinn@outlook.com

**Additional Documentation:**

- Notion Documentation (see link above) - Formatted version for easier reading

---

**Note:** All SQL files use `DROP TABLE IF EXISTS` / `DROP VIEW IF EXISTS` for safe re-execution. The database initialization is fully idempotent.
