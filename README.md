# What happens to Ontario's grid when a nuclear reactor goes offline?

I've spent 10+ months as an intern at Eclipse Automation building tooling for the Pickering Nuclear refurbishment. That got me curious about how nuclear outages actually affect Ontario's electricity supply, so I learned SQL and data analytics to find out.

This project ingests hourly IESO public data (May 2019 – Sep 2026) into DuckDB to detect every outage across Ontario's 18 reactors and measure what fills the gap, price impact, extra CO2, and reactor operating patterns.

**Live dashboard:** [nuclear-dashboard.streamlit.app](https://nuclear-dashboard.streamlit.app/)

![Daily energy by plant, all nuclear and all Ontario power plants](docs/dashboard-generation.png)
![What replaces the missing nuclear power, and how it adds up](docs/dashboard-gap.png)

## Findings

- **Outages & replacement:** 206 reactor outages (≥ 24 h). Natural gas and reduced net exports cover roughly three-quarters of the lost generation. For example, Darlington 4's 2023 refurbishment lined up with ~64,000 extra tonnes of CO2 in its first two weeks.
- **Price impact (Goal 3.5):** wholesale prices rise by only ~\$4/MWh per 1,000 MW offline, mostly because gas and exports absorb the drop and planned outages cluster in low-demand months. Open question: non-hourly costs (Global Adjustment), which aren't in this dataset yet.
- **Restarts & maneuvers:** median restart takes 33 h back to steady full power (~1 in 5 trips offline again before stabilizing); Bruce units maneuver down in ~300 MW steps during surplus baseload.
- **Forecasting:** pre-outage warning signs exist, but out-of-sample outage prediction from public hourly data is no better than a coin flip. Once an outage starts, a 1-hour-in model separates long vs. short outages at 74% accuracy (out-of-sample), and next-day prices rise after surprise outages 72% of the time (avg +\$15/MWh).

Open work: Global Adjustment data, broader planned/forced outage labels, automated daily updates, and tests/guides for the later query milestones.

## Architecture

```
IESO public CSVs → Python (scripts/ingest.py) → DuckDB (scripts/build_db.py) → SQL (queries/) → Streamlit (app.py)
```

- [`queries/`](queries/): 30+ numbered SQL files progressing from basic `SELECT`s to window functions, survival curves, and regressions; `app.py` executes them directly.
- [`scripts/stats.py`](scripts/stats.py): bootstrap CIs, permutation tests, regressions, and forecasting models in plain NumPy.
- Detailed write-ups: [milestone 1 SQL guide](docs/milestone1_queries.md), [Goal 3.5 prices](reports/goal3_5_prices.md), Goal 5 milestones [1](reports/goal5_milestone1.md), [2](reports/goal5_milestone2.md), [3](reports/goal5_milestone3.md), [4](reports/goal5_milestone4.md), [5](reports/goal5_milestone5.md), and [forecasting models](reports/quant_models.md).

## Run it

Python 3.13. Cleaned CSVs are committed under `data/clean/`; `app.py` builds `data/nuclear.duckdb` on first run (~20 s).

```
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Full rebuild / reports / tests:

```
python scripts/ingest.py
python scripts/build_db.py
python tests/test_events.py
python tests/test_app.py
python scripts/goal5_report.py
python scripts/research_report.py
python scripts/quant_models.py
```

## Data sources

- [IESO Generator Output & Capability](https://reports-public.ieso.ca/public/GenOutputCapabilityMonth/) (generators ≥ 20 MW, hourly)
- [IESO Intertie Schedule & Flow](https://reports-public.ieso.ca/public/IntertieScheduleFlowYear/) (hourly imports/exports)
- Prices: [HOEP](https://reports-public.ieso.ca/public/PriceHOEPPredispOR/) (to Apr 2025) and [Day-Ahead Ontario Zonal Price](https://reports-public.ieso.ca/public/DAHourlyOntarioZonalPrice/) (from Jul 2026; IESO only retains ~90 days online, leaving a May 2025 – Jul 2026 gap)
- Refurbishment & outage labels: OPG, Bruce Power, and CNSC records (cited per row in [`reference/`](reference/))

## License

[MIT](LICENSE) for code and SQL. Data © IESO under their [terms of use](https://www.ieso.ca/terms-of-use).
