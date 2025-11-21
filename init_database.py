#!/usr/bin/env python3
"""
VALR Database Initialization Script

This script initializes the VALR analysis database by:
1. Creating a fresh SQLite database
2. Loading Bronze layer (raw CSV data)
3. Creating Silver layer (cleaned/transformed data)
4. Creating Gold layer (aggregated business metrics)

Usage:
    python init_database.py

Requirements:
    - Python 3.7+
    - CSV files in 00_data/ folder (users.csv, pairs.csv, trades.csv)
    - SQL files in 02_part_one_required/sql_queries/
"""

import sqlite3
import os
import sys
from pathlib import Path


def print_banner(message):
    """Print a formatted banner message."""
    print("\n" + "=" * 80)
    print(f"  {message}")
    print("=" * 80)


def execute_sql_file(conn, sql_file_path, description):
    """Execute a SQL file against the database connection."""
    print(f"\n→ {description}")
    print(f"  File: {sql_file_path}")

    if not sql_file_path.exists():
        print(f"   ERROR: File not found: {sql_file_path}")
        return False

    try:
        with open(sql_file_path, 'r') as f:
            sql_content = f.read()

        # Split into individual statements (skip .import commands)
        statements = []
        for statement in sql_content.split(';'):
            statement = statement.strip()
            # Skip .import commands (will be handled by subprocess)
            if statement and not statement.startswith('.'):
                statements.append(statement)

        # Execute each statement
        cursor = conn.cursor()
        for statement in statements:
            if statement:
                cursor.execute(statement)

        conn.commit()
        print(f"  ✓ SUCCESS")
        return True

    except sqlite3.Error as e:
        print(f"   ERROR: {e}")
        return False


def load_bronze_with_cli(db_path, sql_file_path, root_dir):
    """Load Bronze layer using sqlite3 CLI (handles .import commands)."""
    print(f"\n→ Loading Bronze Layer (CSV Import)")
    print(f"  Database: {db_path}")
    print(f"  SQL File: {sql_file_path}")

    if not sql_file_path.exists():
        print(f"   ERROR: File not found: {sql_file_path}")
        return False

    # Read SQL file and fix paths
    with open(sql_file_path, 'r') as f:
        sql_content = f.read()

    # Adjust paths in .import commands
    sql_content = sql_content.replace('../00_data/', '../../00_data/')

    # Create temporary SQL file with corrected paths
    import tempfile
    temp_sql = tempfile.NamedTemporaryFile(mode='w', suffix='.sql', delete=False)
    temp_sql.write(sql_content)
    temp_sql.close()

    # Change to sql_queries directory so relative paths work
    original_dir = os.getcwd()
    sql_dir = sql_file_path.parent
    os.chdir(sql_dir)

    # Adjust database path to be relative from new directory
    rel_db_path = os.path.relpath(db_path, sql_dir)

    try:
        import subprocess
        result = subprocess.run(
            ['sqlite3', str(rel_db_path)],
            stdin=open(temp_sql.name),
            capture_output=True,
            text=True
        )

        # Clean up temp file
        os.unlink(temp_sql.name)

        if result.returncode != 0:
            print(f"  ❌ ERROR: {result.stderr}")
            return False

        # Print output (verification messages)
        if result.stdout:
            for line in result.stdout.split('\n'):
                if line.strip():
                    print(f"  {line}")

        print(f"  ✓ SUCCESS")
        return True

    except FileNotFoundError:
        print("  ❌ ERROR: sqlite3 CLI not found in PATH")
        print("  Please install SQLite CLI tools")
        return False
    except Exception as e:
        print(f"  ❌ ERROR: {e}")
        return False
    finally:
        os.chdir(original_dir)
        # Clean up temp file if it still exists
        try:
            os.unlink(temp_sql.name)
        except:
            pass


def verify_database(conn):
    """Verify database has been initialized correctly."""
    print_banner("VERIFYING DATABASE")

    cursor = conn.cursor()

    # Check Bronze tables
    print("\n Bronze Layer:")
    for table in ['bronze_users', 'bronze_pairs', 'bronze_trades']:
        count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table}: {count:,} rows")

    # Check Silver tables
    print("\n🔧 Silver Layer:")
    for table in ['silver_users', 'silver_pairs', 'silver_trades']:
        count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table}: {count:,} rows")

    # Check Gold tables
    print("\n🏆 Gold Layer:")
    for table in ['gold_daily_metrics', 'gold_pair_revenue', 'gold_user_revenue']:
        count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table}: {count:,} rows")

    # Check views (backward compatibility)
    print("\n👁️  Views:")
    for view in ['users', 'pairs', 'trades']:
        count = cursor.execute(f"SELECT COUNT(*) FROM {view}").fetchone()[0]
        print(f"  {view}: {count:,} rows")

    print("\n Database initialization complete!")


def main():
    """Main initialization workflow."""
    print_banner("VALR DATABASE INITIALIZATION")

    # Setup paths
    root_dir = Path(__file__).parent
    db_path = root_dir / "04_database_store" / "valr_analysis.db"
    sql_dir = root_dir / "02_part_one_required" / "sql_queries"

    print(f"\nRoot Directory: {root_dir}")
    print(f"Database Path: {db_path}")
    print(f"SQL Directory: {sql_dir}")

    # Verify CSV files exist
    data_dir = root_dir / "00_data"
    csv_files = ['users.csv', 'pairs.csv', 'trades.csv']

    print(f"\n📁 Checking CSV files in {data_dir}:")
    for csv_file in csv_files:
        csv_path = data_dir / csv_file
        if csv_path.exists():
            size = csv_path.stat().st_size
            print(f"  ✓ {csv_file} ({size:,} bytes)")
        else:
            print(f"   {csv_file} NOT FOUND")
            print("\nERROR: Missing required CSV files. Cannot proceed.")
            sys.exit(1)

    # Create database directory if it doesn't exist
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # Remove existing database
    if db_path.exists():
        print(f"\n🗑️  Removing existing database: {db_path}")
        db_path.unlink()

    # Initialize database
    print(f"\n📝 Creating new database: {db_path}")

    # Step 1: Load Bronze Layer (using sqlite3 CLI for .import support)
    print_banner("STEP 1: BRONZE LAYER (Raw Data)")
    bronze_sql = sql_dir / "01_setup_bronze.sql"

    if not load_bronze_with_cli(db_path, bronze_sql, root_dir):
        print("\n Bronze layer initialization failed. Exiting.")
        sys.exit(1)

    # Connect to database for remaining steps
    conn = sqlite3.connect(db_path)

    # Step 2: Create Silver Layer
    print_banner("STEP 2: SILVER LAYER (Cleaned & Transformed)")
    silver_sql = sql_dir / "03_create_silver.sql"

    if not execute_sql_file(conn, silver_sql, "Creating Silver Layer"):
        print("\n Silver layer creation failed. Exiting.")
        sys.exit(1)

    # Step 3: Create Gold Layer
    print_banner("STEP 3: GOLD LAYER (Business Metrics)")
    gold_sql = sql_dir / "04_create_gold.sql"

    if not execute_sql_file(conn, gold_sql, "Creating Gold Layer"):
        print("\n Gold layer creation failed. Exiting.")
        sys.exit(1)

    # Verify database
    verify_database(conn)

    # Close connection
    conn.close()

    print_banner("INITIALIZATION COMPLETE ")
    print(f"\nDatabase ready at: {db_path}")
    print(f"\nYou can now:")
    print(f"  1. Run SQL queries from: {sql_dir}")
    print(f"  2. Open Jupyter notebook: 05_general_notebook/valr_data_analysis.ipynb")
    print(f"  3. Generate visualizations: cd 03_part_two_growth && python python_analysis/deep_analysis.py")


if __name__ == "__main__":
    main()
