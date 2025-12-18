import streamlit as st
from datetime import date
import pandas as pd
import matplotlib.pyplot as plt

FILE_NAME = "expenses.txt"

# ------------------ EXPENSE CLASS ------------------
class Expense:
    def __init__(self, amount, category, note, exp_date):
        self.amount = amount
        self.category = category
        self.note = note
        self.date = exp_date

    def to_string(self):
        return f"{self.amount}|{self.category}|{self.note}|{self.date}"

    @staticmethod
    def from_string(line):
        amount, category, note, exp_date = line.strip().split("|")
        return Expense(float(amount), category, note, exp_date)


# ------------------ TRACKER CLASS ------------------
class ExpenseTracker:
    def __init__(self):
        self.expenses = []
        self.load_expenses()

    def add_expense(self, expense):
        self.expenses.append(expense)
        self.save_expenses()

    def delete_expense(self, index):
        self.expenses.pop(index)
        self.save_expenses()

    def save_expenses(self):
        with open(FILE_NAME, "w") as f:
            for e in self.expenses:
                f.write(e.to_string() + "\n")

    def load_expenses(self):
        try:
            with open(FILE_NAME, "r") as f:
                for line in f:
                    self.expenses.append(Expense.from_string(line))
        except FileNotFoundError:
            pass

    def to_dataframe(self):
        return pd.DataFrame([{
            "Amount": e.amount,
            "Category": e.category,
            "Note": e.note,
            "Date": e.date
        } for e in self.expenses])


tracker = ExpenseTracker()

# ------------------ UI ------------------
st.title("🚀 SpendWise – Smart Expense Tracking Dashboard")

st.markdown("---")

# ------------------ ADD EXPENSE (FORM) ------------------
st.header("➕ Add Expense")

with st.form("expense_form", clear_on_submit=True):
    amount = st.number_input("Amount", min_value=0.0, step=1.0)
    category = st.text_input("Category")
    note = st.text_input("Note")
    exp_date = st.date_input("Date", date.today())

    submitted = st.form_submit_button("Add Expense")

    if submitted:
        if amount > 0 and category:
            tracker.add_expense(
                Expense(amount, category, note, str(exp_date))
            )
            st.success("Expense Added Successfully")
            st.rerun()
        else:
            st.error("Amount & Category required")

# ------------------ ALL EXPENSES ------------------
st.header("📋 All Expenses")

df = tracker.to_dataframe()

if not df.empty:
    for i, row in df.iterrows():
        col1, col2 = st.columns([4, 1])
        with col1:
            st.write(
                f"{i+1}. ₹{row['Amount']} | {row['Category']} | {row['Note']} | {row['Date']}"
            )
        with col2:
            if st.button("❌ Delete", key=i):
                tracker.delete_expense(i)
                st.rerun()
else:
    st.info("No expenses added yet")

# ------------------ TOTAL ------------------
st.header("💸 Total Expense")
st.write(f"### ₹ {df['Amount'].sum() if not df.empty else 0}")

# ------------------ FILTERS ------------------
if not df.empty:
    st.header("🔍 Filters")

    df["Date"] = pd.to_datetime(df["Date"])

    category_filter = st.selectbox(
        "Select Category",
        ["All"] + sorted(df["Category"].unique())
    )

    start_date = st.date_input("Start Date", df["Date"].min())
    end_date = st.date_input("End Date", df["Date"].max())

    filtered_df = df.copy()

    if category_filter != "All":
        filtered_df = filtered_df[filtered_df["Category"] == category_filter]

    filtered_df = filtered_df[
        (filtered_df["Date"] >= pd.to_datetime(start_date)) &
        (filtered_df["Date"] <= pd.to_datetime(end_date))
    ]

    st.dataframe(filtered_df)

# ------------------ CATEGORY PIE CHART ------------------
st.header("📊 Category-wise Expense")

if not df.empty:
    summary = df.groupby("Category")["Amount"].sum()
    fig, ax = plt.subplots()
    ax.pie(summary.values, labels=summary.index, autopct="%1.1f%%")
    ax.set_title("Expense Distribution")
    st.pyplot(fig)
else:
    st.write("No data to show")

# ------------------ MONTHLY SUMMARY ------------------
st.header("📅 Monthly Expense Summary")

if not df.empty:
    df["Month"] = df["Date"].dt.strftime("%Y-%m")
    monthly = df.groupby("Month")["Amount"].sum()
    st.bar_chart(monthly)
else:
    st.write("No data available")

# ------------------ EXPORT CSV ------------------
st.header("⬇️ Download Expense Data")

if not df.empty:
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download CSV",
        csv,
        "expenses.csv",
        "text/csv"
    )
