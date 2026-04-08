import streamlit as st
import pandas as pd
from router import query_sql
from forecaster import run_forecast
from segmenter import run_segmentation


def simple_router(prompt: str) -> str:
    lower = prompt.lower()
    # Forecast intents
    if "forecast" in lower or "predict" in lower or "next month" in lower:
        return "forecast"
    # Segmentation intents
    if "segment" in lower or "cluster" in lower or "rfm" in lower:
        return "segmentation"
    # Default: just show a useful SQL view
    return "sql"


# 1. Page Configuration
st.set_page_config(page_title="StoreSight AI", layout="wide")
st.title("📊 StoreSight: AI Business Intelligence")
st.markdown("Ask anything about your sales, customers, or future trends.")

# 2. Sidebar for Data Status
with st.sidebar:
    st.header("Connection Status")
    st.success("Connected to PostgreSQL")
    if st.button("Clear Chat History"):
        st.session_state.messages = []

# 3. Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. Display Chat Messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if isinstance(message["content"], str):
            st.markdown(message["content"])
        else:
            st.plotly_chart(message["content"])

# 5. Chat Input & Logic
if prompt := st.chat_input("Ex: Predict my sales for next month"):
    # Display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        route = simple_router(prompt)

        if route == "sql":
            # Show a default SQL view (you can make this smarter later)
            sql = """
                SELECT
                    date_trunc('day', order_date) AS order_date,
                    SUM(total_amount) AS total_amount
                FROM orders
                WHERE status = 'shipped'
                GROUP BY 1
                ORDER BY 1
                LIMIT 100;
            """
            st.write("Here is a recent view of your shipped order revenue by day:")
            data = query_sql(sql)
            st.dataframe(data)
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": "Here is a recent view of your shipped order revenue by day.",
                }
            )

        elif route == "forecast":
            st.write("🔄 Generating Time-Series Forecast for your shipped orders...")
            df_history = query_sql(
                "SELECT order_date, total_amount FROM orders WHERE status = 'shipped'"
            )
            fig = run_forecast(df_history)
            st.plotly_chart(fig)
            st.session_state.messages.append({"role": "assistant", "content": fig})

        elif route == "segmentation":
            st.write("🔄 Running Customer Segmentation (RFM)...")
            df_all = query_sql(
                """
                SELECT
                    o.order_id,
                    o.customer_id,
                    o.order_date,
                    o.total_amount
                FROM orders o
                JOIN customers c ON o.customer_id = c.customer_id
                """
            )
            fig, rfm_data = run_segmentation(df_all)
            st.plotly_chart(fig)
            st.session_state.messages.append({"role": "assistant", "content": fig})