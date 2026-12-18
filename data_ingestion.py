from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
REPORT_PATH = Path("reports/day1_data_quality_summary.md")
REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)


def find_file(files: list[Path], *keywords: str) -> Path | None:
    for f in files:
        name = f.name.lower()
        if all(k in name for k in keywords):
            return f
    return None


def find_code_col(df1: pd.DataFrame, df2: pd.DataFrame) -> str | None:
    common = [c for c in df1.columns if c in df2.columns]
    for c in common:
        if any(k in c.lower() for k in ("amfi", "scheme_code", "fund_code", "code")):
            return c
    return common[0] if common else None


def main():
    # Inspect the 10 provided CSVs (excluding live_nav_* fetched in Tasks 4-5)
    csv_files = sorted(
        f for f in RAW_DIR.glob("*.csv") if not f.name.lower().startswith("live_nav_")
    )
    print(f"Found {len(csv_files)} provided CSV files in {RAW_DIR}\n")

    datasets = {}
    report_lines = ["# Day 1 Data Quality Summary", "", "## 1. Dataset Overview & Anomalies"]

    for path in csv_files:
        df = pd.read_csv(path)
        datasets[path.name] = df

        print("=" * 70)
        print(f"FILE: {path.name} | Shape: {df.shape}")
        print(df.dtypes)
        print(df.head(3))

        nulls = df.isna().sum()
        null_dict = nulls[nulls > 0].to_dict()
        dups = int(df.duplicated().sum())
        date_text_cols = [
            c for c in df.columns if "date" in c.lower() and df[c].dtype == "object"
        ]

        notes = []
        if dups:
            notes.append(f"{dups} duplicate rows")
        if null_dict:
            notes.append(f"nulls: {null_dict}")
        if date_text_cols:
            notes.append(f"date stored as text: {date_text_cols}")

        status = "; ".join(notes) if notes else "no nulls or duplicates detected"
        report_lines.append(
            f"- **{path.name}** ({df.shape[0]:,} rows x {df.shape[1]} cols): {status}"
        )

    # Task 6: Explore fund_master
    fm_path = find_file(csv_files, "fund", "master")
    nav_path = find_file(csv_files, "nav", "hist")

    if fm_path:
        fm = datasets[fm_path.name]
        print("\n" + "=" * 70)
        print(f"TASK 6: FUND MASTER EXPLORATION ({fm_path.name})")
        print(f"Columns: {list(fm.columns)}")
        report_lines.extend(["", f"## 2. Fund Master Exploration ({fm_path.name})"])

        for col in fm.columns:
            col_l = col.lower()
            if any(k in col_l for k in ("fund_house", "amc", "category", "sub_cat", "subcat", "risk")):
                uniques = sorted(fm[col].dropna().astype(str).unique())
                print(f"\nUnique {col} ({len(uniques)}): {uniques}")
                report_lines.append(f"- **{col}** ({len(uniques)} unique): {', '.join(uniques[:15])}" + ("..." if len(uniques) > 15 else ""))
    else:
        print("\nCould not auto-detect fund_master CSV. Files found:", [f.name for f in csv_files])

    # Task 7: Validate AMFI codes between fund_master and nav_history
    if fm_path and nav_path:
        fm = datasets[fm_path.name]
        nav = datasets[nav_path.name]
        code_col = find_code_col(fm, nav)

        print("\n" + "=" * 70)
        print(f"TASK 7: AMFI CODE VALIDATION ({fm_path.name} vs {nav_path.name})")

        if code_col:
            fm_codes = set(fm[code_col].dropna().astype(str).str.strip())
            nav_codes = set(nav[code_col].dropna().astype(str).str.strip())
            missing_in_nav = sorted(fm_codes - nav_codes)
            orphan_in_nav = sorted(nav_codes - fm_codes)
            matched = len(fm_codes & nav_codes)

            print(f"Code column used: {code_col}")
            print(f"Codes in fund_master: {len(fm_codes)}")
            print(f"Codes in nav_history: {len(nav_codes)}")
            print(f"Matched codes: {matched}")
            print(f"Missing in nav_history ({len(missing_in_nav)}): {missing_in_nav[:10]}")
            print(f"Extra/orphan in nav_history ({len(orphan_in_nav)}): {orphan_in_nav[:10]}")

            report_lines.extend([
                "",
                "## 3. AMFI Code Validation",
                f"- Validation column: `{code_col}`",
                f"- Total AMFI codes in `{fm_path.name}`: **{len(fm_codes)}**",
                f"- Total AMFI codes in `{nav_path.name}`: **{len(nav_codes)}**",
                f"- Matched codes: **{matched}**",
                f"- Missing from `{nav_path.name}`: **{len(missing_in_nav)}**" + (f" ({missing_in_nav[:10]})" if missing_in_nav else ""),
                f"- Orphan codes in `{nav_path.name}`: **{len(orphan_in_nav)}**" + (f" ({orphan_in_nav[:10]})" if orphan_in_nav else ""),
            ])
        else:
            print("No common AMFI code column found. Check column names in both files.")

    REPORT_PATH.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(f"\nSaved data quality summary to {REPORT_PATH}")


if __name__ == "__main__":
    main()