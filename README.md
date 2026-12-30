# InsightForge

**AI-Powered Business Intelligence & Analytics Platform**
*Forge Data. Discover Insights.*

**Live app:** https://insightforge-data.streamlit.app/  
**Built by:** Mohd Faij

InsightForge is an end-to-end BI platform: upload a dataset (or connect a database), and it automatically profiles data quality, lets you clean and transform it without code, recommends and validates charts, generates grounded AI insights and recommendations, forecasts trends, detects anomalies, and segments customers — all without leaving the app.

---

## Features

| Area | Capabilities |
|---|---|
| **Ingestion** | CSV, XLSX, XLS, JSON, ZIP, Parquet · SQLite/Postgres/MySQL via SQLAlchemy · auto encoding/delimiter detection |
| **Data Intelligence** | Smart schema detection (type + semantic meaning), data quality scoring, business domain detection |
| **Cleaning** | Duplicates, missing values (8 strategies), text/date/numeric cleaning, outlier handling (IQR/Z-score/Modified Z-score), undo, full audit log |
| **Transformation** | No-code calculated & conditional columns, group-by/aggregate, sort/filter, binning, rename/drop/reorder |
| **Visualization** | 15+ chart types via Plotly, chart validation (rejects meaningless configs with suggestions), auto-recommended charts |
| **AI Insights** | Ranked, evidence-backed insights (Opportunity/Risk/Growth/Decline/Observation/Anomaly) — every number is computed from the data, never invented |
| **Chat with Data** | Natural-language Q&A restricted to a safe, fixed set of pandas operations (no arbitrary code execution) |
| **Recommendations** | Evidence-based business recommendations across Revenue, Profitability, Customer, Marketing, Risk |
| **Forecasting** | Moving Average / Exponential Smoothing / Linear Trend, with backtested MAE/RMSE/MAPE and confidence intervals — refuses to forecast without a valid time dimension |
| **Anomaly Detection** | IQR, Z-score, Rolling Statistics, Isolation Forest, with severity and explainable deviation |
| **Customer Analytics** | RFM analysis and 6-segment classification (Champions, Loyal, At Risk, Lost, etc.) — activates only when customer fields are detected |
| **Export** | Executive report as **PDF** (share/print) and interactive **HTML**, cleaned/filtered CSV, Excel, JSON, and a Markdown Business Analytics Report |

## Architecture

```
InsightForge/
├── app.py                     # Home page / entry point
├── pages/                     # One file per Streamlit page
├── core/                      # Dataset state, schema detection, session mgmt, validation
├── data/
│   ├── loaders/                # File + database ingestion
│   ├── cleaners/                # Cleaning engine
│   ├── transformers/            # No-code transformation engine
│   └── profilers/                # Profiling + data quality score
├── analytics/                 # Statistics, correlations, KPIs, domain detection
├── visualization/             # Chart engine, validator, themes
├── ai/                         # Context engine, insight engine, recommendations, NL query engine
├── forecasting/                # Forecasting models + evaluation
├── anomaly/                    # Anomaly detectors
├── customer/                   # RFM segmentation
├── ui/                         # Shared Streamlit components
├── utils/                      # Formatting, logging, caching, error handling
├── sample_data/                # Demo dataset generators
└── tests/                      # Pytest suite
```

## Design

Premium white interface: pearl background, white cards, ink-navy text, one
indigo accent, hairline borders and soft shadows — consistent across the app,
Plotly charts, the HTML report and the PDF report.

## Design Principles

- **No hallucination.** AI Insights, Chat with Data, and Recommendations are all computed deterministically from pandas. An LLM is never the source of numerical truth — see `ai/ai_provider.py` and `core/configuration.py` (`SEPARATION OF RESPONSIBILITIES`).
- **Dataset-aware, not hardcoded.** Nothing assumes columns named `Revenue` or `Region` exist. Everything goes through `core/schema_detector.py`'s semantic layer.
- **Safe by default.** Chat with Data maps questions onto a fixed set of safe operations — never generates or executes arbitrary code. Database access is read-only, parameterized, and blocks destructive keywords (see `data/loaders/db_loader.py`).
- **Undo-friendly.** Every destructive cleaning action snapshots the dataframe first (`core/dataset_state.py`), and confirms before applying.

## Getting Started

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) configure environment variables
cp .env.example .env
# edit .env to add ANTHROPIC_API_KEY if you want LLM-powered prose

# 3. Run the app
streamlit run app.py
```

Then open the local URL Streamlit prints (usually `http://localhost:8501`).

No dataset? Use **Upload Center → Sample Data** to instantly load a realistic demo dataset (E-commerce Sales, HR Analytics, Customer Churn, or Marketing Campaigns).

## Running Tests

```bash
pytest tests/
```

## Security Notes

- No API keys, passwords, or tokens are ever hardcoded — see `.env.example`.
- Database queries are read-only; `DROP`/`DELETE`/`UPDATE`/`INSERT`/`ALTER`/`TRUNCATE` are always blocked regardless of caller.
- Logs strip anything that looks like a credential (`utils/logging.py`).

## License

Provided as a portfolio/demo project. Adapt freely.
