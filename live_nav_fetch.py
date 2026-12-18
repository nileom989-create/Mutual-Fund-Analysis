from pathlib import Path
import time
import requests
import pandas as pd

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

SCHEMES = {
    125497: "hdfc_top_100_direct",
    119551: "sbi_bluechip",
    120503: "icici_bluechip",
    118632: "nippon_large_cap",
    119092: "axis_bluechip",
    120841: "kotak_bluechip",
}


def fetch_scheme_nav(scheme_code: int) -> pd.DataFrame:
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    payload = resp.json()

    meta = payload.get("meta", {})
    records = payload.get("data", [])
    if not records:
        raise ValueError(f"No NAV records returned for scheme {scheme_code}")

    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df["scheme_code"] = meta.get("scheme_code", scheme_code)
    df["scheme_name"] = meta.get("scheme_name", "")
    df["fund_house"] = meta.get("fund_house", "")
    df["scheme_category"] = meta.get("scheme_category", "")

    return df[["scheme_code", "scheme_name", "fund_house", "scheme_category", "date", "nav"]]


def main():
    all_frames = []

    for code, slug in SCHEMES.items():
        print(f"Fetching NAV for {slug} ({code})...")
        df = fetch_scheme_nav(code)
        out_path = RAW_DIR / f"live_nav_{code}_{slug}.csv"
        df.to_csv(out_path, index=False)
        print(f"  Saved {len(df)} rows to {out_path}")
        all_frames.append(df)
        time.sleep(0.3)

    combined = pd.concat(all_frames, ignore_index=True)
    combined_path = RAW_DIR / "live_nav_combined.csv"
    combined.to_csv(combined_path, index=False)
    print(f"\nCombined live NAV saved to {combined_path} ({combined.shape})")


if __name__ == "__main__":
    main()