-- Bluestock Mutual Fund Analytics: 10 Analytical SQL Queries

-- 1. Top 5 Funds by AUM
SELECT amfi_code, scheme_name, fund_house, category, "aum_crore" AS aum_crore
FROM fact_performance
ORDER BY "aum_crore" DESC
LIMIT 5;

-- 2. Average NAV per Month
SELECT SUBSTR("date", 1, 7) AS year_month,
       ROUND(AVG("nav"), 2) AS avg_nav,
       COUNT(*) AS nav_records
FROM fact_nav
GROUP BY year_month
ORDER BY year_month;

-- 3. Monthly SIP Inflows and YoY Growth
SELECT month, sip_inflow_crore, active_sip_accounts_crore, yoy_growth_pct
FROM monthly_sip_inflows
ORDER BY month;

-- 4. Transactions by State
SELECT "state" AS state,
       COUNT(*) AS total_transactions,
       ROUND(SUM("amount_inr"), 2) AS total_amount
FROM fact_transactions
GROUP BY "state"
ORDER BY total_amount DESC;

-- 5. Funds with Expense Ratio < 1%
SELECT amfi_code, scheme_name, fund_house, category, plan, "expense_ratio_pct" AS expense_ratio_pct
FROM fact_performance
WHERE "expense_ratio_pct" < 1.0
ORDER BY "expense_ratio_pct" ASC;

-- 6. Top 5 Funds by 3-Year Return vs Benchmark (Alpha Leaders)
SELECT scheme_name, fund_house, category, return_3yr_pct, benchmark_3yr_pct, alpha
FROM fact_performance
ORDER BY alpha DESC
LIMIT 5;

-- 7. Transaction Volume & Value by Transaction Type
SELECT "transaction_type" AS transaction_type,
       COUNT(*) AS txn_count,
       ROUND(SUM("amount_inr"), 2) AS total_amount,
       ROUND(AVG("amount_inr"), 2) AS avg_amount
FROM fact_transactions
GROUP BY "transaction_type"
ORDER BY total_amount DESC;

-- 8. Category-Wise Average 3Y Return & Expense Ratio
SELECT category,
       COUNT(*) AS num_schemes,
       ROUND(AVG(return_3yr_pct), 2) AS avg_3yr_return_pct,
       ROUND(AVG("expense_ratio_pct"), 2) AS avg_expense_ratio_pct
FROM fact_performance
GROUP BY category
ORDER BY avg_3yr_return_pct DESC;

-- 9. Top 10 Risk-Adjusted Performers by Sharpe Ratio
SELECT scheme_name, fund_house, category, sharpe_ratio, sortino_ratio, std_dev_ann_pct, risk_grade
FROM fact_performance
ORDER BY sharpe_ratio DESC
LIMIT 10;

-- 10. Total Net Inflows by Mutual Fund Category
SELECT category,
       ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow_crore,
       ROUND(AVG(net_inflow_crore), 2) AS avg_monthly_inflow_crore
FROM category_inflows
GROUP BY category
ORDER BY total_net_inflow_crore DESC;
