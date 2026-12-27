from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parent
PERF_PATH = ROOT / "data" / "processed" / "scheme_performance.csv"

RISK_MAP = {
    "low": ["low", "low to moderate"],
    "moderate": ["moderate", "moderately high"],
    "high": ["high", "very high"],
}


def recommend_funds(risk_appetite: str, top_n: int = 3) -> pd.DataFrame:
    """Return top N mutual funds by Sharpe ratio matching the given risk appetite (Low / Moderate / High)."""
    key = risk_appetite.strip().lower()
    if key not in RISK_MAP:
        raise ValueError("Risk appetite must be one of: Low, Moderate, High")

    df = pd.read_csv(PERF_PATH)
    allowed_grades = RISK_MAP[key]

    matched = df[df["risk_grade"].astype(str).str.strip().str.lower().isin(allowed_grades)].copy()
    if matched.empty:
        matched = df[df["risk_grade"].astype(str).str.lower().str.contains(key, na=False)].copy()

    cols = [
        "amfi_code", "scheme_name", "fund_house", "category",
        "risk_grade", "sharpe_ratio", "return_3yr_pct", "expense_ratio_pct",
    ]
    available_cols = [c for c in cols if c in matched.columns]
    return (
        matched.sort_values("sharpe_ratio", ascending=False)[available_cols]
        .head(top_n)
        .reset_index(drop=True)
    )


def main():
    if len(sys.argv) > 1:
        risk_input = sys.argv[1]
    else:
        risk_input = input("Enter risk appetite (Low / Moderate / High): ").strip()

    recs = recommend_funds(risk_input, top_n=3)
    print(f"\nTop 3 Recommended Funds for '{risk_input.title()}' Risk Appetite (by Sharpe Ratio):")
    print("=" * 95)
    print(recs.to_string(index=False))


if __name__ == "__main__":
    main()