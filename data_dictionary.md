# Bluestock Mutual Fund Analytics — Data Dictionary

Documentation of all cleaned tables, columns, SQLite data types, business definitions, and source references loaded into `bluestock_mf.db`.

## Table: `dim_fund`
- **Source:** `data/processed/fund_master.csv`
- **Row Count:** 40

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `amfi_code` | `INTEGER` | Unique 6-digit AMFI scheme identifier for each mutual fund plan and option. |
| `fund_house` | `TEXT` | Asset Management Company (AMC) managing the mutual fund scheme. |
| `scheme_name` | `TEXT` | Official mutual fund scheme name including plan (Direct/Regular) and option. |
| `category` | `TEXT` | SEBI mutual fund category (e.g., Equity, Debt, Hybrid). |
| `sub_category` | `TEXT` | SEBI mutual fund category (e.g., Equity, Debt, Hybrid). |
| `plan` | `TEXT` | Investment plan type (Direct or Regular). |
| `launch_date` | `TEXT` | Calendar date in YYYY-MM-DD format. |
| `benchmark` | `TEXT` | Attribute `benchmark` sourced from the mutual fund dataset. |
| `expense_ratio_pct` | `REAL` | Annual Total Expense Ratio (TER) as a percentage of AUM. |
| `exit_load_pct` | `REAL` | Attribute `exit_load_pct` sourced from the mutual fund dataset. |
| `min_sip_amount` | `INTEGER` | Transaction amount in INR. |
| `min_lumpsum_amount` | `INTEGER` | Transaction amount in INR. |
| `fund_manager` | `TEXT` | Attribute `fund_manager` sourced from the mutual fund dataset. |
| `risk_category` | `TEXT` | SEBI mutual fund category (e.g., Equity, Debt, Hybrid). |
| `sebi_category_code` | `TEXT` | SEBI mutual fund category (e.g., Equity, Debt, Hybrid). |

## Table: `dim_date`
- **Source:** `Derived from date columns across fact tables`
- **Row Count:** 1,331

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `date_key` | `TEXT` | Calendar date in YYYY-MM-DD format. |
| `year` | `INTEGER` | Attribute `year` sourced from the mutual fund dataset. |
| `quarter` | `INTEGER` | Attribute `quarter` sourced from the mutual fund dataset. |
| `month` | `INTEGER` | Reporting month (YYYY-MM). |
| `month_name` | `TEXT` | Reporting month (YYYY-MM). |
| `day` | `INTEGER` | Attribute `day` sourced from the mutual fund dataset. |
| `day_of_week` | `TEXT` | Attribute `day_of_week` sourced from the mutual fund dataset. |
| `is_weekend` | `INTEGER` | Attribute `is_weekend` sourced from the mutual fund dataset. |

## Table: `fact_aum`
- **Source:** `data/processed/aum_by_fund_house.csv`
- **Row Count:** 90

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `date` | `TEXT` | Calendar date in YYYY-MM-DD format. |
| `fund_house` | `TEXT` | Asset Management Company (AMC) managing the mutual fund scheme. |
| `aum_lakh_crore` | `REAL` | Attribute `aum_lakh_crore` sourced from the mutual fund dataset. |
| `aum_crore` | `INTEGER` | Assets Under Management in INR Crores. |
| `num_schemes` | `INTEGER` | Attribute `num_schemes` sourced from the mutual fund dataset. |

## Table: `benchmark_indices`
- **Source:** `data/processed/benchmark_indices.csv`
- **Row Count:** 8,050

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `date` | `TEXT` | Calendar date in YYYY-MM-DD format. |
| `index_name` | `TEXT` | Attribute `index_name` sourced from the mutual fund dataset. |
| `close_value` | `REAL` | Attribute `close_value` sourced from the mutual fund dataset. |

## Table: `category_inflows`
- **Source:** `data/processed/category_inflows.csv`
- **Row Count:** 144

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `month` | `TEXT` | Reporting month (YYYY-MM). |
| `category` | `TEXT` | SEBI mutual fund category (e.g., Equity, Debt, Hybrid). |
| `net_inflow_crore` | `REAL` | Attribute `net_inflow_crore` sourced from the mutual fund dataset. |

## Table: `industry_folio_count`
- **Source:** `data/processed/industry_folio_count.csv`
- **Row Count:** 21

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `month` | `TEXT` | Reporting month (YYYY-MM). |
| `total_folios_crore` | `REAL` | Attribute `total_folios_crore` sourced from the mutual fund dataset. |
| `equity_folios_crore` | `REAL` | Attribute `equity_folios_crore` sourced from the mutual fund dataset. |
| `debt_folios_crore` | `REAL` | Attribute `debt_folios_crore` sourced from the mutual fund dataset. |
| `hybrid_folios_crore` | `REAL` | Attribute `hybrid_folios_crore` sourced from the mutual fund dataset. |
| `others_folios_crore` | `REAL` | Attribute `others_folios_crore` sourced from the mutual fund dataset. |

## Table: `fact_transactions`
- **Source:** `data/processed/investor_transactions.csv`
- **Row Count:** 32,778

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `investor_id` | `TEXT` | Attribute `investor_id` sourced from the mutual fund dataset. |
| `transaction_date` | `TEXT` | Calendar date in YYYY-MM-DD format. |
| `amfi_code` | `INTEGER` | Unique 6-digit AMFI scheme identifier for each mutual fund plan and option. |
| `transaction_type` | `TEXT` | Standardized investor transaction type (SIP, Lumpsum, or Redemption). |
| `amount_inr` | `INTEGER` | Transaction amount in INR. |
| `state` | `TEXT` | Indian state of the investor or transaction. |
| `city` | `TEXT` | Attribute `city` sourced from the mutual fund dataset. |
| `city_tier` | `TEXT` | Attribute `city_tier` sourced from the mutual fund dataset. |
| `age_group` | `TEXT` | Attribute `age_group` sourced from the mutual fund dataset. |
| `gender` | `TEXT` | Attribute `gender` sourced from the mutual fund dataset. |
| `annual_income_lakh` | `REAL` | Attribute `annual_income_lakh` sourced from the mutual fund dataset. |
| `payment_mode` | `TEXT` | Attribute `payment_mode` sourced from the mutual fund dataset. |
| `kyc_status` | `TEXT` | Investor KYC compliance status. |

## Table: `monthly_sip_inflows`
- **Source:** `data/processed/monthly_sip_inflows.csv`
- **Row Count:** 48

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `month` | `TEXT` | Reporting month (YYYY-MM). |
| `sip_inflow_crore` | `INTEGER` | Monthly Systematic Investment Plan (SIP) inflows in INR Crores. |
| `active_sip_accounts_crore` | `REAL` | Attribute `active_sip_accounts_crore` sourced from the mutual fund dataset. |
| `new_sip_accounts_lakh` | `REAL` | Attribute `new_sip_accounts_lakh` sourced from the mutual fund dataset. |
| `sip_aum_lakh_crore` | `REAL` | Attribute `sip_aum_lakh_crore` sourced from the mutual fund dataset. |
| `yoy_growth_pct` | `REAL` | Year-over-year percentage growth rate. |

## Table: `fact_nav`
- **Source:** `data/processed/nav_history.csv`
- **Row Count:** 46,000

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `amfi_code` | `INTEGER` | Unique 6-digit AMFI scheme identifier for each mutual fund plan and option. |
| `date` | `TEXT` | Calendar date in YYYY-MM-DD format. |
| `nav` | `REAL` | Net Asset Value per unit in INR. |

## Table: `portfolio_holdings`
- **Source:** `data/processed/portfolio_holdings.csv`
- **Row Count:** 322

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `amfi_code` | `INTEGER` | Unique 6-digit AMFI scheme identifier for each mutual fund plan and option. |
| `stock_symbol` | `TEXT` | Attribute `stock_symbol` sourced from the mutual fund dataset. |
| `stock_name` | `TEXT` | Attribute `stock_name` sourced from the mutual fund dataset. |
| `sector` | `TEXT` | Attribute `sector` sourced from the mutual fund dataset. |
| `weight_pct` | `REAL` | Attribute `weight_pct` sourced from the mutual fund dataset. |
| `market_value_cr` | `REAL` | Attribute `market_value_cr` sourced from the mutual fund dataset. |
| `current_price_inr` | `REAL` | Attribute `current_price_inr` sourced from the mutual fund dataset. |
| `portfolio_date` | `TEXT` | Calendar date in YYYY-MM-DD format. |

## Table: `fact_performance`
- **Source:** `data/processed/scheme_performance.csv`
- **Row Count:** 40

| Column | SQLite Type | Business Definition |
| :--- | :--- | :--- |
| `amfi_code` | `INTEGER` | Unique 6-digit AMFI scheme identifier for each mutual fund plan and option. |
| `scheme_name` | `TEXT` | Official mutual fund scheme name including plan (Direct/Regular) and option. |
| `fund_house` | `TEXT` | Asset Management Company (AMC) managing the mutual fund scheme. |
| `category` | `TEXT` | SEBI mutual fund category (e.g., Equity, Debt, Hybrid). |
| `plan` | `TEXT` | Investment plan type (Direct or Regular). |
| `return_1yr_pct` | `REAL` | Attribute `return_1yr_pct` sourced from the mutual fund dataset. |
| `return_3yr_pct` | `REAL` | Attribute `return_3yr_pct` sourced from the mutual fund dataset. |
| `return_5yr_pct` | `REAL` | Attribute `return_5yr_pct` sourced from the mutual fund dataset. |
| `benchmark_3yr_pct` | `REAL` | Attribute `benchmark_3yr_pct` sourced from the mutual fund dataset. |
| `alpha` | `REAL` | Excess return generated over the benchmark index. |
| `beta` | `REAL` | Sensitivity of fund returns relative to market benchmark movements. |
| `sharpe_ratio` | `REAL` | Risk-adjusted return per unit of total volatility. |
| `sortino_ratio` | `REAL` | Risk-adjusted return per unit of downside volatility. |
| `std_dev_ann_pct` | `REAL` | Attribute `std_dev_ann_pct` sourced from the mutual fund dataset. |
| `max_drawdown_pct` | `REAL` | Attribute `max_drawdown_pct` sourced from the mutual fund dataset. |
| `aum_crore` | `INTEGER` | Assets Under Management in INR Crores. |
| `expense_ratio_pct` | `REAL` | Annual Total Expense Ratio (TER) as a percentage of AUM. |
| `morningstar_rating` | `INTEGER` | Attribute `morningstar_rating` sourced from the mutual fund dataset. |
| `risk_grade` | `TEXT` | SEBI Riskometer classification (Low to Very High). |
| `return_anomaly_flag` | `INTEGER` | Data quality flag (1/True if any return is missing or outside -80% to 200%). |
| `expense_ratio_valid` | `INTEGER` | Data quality flag (1/True if expense ratio is within 0.1% to 2.5%). |
