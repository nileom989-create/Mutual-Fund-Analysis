from pathlib import Path
import re
import pandas as pd

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def clean_filename(raw_name: str) -> str:
    """Strip timestamp/hash prefix like '1788499983024-b042c300-01_'."""
    return re.sub(r"^\d+-[a-f0-9]+-\d+_", "", raw_name, flags=re.IGNORECASE)


def find_col(df: pd.DataFrame, candidates: tuple[str, ...]) -> str | None:
    lower_map = {c.lower(): c for c in df.columns}
    for cand in candidates:
        if cand in lower_map:
            return lower_map[cand]
    for col in df.columns:
        if any(cand in col.lower() for cand in candidates):
            return col
    return None


def strip_strings(df: pd.DataFrame) -> pd.DataFrame:
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip().replace({"nan": pd.NA, "None": pd.NA, "": pd.NA})
    return df


def clean_nav_history(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df.copy())
    code_col = find_col(df, ("amfi_code", "scheme_code"))
    date_col = find_col(df, ("date", "nav_date"))
    nav_col = find_col(df, ("nav",))

    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df[nav_col] = pd.to_numeric(df[nav_col], errors="coerce")

    # Drop invalid dates, sort, remove duplicate (amfi_code, date) pairs
    df = df.dropna(subset=[code_col, date_col])
    df = df.sort_values([code_col, date_col]).drop_duplicates(subset=[code_col, date_col], keep="last")

    # Treat non-positive NAVs as missing, then forward-fill within each scheme
    df.loc[df[nav_col] <= 0, nav_col] = pd.NA
    df[nav_col] = df.groupby(code_col)[nav_col].ffill()

    # Final validation: NAV > 0
    invalid_nav = (df[nav_col].isna() | (df[nav_col] <= 0)).sum()
    df = df[df[nav_col] > 0].copy()
    df[date_col] = df[date_col].dt.strftime("%Y-%m-%d")

    print(f"  [nav_history] Cleaned rows: {len(df):,} | Dropped invalid NAVs: {invalid_nav}")
    return df


def clean_investor_transactions(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df.copy())
    txn_col = find_col(df, ("transaction_type", "txn_type"))
    amt_col = find_col(df, ("amount", "txn_amount", "amount_inr"))
    date_col = find_col(df, ("transaction_date", "txn_date", "date"))
    kyc_col = find_col(df, ("kyc_status", "kyc"))

    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        df = df.dropna(subset=[date_col])
        df[date_col] = df[date_col].dt.strftime("%Y-%m-%d")

    if txn_col:
        mapping = {
            "sip": "SIP",
            "systematic investment plan": "SIP",
            "lumpsum": "Lumpsum",
            "lump sum": "Lumpsum",
            "lump_sum": "Lumpsum",
            "purchase": "Lumpsum",
            "redemption": "Redemption",
            "redeem": "Redemption",
            "sell": "Redemption",
        }
        df[txn_col] = (
            df[txn_col]
            .astype(str)
            .str.strip()
            .str.lower()
            .map(lambda x: mapping.get(x, x.title()))
        )
        print(f"  [investor_transactions] transaction_type counts: {df[txn_col].value_counts().to_dict()}")

    if amt_col:
        df[amt_col] = pd.to_numeric(df[amt_col], errors="coerce")
        bad_amt = (df[amt_col].isna() | (df[amt_col] <= 0)).sum()
        df = df[df[amt_col] > 0].copy()
        print(f"  [investor_transactions] Dropped non-positive amounts: {bad_amt}")

    if kyc_col:
        df[kyc_col] = df[kyc_col].astype(str).str.strip().str.title()
        print(f"  [investor_transactions] KYC status values: {df[kyc_col].value_counts().to_dict()}")

    df = df.drop_duplicates()
    print(f"  [investor_transactions] Cleaned rows: {len(df):,}")
    return df


def clean_scheme_performance(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df.copy())
    return_cols = [c for c in df.columns if "return" in c.lower() or "benchmark" in c.lower()]
    numeric_cols = return_cols + [
        c for c in df.columns
        if any(k in c.lower() for k in ("alpha", "beta", "sharpe", "sortino", "std_dev", "drawdown", "aum", "expense_ratio", "rating"))
    ]

    for col in dict.fromkeys(numeric_cols):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Flag return anomalies (missing, < -80%, or > 200%)
    anomaly_mask = pd.Series(False, index=df.index)
    for col in return_cols:
        anomaly_mask |= df[col].isna() | (df[col] < -80) | (df[col] > 200)
    df["return_anomaly_flag"] = anomaly_mask

    # Validate expense ratio range (0.1% - 2.5%)
    exp_col = find_col(df, ("expense_ratio_pct", "expense_ratio"))
    if exp_col:
        df["expense_ratio_valid"] = df[exp_col].between(0.1, 2.5)
        out_of_range = (~df["expense_ratio_valid"]).sum()
        print(f"  [scheme_performance] Out-of-range expense ratios (not 0.1%-2.5%): {out_of_range}")

    df = df.drop_duplicates()
    print(f"  [scheme_performance] Cleaned rows: {len(df):,} | Return anomalies flagged: {int(anomaly_mask.sum())}")
    return df


def clean_generic(df: pd.DataFrame, name: str) -> pd.DataFrame:
    df = strip_strings(df.copy()).drop_duplicates()
    print(f"  [{name}] Cleaned rows: {len(df):,}")
    return df


def main():
    raw_files = sorted(
        f for f in RAW_DIR.glob("*.csv") if not f.name.lower().startswith("live_nav_")
    )
    print(f"Cleaning {len(raw_files)} raw CSV files...\n")

    summary = []
    for path in raw_files:
        clean_name = clean_filename(path.name)
        df = pd.read_csv(path)

        if "nav_history" in clean_name:
            cleaned = clean_nav_history(df)
        elif "transaction" in clean_name:
            cleaned = clean_investor_transactions(df)
        elif "scheme_performance" in clean_name:
            cleaned = clean_scheme_performance(df)
        else:
            cleaned = clean_generic(df, clean_name.replace(".csv", ""))

        out_path = PROCESSED_DIR / clean_name
        cleaned.to_csv(out_path, index=False)
        summary.append((clean_name, len(cleaned), list(cleaned.columns)))

    print("\n" + "=" * 70)
    print("PROCESSED FILES SUMMARY (data/processed/):")
    for name, rows, cols in summary:
        print(f"  {name} ({rows:,} rows) -> {cols}")


if __name__ == "__main__":
    main()