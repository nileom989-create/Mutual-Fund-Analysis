-- Bluestock Mutual Fund Analytics: SQLite Star Schema
PRAGMA foreign_keys = ON;


CREATE TABLE IF NOT EXISTS dim_fund (
    "amfi_code" INTEGER PRIMARY KEY,
    "fund_house" TEXT,
    "scheme_name" TEXT,
    "category" TEXT,
    "sub_category" TEXT,
    "plan" TEXT,
    "launch_date" TEXT,
    "benchmark" TEXT,
    "expense_ratio_pct" REAL,
    "exit_load_pct" REAL,
    "min_sip_amount" INTEGER,
    "min_lumpsum_amount" INTEGER,
    "fund_manager" TEXT,
    "risk_category" TEXT,
    "sebi_category_code" TEXT
);

CREATE TABLE IF NOT EXISTS dim_date (
    "date_key" TEXT PRIMARY KEY,
    "year" INTEGER,
    "quarter" INTEGER,
    "month" INTEGER,
    "month_name" TEXT,
    "day" INTEGER,
    "day_of_week" TEXT,
    "is_weekend" INTEGER
);

CREATE TABLE IF NOT EXISTS fact_aum (
    "date" TEXT,
    "fund_house" TEXT,
    "aum_lakh_crore" REAL,
    "aum_crore" INTEGER,
    "num_schemes" INTEGER
);

CREATE TABLE IF NOT EXISTS benchmark_indices (
    "date" TEXT,
    "index_name" TEXT,
    "close_value" REAL
);

CREATE TABLE IF NOT EXISTS category_inflows (
    "month" TEXT,
    "category" TEXT,
    "net_inflow_crore" REAL
);

CREATE TABLE IF NOT EXISTS industry_folio_count (
    "month" TEXT,
    "total_folios_crore" REAL,
    "equity_folios_crore" REAL,
    "debt_folios_crore" REAL,
    "hybrid_folios_crore" REAL,
    "others_folios_crore" REAL
);

CREATE TABLE IF NOT EXISTS fact_transactions (
    "investor_id" TEXT,
    "transaction_date" TEXT,
    "amfi_code" INTEGER,
    "transaction_type" TEXT,
    "amount_inr" INTEGER,
    "state" TEXT,
    "city" TEXT,
    "city_tier" TEXT,
    "age_group" TEXT,
    "gender" TEXT,
    "annual_income_lakh" REAL,
    "payment_mode" TEXT,
    "kyc_status" TEXT,
    FOREIGN KEY ("amfi_code") REFERENCES dim_fund("amfi_code"),
    FOREIGN KEY ("transaction_date") REFERENCES dim_date("date_key")
);

CREATE TABLE IF NOT EXISTS monthly_sip_inflows (
    "month" TEXT,
    "sip_inflow_crore" INTEGER,
    "active_sip_accounts_crore" REAL,
    "new_sip_accounts_lakh" REAL,
    "sip_aum_lakh_crore" REAL,
    "yoy_growth_pct" REAL
);

CREATE TABLE IF NOT EXISTS fact_nav (
    "amfi_code" INTEGER,
    "date" TEXT,
    "nav" REAL,
    FOREIGN KEY ("amfi_code") REFERENCES dim_fund("amfi_code"),
    FOREIGN KEY ("date") REFERENCES dim_date("date_key")
);

CREATE TABLE IF NOT EXISTS portfolio_holdings (
    "amfi_code" INTEGER,
    "stock_symbol" TEXT,
    "stock_name" TEXT,
    "sector" TEXT,
    "weight_pct" REAL,
    "market_value_cr" REAL,
    "current_price_inr" REAL,
    "portfolio_date" TEXT
);

CREATE TABLE IF NOT EXISTS fact_performance (
    "amfi_code" INTEGER PRIMARY KEY,
    "scheme_name" TEXT,
    "fund_house" TEXT,
    "category" TEXT,
    "plan" TEXT,
    "return_1yr_pct" REAL,
    "return_3yr_pct" REAL,
    "return_5yr_pct" REAL,
    "benchmark_3yr_pct" REAL,
    "alpha" REAL,
    "beta" REAL,
    "sharpe_ratio" REAL,
    "sortino_ratio" REAL,
    "std_dev_ann_pct" REAL,
    "max_drawdown_pct" REAL,
    "aum_crore" INTEGER,
    "expense_ratio_pct" REAL,
    "morningstar_rating" INTEGER,
    "risk_grade" TEXT,
    "return_anomaly_flag" INTEGER,
    "expense_ratio_valid" INTEGER,
    FOREIGN KEY ("amfi_code") REFERENCES dim_fund("amfi_code")
);
