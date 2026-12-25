import sqlite3
from pathlib import Path
from datetime import date, timedelta

import pandas as pd
import streamlit as st

# -----------------------------
# APP CONFIGURATION
# -----------------------------
st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💸",
    layout="wide",
)

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "expenses.db"

CATEGORIES = [
    "Food",
    "Transport",
    "Housing",
    "Utilities",
    "Healthcare",
    "Education",
    "Shopping",
    "Entertainment",
    "Other",
]


# -----------------------------
# DATABASE
# -----------------------------
def get_connection():
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def initialise_database():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                expense_date TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def add_expense(description, category, amount, expense_date):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO expenses (description, category, amount, expense_date)
            VALUES (?, ?, ?, ?)
            """,
            (description.strip(), category, float(amount), expense_date.isoformat()),
        )


def update_expense(expense_id, description, category, amount, expense_date):
    with get_connection() as connection:
        connection.execute(
            """
            UPDATE expenses
            SET description = ?, category = ?, amount = ?, expense_date = ?
            WHERE id = ?
            """,
            (
                description.strip(),
                category,
                float(amount),
                expense_date.isoformat(),
                int(expense_id),
            ),
        )


def delete_expense(expense_id):
    with get_connection() as connection:
        connection.execute("DELETE FROM expenses WHERE id = ?", (int(expense_id),))


def load_expenses():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, description, category, amount, expense_date
            FROM expenses
            ORDER BY expense_date DESC, id DESC
            """
        ).fetchall()
    return pd.DataFrame([dict(row) for row in rows])


initialise_database()


# -----------------------------
# HELPERS
# -----------------------------
def naira(value):
    return f"₦{value:,.2f}"


def prepare_dataframe(data):
    if data.empty:
        return data
    result = data.copy()
    result["expense_date"] = pd.to_datetime(result["expense_date"], errors="coerce")
    result["amount"] = pd.to_numeric(result["amount"], errors="coerce").fillna(0)
    result["month"] = result["expense_date"].dt.to_period("M").astype(str)
    return result


# -----------------------------
# PAGE HEADER + NAVIGATION
# -----------------------------
st.title("💸 Personal Expense Tracker")
st.caption("Record expenses, understand spending patterns, and keep your records organised.")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Add expense", "Manage expenses"],
)

data = prepare_dataframe(load_expenses())

# -----------------------------
# DASHBOARD
# -----------------------------
if page == "Dashboard":
    st.subheader("Spending overview")

    if data.empty:
        st.info("There are no expenses yet. Open **Add expense** in the sidebar to record your first transaction.")
        st.metric("Total expenditure", naira(0))
        st.metric("Number of transactions", 0)
    else:
        total = float(data["amount"].sum())
        transaction_count = int(len(data))
        average = float(data["amount"].mean())

        col1, col2, col3 = st.columns(3)
        col1.metric("Total expenditure", naira(total))
        col2.metric("Transactions", f"{transaction_count:,}")
        col3.metric("Average transaction", naira(average))

        left, right = st.columns(2)

        with left:
            st.markdown("#### Expenditure by category")
            category_totals = (
                data.groupby("category", as_index=True)["amount"]
                .sum()
                .sort_values(ascending=False)
            )
            st.bar_chart(category_totals)

        with right:
            st.markdown("#### Monthly expenditure")
            monthly_totals = (
                data.groupby("month", as_index=True)["amount"]
                .sum()
                .sort_index()
            )
            st.line_chart(monthly_totals)

        st.markdown("#### Recent transactions")
        recent = data.head(10).copy()
        recent["expense_date"] = recent["expense_date"].dt.strftime("%Y-%m-%d")
        recent["amount"] = recent["amount"].map(naira)
        recent = recent.rename(
            columns={
                "id": "ID",
                "description": "Description",
                "category": "Category",
                "amount": "Amount",
                "expense_date": "Date",
            }
        )
        st.dataframe(recent[["ID", "Date", "Description", "Category", "Amount"]], use_container_width=True, hide_index=True)

        csv_data = data.drop(columns=["month"], errors="ignore").to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download expense records as CSV",
            data=csv_data,
            file_name="expense_records.csv",
            mime="text/csv",
        )


# -----------------------------
# ADD EXPENSE
# -----------------------------
elif page == "Add expense":
    st.subheader("Record a new expense")

    with st.form("add_expense_form", clear_on_submit=True):
        description = st.text_input("Description", placeholder="e.g. Groceries")
        category = st.selectbox("Category", CATEGORIES)
        amount = st.number_input("Amount (₦)", min_value=0.01, step=100.0, format="%.2f")
        expense_date = st.date_input("Date", value=date.today())
        submitted = st.form_submit_button("Save expense", type="primary")

    if submitted:
        if not description.strip():
            st.error("Please enter a description.")
        elif amount <= 0:
            st.error("Amount must be greater than zero.")
        else:
            add_expense(description, category, amount, expense_date)
            st.success("Expense saved successfully.")
            st.rerun()


# -----------------------------
# MANAGE EXPENSES
# -----------------------------
elif page == "Manage expenses":
    st.subheader("Manage transactions")

    if data.empty:
        st.info("No transactions are available to edit or delete yet.")
    else:
        display = data.copy()
        display["expense_date"] = display["expense_date"].dt.strftime("%Y-%m-%d")
        display["amount"] = display["amount"].map(naira)
        display = display.rename(
            columns={
                "id": "ID",
                "description": "Description",
                "category": "Category",
                "amount": "Amount",
                "expense_date": "Date",
            }
        )
        st.dataframe(display[["ID", "Date", "Description", "Category", "Amount"]], use_container_width=True, hide_index=True)

        records = load_expenses()
        record_ids = records["id"].astype(int).tolist()
        selected_id = st.selectbox("Select transaction ID", record_ids)
        selected = records.loc[records["id"] == selected_id].iloc[0]

        edit_tab, delete_tab = st.tabs(["Edit transaction", "Delete transaction"])

        with edit_tab:
            st.markdown("#### Update transaction")
            with st.form("edit_expense_form"):
                new_description = st.text_input("Description", value=str(selected["description"]))
                current_category = str(selected["category"])
                category_index = CATEGORIES.index(current_category) if current_category in CATEGORIES else CATEGORIES.index("Other")
                new_category = st.selectbox("Category", CATEGORIES, index=category_index)
                new_amount = st.number_input(
                    "Amount (₦)",
                    min_value=0.01,
                    value=max(float(selected["amount"]), 0.01),
                    step=100.0,
                    format="%.2f",
                )
                new_date = st.date_input(
                    "Date",
                    value=date.fromisoformat(str(selected["expense_date"])),
                )
                save_changes = st.form_submit_button("Save changes", type="primary")

            if save_changes:
                if not new_description.strip():
                    st.error("Description cannot be empty.")
                elif new_amount <= 0:
                    st.error("Amount must be greater than zero.")
                else:
                    update_expense(
                        selected_id,
                        new_description,
                        new_category,
                        new_amount,
                        new_date,
                    )
                    st.success(f"Transaction {selected_id} updated.")
                    st.rerun()

        with delete_tab:
            st.warning(
                f"You are about to delete transaction {selected_id}: "
                f"{selected['description']} ({naira(float(selected['amount']))})."
            )
            confirm_delete = st.checkbox("I confirm that I want to delete this transaction.")
            if st.button("Delete selected transaction", type="primary", disabled=not confirm_delete):
                delete_expense(selected_id)
                st.success(f"Transaction {selected_id} deleted.")
                st.rerun()


st.sidebar.divider()
st.sidebar.caption("Portfolio project • Python + SQLite + Pandas + Streamlit")
st.sidebar.caption("Use sample or non-sensitive data in any publicly accessible demo.")
