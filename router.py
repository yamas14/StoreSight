
import os
import json
from google import genai
import pandas as pd
from sqlalchemy import create_engine, text
from google.genai.errors import ClientError
import time

# Database setup (adjust DB name if needed)
engine = create_engine("postgresql://postgres:Samay%4014@localhost:5432/postgres")

def query_sql(sql_query):
    """Executes a SQL query and returns the raw data."""
    with engine.connect() as conn:
        df = pd.read_sql(text(sql_query), conn)
        return df

# ---------------- Gemini-based routing & SQL generation -----------------
SCHEMA_CONTEXT = (
    "Table: customers (customer_id, first_name, last_name, email, created_at, country)\n"
    "Table: products (product_id, name, category, price, cost_of_goods, stock_quantity)\n"
    "Table: orders (order_id, customer_id, order_date, total_amount, status)\n"
    "Table: ad_spend (spend_id, date, platform, amount_spent, clicks)\n"
    "Business Rules: Profit = total_amount - cost_of_goods; ROAS = Total Revenue / Total Ad Spend; Ignore cancelled orders."
)

class ToolFunction:
    def __init__(self, name: str, arguments: str):
        self.name = name
        self.arguments = arguments

class ToolCall:
    def __init__(self, function: ToolFunction):
        self.function = function

def _configure_gemini():
    # Hardcoded per user request; prefer env var in production.
    return genai.Client(api_key="AIzaSyAw-hXRVzx5dlcSHG6wo5ElVQLkd4k-eUk")

def _generate_sql(user_question: str) -> str:
    client = _configure_gemini()
    prompt = (
        "You are a SQL expert. Given the following schema:\n"
        + SCHEMA_CONTEXT +
        "\nTranslate the user question into a valid PostgreSQL SQL query.\n"
        f'Question: "{user_question}"\n'
        "Return ONLY the SQL code, no explanation, no markdown."
    )

    try:
        resp = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
        )
        text = getattr(resp, "text", "") or ""
        sql = text.replace("```sql", "").replace("```", "").strip()
        return sql
    except ClientError as e:
        # Any Gemini failure (including quota) -> return a simple fallback SQL
        # so the app continues running.
        # You can tailor this default to your schema.
        return "SELECT 1 AS placeholder"

def agent_router(user_input):
    client = _configure_gemini()
    routing_prompt = (
        "Decide the best tool for the user request.\n"
        "Tools:\n"
        "- query_sql: use when the user requests specific data or metrics retrievable via SQL.\n"
        "- analyze_data: use when the user asks for forecast, segmentation, or correlation analysis.\n"
        "Output strictly as compact JSON: {\"function\": \"query_sql|analyze_data\", \"arguments\": { ... }}.\n"
        "If analyze_data, arguments must include {\"query_type\": \"forecast\"|\"segmentation\"|\"correlation\"}.\n"
        "If query_sql, leave arguments as an empty object; SQL will be generated separately.\n"
        f"User: {user_input}"
    )

    try:
        resp = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=routing_prompt,
        )
        raw = getattr(resp, "text", "") or "{}"
        decision = json.loads(raw)
        func = decision.get("function", "query_sql")
        args = decision.get("arguments", {})
    except ClientError:
        # Any Gemini failure (quota, etc.) -> default to query_sql
        func = "query_sql"
        args = {}

    if func == "query_sql":
        sql = _generate_sql(user_input)
        arguments = json.dumps({"sql_query": sql})
        return [ToolCall(ToolFunction("query_sql", arguments))]
    elif func == "analyze_data":
        qtype = args.get("query_type", "forecast")
        arguments = json.dumps({"query_type": qtype})
        return [ToolCall(ToolFunction("analyze_data", arguments))]
    else:
        return []