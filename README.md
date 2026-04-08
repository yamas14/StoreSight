# StoreSight: AI Business Intelligence (Streamlit)

StoreSight is a Streamlit app for business analytics on a PostgreSQL database, focusing on:

- SQL-based reporting (data retrieval)
- Sales forecasting (Prophet)
- Customer segmentation (K-Means / RFM-style features)

**Current mode:** No external LLM dependency (no Gemini/OpenAI). The app uses simple keyword routing to decide whether to run:

- `forecast`
- `segmentation`
- `sql` (default)

This makes the app stable to run locally without API keys, quotas, or network issues.

---

## Project Structure

- `app.py`
  - Streamlit UI + chat-style workflow
  - Routes user prompts via `simple_router()`
- `router.py`
  - `query_sql(sql_query)` runs SQL against PostgreSQL and returns a Pandas DataFrame
  - (May also contain older Gemini routing code; **not used** in no-LLM mode)
- `forecaster.py`
  - `run_forecast(df)` uses Prophet to forecast time series
- `segmenter.py`
  - `run_segmentation(df)` performs clustering and returns a Plotly figure
- `generate_data.py`
  - Generates synthetic customers/orders data and loads it into PostgreSQL

---

## Prerequisites

- Python 3.10+ (3.11 recommended)
- PostgreSQL running locally
- A database with your target name (currently configured as `postgres`)

---

## Setup (Windows)

### 1) Create and activate a virtual environment

```powershell
python -m venv venv
venv\Scripts\activate
```

### 2) Install dependencies

```powershell
pip install -U streamlit pandas numpy faker sqlalchemy psycopg2-binary prophet scikit-learn plotly
```

If you run into installation issues with Prophet on Windows, ensure you’re using a supported Python version (3.10/3.11 tends to be easiest) and try reinstalling in a clean venv.

---

## Configure PostgreSQL Connection

The app and scripts use a SQLAlchemy connection string.

Check the connection string in:

- `router.py` (used by the Streamlit app)
- `generate_data.py` (used by the synthetic data loader)

Example:

```python
engine = create_engine("postgresql://postgres:Samay%4014@localhost:5432/postgres")
```

Notes:

- The password `Samay@14` must be URL-encoded as `Samay%4014`.
- If you want to use a different database name (recommended for SaaS later), change `...:5432/postgres` to `...:5432/<your_db>` in **both** files.

---

## Recommended Run Order

### A) (Optional) Clear existing data

If you want a fresh dataset each time, in pgAdmin (Query Tool) run:

```sql
TRUNCATE TABLE public.orders;
TRUNCATE TABLE public.customers CASCADE;
```

### B) Generate + load data

```powershell
venv\Scripts\activate
python generate_data.py
```

You should see a message confirming the number of generated customers and orders.

### C) Run the Streamlit app

```powershell
venv\Scripts\activate
python -m streamlit run app.py
```

Then open the local URL shown in the terminal (usually `http://localhost:8501`).

---

## How to Use

Try prompts like:

- Forecast:
  - `predict my sales for next month`
  - `forecast revenue`
- Segmentation:
  - `segment my customers`
  - `cluster customers`
- Default SQL view:
  - Any other prompt will show a default revenue-by-day table

---

## Troubleshooting

### 1) Tables exist but no rows appear in pgAdmin

Verify you are viewing the same database/schema used by the scripts.

In pgAdmin Query Tool:

```sql
SELECT current_database(), current_schema();
SELECT COUNT(*) FROM public.customers;
SELECT COUNT(*) FROM public.orders;
```

### 2) Re-running `generate_data.py` causes foreign key / drop errors

Use `TRUNCATE` (recommended) instead of dropping tables manually:

```sql
TRUNCATE TABLE public.orders;
TRUNCATE TABLE public.customers CASCADE;
```

### 3) Prophet / Plotly import errors

Install missing packages in the active venv:

```powershell
pip install prophet plotly
```

---

## Next Steps Toward a SaaS

To make this usable for non-technical users, typical next milestones are:

- Clear UI workflows (buttons/forms) for Forecasting and Segmentation
- Upload/import user data (CSV upload, database connectors)
- Dataset validation + schema mapping
- Saved reports + downloadable outputs
- Authentication + multi-tenant database design

If you want, we can refactor the app so users don’t type prompts at all, and instead choose:

- Metric
- Time range
- Forecast horizon
- Segmentation type

with explanations and plain-language summaries.
