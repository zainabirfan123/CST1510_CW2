# CST1510 Data App

A Streamlit application for viewing, managing and asking AI questions about a
dataset. It is designed for students and anyone who wants a simple data dashboard
with login and AI-assisted analysis.

**Data:** Choose **IT**, **Cybersecurity**, or **AI & DS** from the sidebar on every
page. **IT** uses `DATA/cybersecurity.csv`, **Cybersecurity** uses
`DATA/ai_ds.csv`, and **AI & DS** uses `DATA/it.csv`.

The dashboard lets you choose a numeric measure, aggregation, and chart style.
Each account can save a default dataset and dashboard chart from the Preferences
page.

## Run it

```bash
python -m pip install -r requirements.txt
python fetch_data.py
python load_data.py
streamlit run main.py
```

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to
`.streamlit/secrets.toml` and put your API key in it. Never upload that file.

## What is in it

| File | Job |
|---|---|
| `fetch_data.py` | Gets data from the API and saves it as CSV |
| `load_data.py` | Copies the CSV into the database |
| `main.py`, `pages/` | The Streamlit application |
| `app_model/` | Database, `UserManager`, `RecordManager`, login state and AI helpers |
| `tests/test_project.py` | Offline tests using temporary databases and a fake AI client |

`UserManager` handles user registration, login and account operations;
`RecordManager` loads and manages dataset records. The existing module-level
functions remain available for the application and existing callers.

## Tests

Run from the `CST1510_CW2` folder:

```bash
python -m pytest
```
