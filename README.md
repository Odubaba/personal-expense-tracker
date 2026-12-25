# Personal Expense Tracker

A portfolio project built with Python, SQLite, Pandas and Streamlit.

## Features

- Add expense transactions with description, category, amount and date
- Automatically generated unique transaction IDs
- View spending totals and transaction counts
- Analyse expenditure by category and month
- Edit existing transactions while retaining their IDs
- Delete transactions with a confirmation step
- Export records to CSV
- Store records in a local SQLite database

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment (recommended).
4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the app:

   ```bash
   streamlit run app.py
   ```

The app creates `expenses.db` in the project folder automatically.

## Deploying

This project can be deployed through Streamlit Community Cloud by connecting the GitHub repository and selecting `app.py` as the main file.

**Important storage and privacy note:** Streamlit Community Cloud's local filesystem is not a dependable permanent database. A local SQLite database is suitable for learning and local use, but records written to a deployed app may not survive restarts or redeployments. For durable online storage, connect a managed database (for example, Supabase Postgres) before using the deployed app for real records.

Do not enter sensitive personal financial information into a public demo. Anyone with access to an unauthenticated public app may be able to view or change the data. Use sample data for a portfolio demonstration unless authentication and access controls have been added.

## Project structure

```text
personal_expense_tracker/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Current scope and future improvements

- Add automated tests
- Add authentication and per-user data separation
- Replace local SQLite storage with a managed database for persistent cloud storage
- Add date-range filters and budget tracking
