# Day 1 Data Quality Summary

## 1. Dataset Overview & Anomalies
- **1788499980509-304c1255-08_investor_transactions.csv** (32,778 rows x 13 cols): no nulls or duplicates detected
- **1788499982117-e3d6ab98-09_portfolio_holdings.csv** (322 rows x 8 cols): no nulls or duplicates detected
- **1788499982615-f9647ab2-10_benchmark_indices.csv** (8,050 rows x 3 cols): no nulls or duplicates detected
- **1788499983024-b042c300-01_fund_master.csv** (40 rows x 15 cols): no nulls or duplicates detected
- **1788499983331-4389156d-02_nav_history.csv** (46,000 rows x 3 cols): no nulls or duplicates detected
- **1788499984134-b0cbf625-03_aum_by_fund_house.csv** (90 rows x 5 cols): no nulls or duplicates detected
- **1788499984405-d702a6c6-04_monthly_sip_inflows.csv** (48 rows x 6 cols): nulls: {'yoy_growth_pct': 12}
- **1788499984721-4b860901-05_category_inflows.csv** (144 rows x 3 cols): no nulls or duplicates detected
- **1788499985036-da4a0c4a-06_industry_folio_count.csv** (21 rows x 6 cols): no nulls or duplicates detected
- **1788499985420-bb134abf-07_scheme_performance.csv** (40 rows x 19 cols): no nulls or duplicates detected

## 2. Fund Master Exploration (1788499983024-b042c300-01_fund_master.csv)
- **fund_house** (10 unique): Aditya Birla Sun Life MF, Axis Mutual Fund, DSP Mutual Fund, HDFC Mutual Fund, ICICI Prudential MF, Kotak Mahindra MF, Mirae Asset MF, Nippon India MF, SBI Mutual Fund, UTI Mutual Fund
- **category** (2 unique): Debt, Equity
- **sub_category** (12 unique): ELSS, Flexi Cap, Gilt, Index, Index/ETF, Large & Mid Cap, Large Cap, Liquid, Mid Cap, Short Duration, Small Cap, Value
- **risk_category** (5 unique): High, Low, Moderate, Moderately High, Very High
- **sebi_category_code** (9 unique): DC01, DC02, EC01, EC02, EC03, EC04, EC05, EC06, EI01

## 3. AMFI Code Validation
- Validation column: `amfi_code`
- Total AMFI codes in `1788499983024-b042c300-01_fund_master.csv`: **40**
- Total AMFI codes in `1788499983331-4389156d-02_nav_history.csv`: **40**
- Matched codes: **40**
- Missing from `1788499983331-4389156d-02_nav_history.csv`: **0**
- Orphan codes in `1788499983331-4389156d-02_nav_history.csv`: **0**
