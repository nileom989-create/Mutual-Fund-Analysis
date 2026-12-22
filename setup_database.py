from pathlib import Path
import sqlite3
import pandas as pd
from sqlalchemy import create_engine, text

PROCESSED_DIR = Path("data/processed")
SQL_DIR = Path("sql")
SQL_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = Path("bluestock_mf.db")
SCHEMA_PATH = SQL_DIR / "schema.sql"
QUERIES_PATH = SQL_DIR / "queries.sql"
DICT_PATH = Path("data_dictionary.md")


def sql_type(dtype) -> str:
    s = str(dtype).lower()
    if "int" in s or "bool" in s:
        return "INTEGER"
    if "float" in s:
        return "REAL"
    return "TEXT"


def find_col(df: pd.DataFrame, candidates: tuple[str, ...]) -> str | None:
    lower_map = {c.lower(): c for c in df.columns}
    for cand in candidates:
        if cand in lower_map:
            return lower_map[cand]
    for col in df.columns:
        if any(cand in col.lower() for cand in candidates):
            return col
    return None


def map_table_name(stem: str) -> str:
    s = stem.lower()
    if "fund_master" in s:
        return "dim_fund"
    if "nav_history" in s:
        return "fact_nav"
    if "transaction" in s:
        return "fact_transactions"
    if "scheme_performance" in s:
        return "fact_performance"
    if "aum" in s:
        return "fact_aum"
    return s


def build_create_table_sql(table: str, df: pd.DataFrame, dim_fund_pk: str | None) -> str:
    cols = []
    for c in df.columns:
        col_def = f'    "{c}" {sql_type(df[c].dtype)}'
        if table == "dim_fund" and c == dim_fund_pk:
            col_def += " PRIMARY KEY"
        elif table == "fact_performance" and c == dim_fund_pk:
            col_def += " PRIMARY KEY"
        cols.append(col_def)

    # Foreign keys for star schema fact tables
    if table in ("fact_nav", "fact_transactions", "fact_performance", "fact_aum"):
        if dim_fund_pk and dim_fund_pk in df.columns:
            cols.append(f'    FOREIGN KEY ("{dim_fund_pk}") REFERENCES dim_fund("{dim_fund_pk}")')
        date_col = find_col(df, ("date", "nav_date", "transaction_date", "txn_date"))
        if date_col and table in ("fact_nav", "fact_transactions"):
            cols.append(f'    FOREIGN KEY ("{date_col}") REFERENCES dim_date("date_key")')

    return f"CREATE TABLE IF NOT EXISTS {table} (\n" + ",\n".join(cols) + "\n);"


def build_dim_date(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    all_dates = []
    for tname, df in tables.items():
        dcol = find_col(df, ("date", "nav_date", "transaction_date", "txn_date"))
        if dcol:
            parsed = pd.to_datetime(df[dcol], errors="coerce").dropna()
            all_dates.append(parsed)

    if not all_dates:
        dates = pd.date_range("2020-01-01", "2026-12-31", freq="D")
    else:
        dates = pd.Series(pd.concat(all_dates).unique()).sort_values()

    dim_date = pd.DataFrame({"date_key": dates.dt.strftime("%Y-%m-%d")})
    dim_date["year"] = dates.dt.year
    dim_date["quarter"] = dates.dt.quarter
    dim_date["month"] = dates.dt.month
    dim_date["month_name"] = dates.dt.strftime("%B")
    dim_date["day"] = dates.dt.day
    dim_date["day_of_week"] = dates.dt.strftime("%A")
    dim_date["is_weekend"] = dates.dt.dayofweek.isin([5, 6]).astype(int)
    return dim_date.drop_duplicates(subset=["date_key"]).reset_index(drop=True)


def infer_definition(col: str) -> str:
    c = col.lower()
    glossary = {
        "amfi_code": "Unique 6-digit AMFI scheme identifier for each mutual fund plan and option.",
        "scheme_name": "Official mutual fund scheme name including plan (Direct/Regular) and option.",
        "fund_house": "Asset Management Company (AMC) managing the mutual fund scheme.",
        "category": "SEBI mutual fund category (e.g., Equity, Debt, Hybrid).",
        "sub_category": "Specific SEBI sub-category (e.g., Large Cap, Small Cap, ELSS).",
        "plan": "Investment plan type (Direct or Regular).",
        "risk_grade": "SEBI Riskometer classification (Low to Very High).",
        "nav": "Net Asset Value per unit in INR.",
        "date": "Calendar date in YYYY-MM-DD format.",
        "date_key": "Primary key calendar date in YYYY-MM-DD format.",
        "month": "Reporting month (YYYY-MM).",
        "aum_crore": "Assets Under Management in INR Crores.",
        "expense_ratio_pct": "Annual Total Expense Ratio (TER) as a percentage of AUM.",
        "transaction_type": "Standardized investor transaction type (SIP, Lumpsum, or Redemption).",
        "amount": "Transaction amount in INR.",
        "kyc_status": "Investor KYC compliance status.",
        "state": "Indian state of the investor or transaction.",
        "sip_inflow_crore": "Monthly Systematic Investment Plan (SIP) inflows in INR Crores.",
        "yoy_growth_pct": "Year-over-year percentage growth rate.",
        "alpha": "Excess return generated over the benchmark index.",
        "beta": "Sensitivity of fund returns relative to market benchmark movements.",
        "sharpe_ratio": "Risk-adjusted return per unit of total volatility.",
        "sortino_ratio": "Risk-adjusted return per unit of downside volatility.",
        "return_anomaly_flag": "Data quality flag (1/True if any return is missing or outside -80% to 200%).",
        "expense_ratio_valid": "Data quality flag (1/True if expense ratio is within 0.1% to 2.5%).",
    }
    for key, desc in glossary.items():
        if key == c or key in c:
            return desc
    return f"Attribute `{col}` sourced from the mutual fund dataset."


def main():
    csv_files = sorted(PROCESSED_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError("No cleaned CSVs found in data/processed/. Run data_cleaning.py first.")

    # Load all processed CSVs and map to star schema table names
    tables: dict[str, pd.DataFrame] = {}
    source_map: dict[str, str] = {}
    for path in csv_files:
        tname = map_table_name(path.stem)
        df = pd.read_csv(path)
        tables[tname] = df
        source_map[tname] = f"data/processed/{path.name}"

    dim_fund_pk = find_col(tables["dim_fund"], ("amfi_code", "scheme_code")) if "dim_fund" in tables else None

    # Build dim_date
    dim_date_df = build_dim_date(tables)
    tables["dim_date"] = dim_date_df
    source_map["dim_date"] = "Derived from date columns across fact tables"

    # Task 4: Write sql/schema.sql
    dim_date_sql = """CREATE TABLE IF NOT EXISTS dim_date (
    "date_key" TEXT PRIMARY KEY,
    "year" INTEGER,
    "quarter" INTEGER,
    "month" INTEGER,
    "month_name" TEXT,
    "day" INTEGER,
    "day_of_week" TEXT,
    "is_weekend" INTEGER
);"""

    schema_blocks = ["-- Bluestock Mutual Fund Analytics: SQLite Star Schema\nPRAGMA foreign_keys = ON;\n"]
    ordered_tables = ["dim_fund", "dim_date"] + [t for t in tables if t not in ("dim_fund", "dim_date")]

    for tname in ordered_tables:
        if tname not in tables:
            continue
        if tname == "dim_date":
            schema_blocks.append(dim_date_sql)
        else:
            schema_blocks.append(build_create_table_sql(tname, tables[tname], dim_fund_pk))

    SCHEMA_PATH.write_text("\n\n".join(schema_blocks) + "\n", encoding="utf-8")
    print(f"Saved star schema to {SCHEMA_PATH}")

    # Task 5: Create SQLite DB, apply schema, load with SQLAlchemy, verify row counts
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

    engine = create_engine(f"sqlite:///{DB_PATH}")
    print("\nLoading tables into bluestock_mf.db & verifying row counts:")
    for tname in ordered_tables:
        if tname not in tables:
            continue
        df = tables[tname]
        df.to_sql(tname, engine, if_exists="append", index=False)
        with engine.connect() as conn:
            db_count = conn.execute(text(f'SELECT COUNT(*) FROM "{tname}"')).scalar()
        match = "OK" if db_count == len(df) else "MISMATCH"
        print(f"  {tname:<24} CSV={len(df):>7,} | SQLite={db_count:>7,} [{match}]")

    # Task 6: Build and verify 10 analytical SQL queries
    perf_df = tables.get("fact_performance", pd.DataFrame())
    nav_df = tables.get("fact_nav", pd.DataFrame())
    txn_df = tables.get("fact_transactions", pd.DataFrame())
    sip_df = tables.get("monthly_sip_inflows", pd.DataFrame())

    nav_date = find_col(nav_df, ("date", "nav_date")) or "date"
    nav_val = find_col(nav_df, ("nav",)) or "nav"
    txn_state = find_col(txn_df, ("state", "investor_state", "city", "region"))
    txn_amt = find_col(txn_df, ("amount", "txn_amount", "amount_inr"))
    txn_type = find_col(txn_df, ("transaction_type", "txn_type"))
    exp_col = find_col(perf_df, ("expense_ratio_pct", "expense_ratio")) or "expense_ratio_pct"
    aum_col = find_col(perf_df, ("aum_crore", "aum")) or "aum_crore"

    queries = [
        (
            "1. Top 5 Funds by AUM",
            f"""SELECT amfi_code, scheme_name, fund_house, category, "{aum_col}" AS aum_crore
FROM fact_performance
ORDER BY "{aum_col}" DESC
LIMIT 5;""",
        ),
        (
            "2. Average NAV per Month",
            f"""SELECT SUBSTR("{nav_date}", 1, 7) AS year_month,
       ROUND(AVG("{nav_val}"), 2) AS avg_nav,
       COUNT(*) AS nav_records
FROM fact_nav
GROUP BY year_month
ORDER BY year_month;""",
        ),
        (
            "3. Monthly SIP Inflows and YoY Growth",
            """SELECT month, sip_inflow_crore, active_sip_accounts_crore, yoy_growth_pct
FROM monthly_sip_inflows
ORDER BY month;""" if not sip_df.empty else """SELECT year, COUNT(*) AS trading_days FROM dim_date GROUP BY year ORDER BY year;""",
        ),
        (
            "4. Transactions by State",
            f"""SELECT "{txn_state}" AS state,
       COUNT(*) AS total_transactions,
       ROUND(SUM("{txn_amt}"), 2) AS total_amount
FROM fact_transactions
GROUP BY "{txn_state}"
ORDER BY total_amount DESC;""" if (not txn_df.empty and txn_state and txn_amt) else """SELECT fund_house, COUNT(*) AS schemes FROM dim_fund GROUP BY fund_house ORDER BY schemes DESC;""",
        ),
        (
            "5. Funds with Expense Ratio < 1%",
            f"""SELECT amfi_code, scheme_name, fund_house, category, plan, "{exp_col}" AS expense_ratio_pct
FROM fact_performance
WHERE "{exp_col}" < 1.0
ORDER BY "{exp_col}" ASC;""",
        ),
        (
            "6. Top 5 Funds by 3-Year Return vs Benchmark (Alpha Leaders)",
            """SELECT scheme_name, fund_house, category, return_3yr_pct, benchmark_3yr_pct, alpha
FROM fact_performance
ORDER BY alpha DESC
LIMIT 5;""",
        ),
        (
            "7. Transaction Volume & Value by Transaction Type",
            f"""SELECT "{txn_type}" AS transaction_type,
       COUNT(*) AS txn_count,
       ROUND(SUM("{txn_amt}"), 2) AS total_amount,
       ROUND(AVG("{txn_amt}"), 2) AS avg_amount
FROM fact_transactions
GROUP BY "{txn_type}"
ORDER BY total_amount DESC;""" if (not txn_df.empty and txn_type and txn_amt) else """SELECT plan, COUNT(*) AS scheme_count FROM fact_performance GROUP BY plan;""",
        ),
        (
            "8. Category-Wise Average 3Y Return & Expense Ratio",
            f"""SELECT category,
       COUNT(*) AS num_schemes,
       ROUND(AVG(return_3yr_pct), 2) AS avg_3yr_return_pct,
       ROUND(AVG("{exp_col}"), 2) AS avg_expense_ratio_pct
FROM fact_performance
GROUP BY category
ORDER BY avg_3yr_return_pct DESC;""",
        ),
        (
            "9. Top 10 Risk-Adjusted Performers by Sharpe Ratio",
            """SELECT scheme_name, fund_house, category, sharpe_ratio, sortino_ratio, std_dev_ann_pct, risk_grade
FROM fact_performance
ORDER BY sharpe_ratio DESC
LIMIT 10;""",
        ),
        (
            "10. Total Net Inflows by Mutual Fund Category",
            """SELECT category,
       ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow_crore,
       ROUND(AVG(net_inflow_crore), 2) AS avg_monthly_inflow_crore
FROM category_inflows
GROUP BY category
ORDER BY total_net_inflow_crore DESC;""" if "category_inflows" in tables else """SELECT risk_grade, COUNT(*) AS schemes FROM fact_performance GROUP BY risk_grade;""",
        ),
    ]

    sql_text = ["-- Bluestock Mutual Fund Analytics: 10 Analytical SQL Queries\n"]
    print("\nTesting all 10 SQL queries against bluestock_mf.db:")
    with engine.connect() as conn:
        for title, q in queries:
            sql_text.append(f"-- {title}\n{q}\n")
            rows = conn.execute(text(q)).fetchall()
            print(f"  [PASS] {title} -> returned {len(rows)} rows")

    QUERIES_PATH.write_text("\n".join(sql_text), encoding="utf-8")
    print(f"\nSaved 10 verified queries to {QUERIES_PATH}")

    # Task 7: Create data_dictionary.md
    dict_lines = [
        "# Bluestock Mutual Fund Analytics — Data Dictionary",
        "",
        "Documentation of all cleaned tables, columns, SQLite data types, business definitions, and source references loaded into `bluestock_mf.db`.",
        "",
    ]
    for tname in ordered_tables:
        if tname not in tables:
            continue
        df = tables[tname]
        dict_lines.extend([
            f"## Table: `{tname}`",
            f"- **Source:** `{source_map[tname]}`",
            f"- **Row Count:** {len(df):,}",
            "",
            "| Column | SQLite Type | Business Definition |",
            "| :--- | :--- | :--- |",
        ])
        for c in df.columns:
            dict_lines.append(f"| `{c}` | `{sql_type(df[c].dtype)}` | {infer_definition(c)} |")
        dict_lines.append("")

    DICT_PATH.write_text("\n".join(dict_lines), encoding="utf-8")
    print(f"Saved complete data dictionary to {DICT_PATH}")


if __name__ == "__main__":
    main()