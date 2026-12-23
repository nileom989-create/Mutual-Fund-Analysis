from pathlib import Path
import subprocess
import sys
import nbformat as nbf

NB_PATH = Path("notebooks/Performance_Analytics.ipynb")
NB_PATH.parent.mkdir(parents=True, exist_ok=True)

nb = nbf.v4.new_notebook()

cells = [
    nbf.v4.new_markdown_cell(
        "# Day 3: Mutual Fund Performance Analytics\n"
        "Daily returns, 1Y/3Y/5Y CAGR, Sharpe & Sortino ratios, Alpha/Beta vs Nifty 100, "
        "Maximum Drawdown, 0–100 Composite Fund Scorecard, and 3-Year Benchmark Comparison."
    ),
    nbf.v4.new_code_cell(
        """from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path.cwd().parent if Path.cwd().name.lower() == "notebooks" else Path.cwd()
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 140)

fund_master = pd.read_csv(PROCESSED / "fund_master.csv")
nav = pd.read_csv(PROCESSED / "nav_history.csv")
bench = pd.read_csv(PROCESSED / "benchmark_indices.csv")

nav["date"] = pd.to_datetime(nav["date"])
bench["date"] = pd.to_datetime(bench["date"])
nav = nav.sort_values(["amfi_code", "date"]).reset_index(drop=True)
bench = bench.sort_values(["index_name", "date"]).reset_index(drop=True)

print(f"Funds in fund_master: {fund_master['amfi_code'].nunique()}")
print(f"NAV rows: {len(nav):,} | Date range: {nav['date'].min().date()} to {nav['date'].max().date()}")
print(f"Benchmark indices available: {sorted(bench['index_name'].unique())}")"""
    ),
    nbf.v4.new_markdown_cell("## 1. Daily Returns & Distribution Validation"),
    nbf.v4.new_code_cell(
        """nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()
ret_valid = nav["daily_return"].dropna()

print("Daily Return Distribution Summary (All 40 Schemes):")
print(ret_valid.describe(percentiles=[0.01, 0.05, 0.5, 0.95, 0.99]))
print(f"Skewness: {ret_valid.skew():.4f} | Kurtosis: {ret_valid.kurt():.4f}")
extreme_days = (ret_valid.abs() > 0.15).sum()
print(f"Extreme daily moves (|return| > 15%): {extreme_days}")

fig, ax = plt.subplots(figsize=(9, 4))
ax.hist(ret_valid.clip(-0.08, 0.08) * 100, bins=80, color="#2563eb", alpha=0.8, edgecolor="white")
ax.set_title("Distribution of Daily Returns Across All 40 Schemes (Clipped ±8%)")
ax.set_xlabel("Daily Return (%)")
ax.set_ylabel("Frequency")
plt.tight_layout()
plt.show()"""
    ),
    nbf.v4.new_markdown_cell("## 2. 1-Year, 3-Year, and 5-Year CAGR Comparison"),
    nbf.v4.new_code_cell(
        """def calc_cagr(grp: pd.DataFrame, years: int) -> float:
    end_date = grp["date"].max()
    nav_end = grp.loc[grp["date"] == end_date, "nav"].iloc[-1]
    target_date = end_date - pd.DateOffset(years=years)
    diffs = (grp["date"] - target_date).abs()
    nearest_idx = diffs.idxmin()
    if diffs.loc[nearest_idx].days > 45:
        return np.nan
    nav_start = grp.loc[nearest_idx, "nav"]
    if nav_start <= 0 or nav_end <= 0:
        return np.nan
    return ((nav_end / nav_start) ** (1.0 / years) - 1.0) * 100.0

cagr_rows = []
for code, grp in nav.groupby("amfi_code"):
    cagr_rows.append({
        "amfi_code": code,
        "cagr_1yr_pct": calc_cagr(grp, 1),
        "cagr_3yr_pct": calc_cagr(grp, 3),
        "cagr_5yr_pct": calc_cagr(grp, 5),
    })

cagr_df = pd.DataFrame(cagr_rows).merge(
    fund_master[["amfi_code", "scheme_name", "fund_house", "category"]], on="amfi_code", how="left"
)
cagr_df.sort_values("cagr_3yr_pct", ascending=False).head(10)"""
    ),
    nbf.v4.new_markdown_cell("## 3 & 4. Sharpe Ratio and Sortino Ratio (Rf = 6.5%)"),
    nbf.v4.new_code_cell(
        """RF_ANNUAL = 0.065
RF_DAILY = RF_ANNUAL / 252.0

risk_rows = []
for code, grp in nav.groupby("amfi_code"):
    r = grp["daily_return"].dropna()
    mean_r = r.mean()
    std_r = r.std(ddof=1)
    neg_r = r[r < 0]
    downside_std = neg_r.std(ddof=1) if len(neg_r) > 1 else np.nan

    sharpe = ((mean_r - RF_DAILY) / std_r) * np.sqrt(252) if std_r and std_r > 0 else np.nan
    sortino = ((mean_r - RF_DAILY) / downside_std) * np.sqrt(252) if downside_std and downside_std > 0 else np.nan

    risk_rows.append({
        "amfi_code": code,
        "ann_return_pct": mean_r * 252 * 100,
        "ann_volatility_pct": std_r * np.sqrt(252) * 100,
        "sharpe_ratio": round(sharpe, 4),
        "sortino_ratio": round(sortino, 4),
    })

risk_df = pd.DataFrame(risk_rows)
risk_df["sharpe_rank"] = risk_df["sharpe_ratio"].rank(ascending=False, method="min").astype(int)
risk_df["sortino_rank"] = risk_df["sortino_ratio"].rank(ascending=False, method="min").astype(int)
risk_df.merge(fund_master[["amfi_code", "scheme_name"]], on="amfi_code").sort_values("sharpe_rank").head(10)"""
    ),
    nbf.v4.new_markdown_cell("## 5. Alpha & Beta via OLS Regression Against Nifty 100"),
    nbf.v4.new_code_cell(
        """idx_names = sorted(bench["index_name"].unique())
nifty100_name = next((n for n in idx_names if "100" in n.lower()), idx_names[0])
nifty50_name = next((n for n in idx_names if "50" in n.lower() and "500" not in n.lower()), idx_names[0])
print(f"Using Nifty 100 benchmark: '{nifty100_name}' | Nifty 50 benchmark: '{nifty50_name}'")

bench_piv = bench.pivot(index="date", columns="index_name", values="close_value").sort_index()
bench_ret = bench_piv.pct_change()
n100_ret = bench_ret[nifty100_name].dropna().rename("bench_return")
n50_ret = bench_ret[nifty50_name].dropna().rename("n50_return")

ab_rows = []
for code, grp in nav.groupby("amfi_code"):
    f_ret = grp.set_index("date")["daily_return"].dropna().rename("fund_return")
    merged = pd.concat([f_ret, n100_ret], axis=1, join="inner").dropna()
    if len(merged) < 30:
        continue
    res = stats.linregress(merged["bench_return"], merged["fund_return"])
    alpha_annual = res.intercept * 252.0
    te_n100 = (merged["fund_return"] - merged["bench_return"]).std(ddof=1) * np.sqrt(252)

    merged50 = pd.concat([f_ret, n50_ret], axis=1, join="inner").dropna()
    te_n50 = (merged50["fund_return"] - merged50["n50_return"]).std(ddof=1) * np.sqrt(252) if len(merged50) > 10 else np.nan

    ab_rows.append({
        "amfi_code": code,
        "beta": round(res.slope, 4),
        "alpha_annual": round(alpha_annual, 6),
        "alpha_pct": round(alpha_annual * 100, 4),
        "r_squared": round(res.rvalue ** 2, 4),
        "p_value": round(res.pvalue, 6),
        "tracking_error_n100_pct": round(te_n100 * 100, 4),
        "tracking_error_n50_pct": round(te_n50 * 100, 4) if pd.notna(te_n50) else np.nan,
        "obs_days": len(merged),
    })

alpha_beta_df = pd.DataFrame(ab_rows).merge(
    fund_master[["amfi_code", "scheme_name", "fund_house", "category"]], on="amfi_code", how="left"
).sort_values("alpha_pct", ascending=False).reset_index(drop=True)

alpha_beta_df.to_csv(PROCESSED / "alpha_beta.csv", index=False)
print(f"Saved {len(alpha_beta_df)} rows to data/processed/alpha_beta.csv")
alpha_beta_df.head(10)"""
    ),
    nbf.v4.new_markdown_cell("## 6. Maximum Drawdown & Worst Drawdown Date Range"),
    nbf.v4.new_code_cell(
        """dd_rows = []
for code, grp in nav.groupby("amfi_code"):
    g = grp.sort_values("date").reset_index(drop=True)
    running_max = g["nav"].cummax()
    dd = g["nav"] / running_max - 1.0
    trough_pos = int(dd.idxmin())
    peak_pos = int(g.loc[:trough_pos, "nav"].idxmax())

    peak_date = g.loc[peak_pos, "date"]
    trough_date = g.loc[trough_pos, "date"]
    dd_rows.append({
        "amfi_code": code,
        "max_drawdown_pct": round(dd.loc[trough_pos] * 100, 4),
        "dd_peak_date": peak_date.strftime("%Y-%m-%d"),
        "dd_trough_date": trough_date.strftime("%Y-%m-%d"),
        "dd_duration_days": int((trough_date - peak_date).days),
    })

dd_df = pd.DataFrame(dd_rows)
dd_df.merge(fund_master[["amfi_code", "scheme_name"]], on="amfi_code").sort_values("max_drawdown_pct").head(10)"""
    ),
    nbf.v4.new_markdown_cell(
        "## 7. Composite Fund Scorecard (0–100)\n"
        "Formula: `30% × 3Y Return Rank + 25% × Sharpe Rank + 20% × Alpha Rank + 15% × Expense Ratio Rank (Inverse) + 10% × Max DD Rank (Inverse)`"
    ),
    nbf.v4.new_code_cell(
        """scorecard = (
    fund_master[["amfi_code", "scheme_name", "fund_house", "category", "expense_ratio_pct"]]
    .merge(cagr_df[["amfi_code", "cagr_1yr_pct", "cagr_3yr_pct", "cagr_5yr_pct"]], on="amfi_code", how="left")
    .merge(risk_df[["amfi_code", "sharpe_ratio", "sortino_ratio", "ann_volatility_pct"]], on="amfi_code", how="left")
    .merge(alpha_beta_df[["amfi_code", "alpha_pct", "beta", "r_squared", "tracking_error_n100_pct", "tracking_error_n50_pct"]], on="amfi_code", how="left")
    .merge(dd_df, on="amfi_code", how="left")
)

scorecard["rank_3yr"] = scorecard["cagr_3yr_pct"].rank(pct=True) * 100
scorecard["rank_sharpe"] = scorecard["sharpe_ratio"].rank(pct=True) * 100
scorecard["rank_alpha"] = scorecard["alpha_pct"].rank(pct=True) * 100
scorecard["rank_expense_inv"] = scorecard["expense_ratio_pct"].rank(ascending=False, pct=True) * 100
scorecard["rank_max_dd_inv"] = scorecard["max_drawdown_pct"].abs().rank(ascending=False, pct=True) * 100

scorecard["composite_score"] = (
    0.30 * scorecard["rank_3yr"]
    + 0.25 * scorecard["rank_sharpe"]
    + 0.20 * scorecard["rank_alpha"]
    + 0.15 * scorecard["rank_expense_inv"]
    + 0.10 * scorecard["rank_max_dd_inv"]
).round(2)

scorecard = scorecard.sort_values("composite_score", ascending=False).reset_index(drop=True)
scorecard["overall_rank"] = scorecard.index + 1

scorecard.to_csv(PROCESSED / "fund_scorecard.csv", index=False)
print(f"Saved {len(scorecard)} rows to data/processed/fund_scorecard.csv")
scorecard[["overall_rank", "amfi_code", "scheme_name", "cagr_3yr_pct", "sharpe_ratio", "alpha_pct", "expense_ratio_pct", "max_drawdown_pct", "composite_score"]].head(10)"""
    ),
    nbf.v4.new_markdown_cell("## 8. 3-Year Benchmark Comparison Chart (Top 5 Funds vs Nifty 50 & Nifty 100) & Tracking Error"),
    nbf.v4.new_code_cell(
        """top5 = scorecard.head(5).copy()
end_date = nav["date"].max()
start_3y = end_date - pd.DateOffset(years=3)

fig, ax = plt.subplots(figsize=(12, 6.5))

colors = ["#1d4ed8", "#059669", "#d97706", "#7c3aed", "#dc2626"]
for color, (_, row) in zip(colors, top5.iterrows()):
    code = row["amfi_code"]
    sub = nav[(nav["amfi_code"] == code) & (nav["date"] >= start_3y)].sort_values("date")
    rebased = (sub["nav"] / sub["nav"].iloc[0]) * 100.0
    short_name = row["scheme_name"][:34] + ("..." if len(row["scheme_name"]) > 34 else "")
    label = f"#{int(row['overall_rank'])} {short_name} (TE: {row['tracking_error_n100_pct']:.1f}%)"
    ax.plot(sub["date"], rebased, label=label, linewidth=2.0, color=color)

for bname, style, col in [(nifty50_name, "--", "#111827"), (nifty100_name, ":", "#4b5563")]:
    bsub = bench[(bench["index_name"] == bname) & (bench["date"] >= start_3y)].sort_values("date")
    if not bsub.empty:
        rebased_b = (bsub["close_value"] / bsub["close_value"].iloc[0]) * 100.0
        ax.plot(bsub["date"], rebased_b, label=f"Benchmark: {bname}", linestyle=style, linewidth=2.2, color=col)

ax.set_title("Top 5 Mutual Funds vs Nifty 50 & Nifty 100 — 3-Year Rebased Growth (Base = 100)", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Date")
ax.set_ylabel("Growth of ₹100 Invested")
ax.legend(loc="upper left", fontsize=8.5, frameon=True)
ax.grid(True, alpha=0.3)
plt.tight_layout()

chart_path = REPORTS / "benchmark_comparison.png"
fig.savefig(chart_path, dpi=300, bbox_inches="tight")
print(f"Saved benchmark comparison chart to {chart_path}")
plt.show()

print("\\nTop 5 Funds — Tracking Error Summary:")
print(top5[["overall_rank", "scheme_name", "cagr_3yr_pct", "tracking_error_n100_pct", "tracking_error_n50_pct"]].to_string(index=False))"""
    ),
]

nb["cells"] = cells
nbf.write(nb, NB_PATH)
print(f"Created notebook: {NB_PATH}")

print("Executing notebook via jupyter nbconvert...")
subprocess.run(
    [
        sys.executable, "-m", "jupyter", "nbconvert",
        "--to", "notebook", "--execute", "--inplace", str(NB_PATH),
    ],
    check=True,
)
print("\nALL DAY 3 DELIVERABLES GENERATED SUCCESSFULLY:")
print("  - notebooks/Performance_Analytics.ipynb")
print("  - data/processed/alpha_beta.csv")
print("  - data/processed/fund_scorecard.csv")
print("  - reports/benchmark_comparison.png")