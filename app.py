import streamlit as st

from utils.data import (
    get_monthly_summary,
    get_top_categories,
    get_trend_data,
    get_transactions,
    save_transaction,
    get_budgets,
)

st.set_page_config(
    page_title="Payaman Checker",
    page_icon="\U0001F4B0",
    layout="wide",
    initial_sidebar_state="auto",  # collapses on narrow/mobile screens
)

# --- Custom CSS: rounds off Streamlit's default look ---
st.markdown(
    """
    <style>
    [data-testid="stMetric"] {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 15px;
    }
    [data-testid="stMetricLabel"] { font-size: 13px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Sidebar navigation ---
with st.sidebar:
    st.title("Payaman checker")
    page = st.radio(
        "Navigate",
        ["Overview", "Transactions", "Budgets", "Settings"],
        label_visibility="collapsed",
    )

# ============================== OVERVIEW ==============================
if page == "Overview":
    tab_month, tab_trends = st.tabs(["This month", "Trends"])

    with tab_month:
        summary = get_monthly_summary()

        col1, col2, col3 = st.columns(3)
        col1.metric("Income", f"\u20b1{summary['income']:,}", summary["income_delta"])
        col2.metric(
            "Expenses",
            f"\u20b1{summary['expenses']:,}",
            summary["expenses_delta"],
            delta_color="inverse",
        )
        col3.metric("Net savings", f"\u20b1{summary['savings']:,}", summary["savings_delta"])

        with st.expander("Top spending categories"):
            for name, amount in get_top_categories():
                st.write(f"{name} \u2014 \u20b1{amount:,}")

    with tab_trends:
        st.line_chart(get_trend_data())

# ============================== TRANSACTIONS ==============================
elif page == "Transactions":
    st.subheader("Transactions")

    with st.expander("Add a transaction"):
        with st.form("add_transaction", clear_on_submit=True):
            c1, c2 = st.columns(2)
            date = c1.date_input("Date")
            category = c2.text_input("Category")
            c3, c4 = st.columns(2)
            amount = c3.number_input("Amount", step=100.0)
            note = c4.text_input("Note")

            if st.form_submit_button("Save"):
                save_transaction(date, category, amount, note)
                st.toast("Entry saved", icon="\u2705")

    st.dataframe(get_transactions(), use_container_width=True, hide_index=True)

# ============================== BUDGETS ==============================
elif page == "Budgets":
    st.subheader("Budgets")

    for name, budget, spent in get_budgets():
        pct = min(spent / budget, 1.0) if budget else 0
        st.write(f"**{name}** \u2014 \u20b1{spent:,} of \u20b1{budget:,}")
        st.progress(pct)

# ============================== SETTINGS ==============================
elif page == "Settings":
    st.subheader("Settings")
    st.write("App settings go here \u2014 currency, categories, export options, etc.")
