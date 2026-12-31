# Indian Mutual Fund Industry Analytics — Bluestock Fintech Capstone

End-to-end data engineering, quantitative risk modeling, and interactive Power BI intelligence covering **40 Indian mutual fund schemes** across **10 major AMCs (2022–2025)**.

## Key Findings
- **Top-10 AMC AUM:** ₹62.74 Lakh Crore (more than doubled from ~₹30L Cr in Jul 2022), led by SBI Mutual Fund, ICICI Prudential MF, and HDFC Mutual Fund.
- **Retail SIP Resilience:** Monthly SIP inflows grew ~2.7x from ₹11,517 Cr (Jan 2022) to ~₹31,000 Cr (Dec 2025) even through Nifty 50 consolidation.
- **Industry Scale:** 26.12 Crore total folios and ~1,908 schemes across tracked AMCs.
- **FY25 Category Net Inflows:** ₹932.2K Cr (~₹9.32L Cr) across 12 SEBI categories, led by Liquid (₹451.2K Cr), Sectoral/Thematic (₹103.8K Cr), Flexi Cap (₹63.9K Cr), Large & Mid Cap (₹57.7K Cr), and Short Duration (₹55.5K Cr).
- **Investor Behavior:** ₹4.0B in tracked transactions across 12 states (T30 & B30 tiers), with Lumpsum at 58.49% (₹205.98 Cr) by rupee value and uniform ₹11K–₹12K average SIP ticket sizes across all five age brackets.

## Deliverables (D1–D7)
| ID | Deliverable | Key Files |
|---|---|---|
| **D1** | ETL Pipeline & Live API | `data_ingestion.py`, `live_nav_fetch.py` (`api.mfapi.in`), `data_cleaning.py` |
| **D2** | SQLite Star Schema & SQL | `setup_database.py`, `sql/schema.sql`, `sql/queries.sql`, `data_dictionary.md` |
| **D3** | Exploratory Data Analysis | `notebooks/EDA_Analysis.ipynb`, `reports/eda_charts/` (16 charts) |
| **D4** | Performance Metrics | `notebooks/Performance_Analytics.ipynb`, `data/processed/alpha_beta.csv`, `fund_scorecard.csv` |
| **D5** | Power BI Dashboard | `Dashboard/bluestock_mf_dashboard.pbix`, `Dashboard/Dashboard.pdf`, `Dashboard/page1-4 PNGs` |
| **D6** | Advanced Risk & Recommender | `notebooks/Advanced_Analytics.ipynb`, `data/processed/var_cvar_report.csv`, `recommender.py` |
| **D7** | Final Report & Slides | `reports/Final_Report.pdf`, `reports/Presentation.pptx` |

## Quick Start
1. Create and activate the virtual environment: `python -m venv venv` then `venv\Scripts\activate`
2. Install dependencies: `pip install -r requirements.txt`
3. Run the ETL & database pipeline: `python data_ingestion.py`, `python data_cleaning.py`, `python setup_database.py`

## Tech Stack
Python (`pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`, `plotly`, `sqlalchemy`, `requests`) · SQLite · Jupyter Notebook · Microsoft Power BI Desktop
