import google.generativeai as genai
from sqlalchemy import create_engine, text

# 1. Setup Connection (SQL Server 2017 / PostgreSQL)
# Using your provided credentials
DB_URL = "postgresql://postgres:Samay@14@localhost:5432/postgres"
engine = create_engine(DB_URL)

# 2. Define the Schema Context (The 'Data Dictionary')
SCHEMA_CONTEXT = """
Table: customers (customer_id, first_name, last_name, email, created_at, country)
Table: products (product_id, name, category, price, cost_of_goods, stock_quantity)
Table: orders (order_id, customer_id, order_date, total_amount, status)
Table: ad_spend (spend_id, date, platform, amount_spent, clicks)

Business Rules:
- Profit = total_amount - cost_of_goods
- ROAS = Total Revenue / Total Ad Spend
- Ignore 'cancelled' orders in totals.
"""

def generate_sql(user_question):
    # Setup Gemini API Key
    genai.configure(api_key="AIzaSyDDQjEpu2RHYDvnVlRTPzw5tK_uPPVCWjw")
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    prompt = f"""
    You are a SQL expert. Given the following schema:
    {SCHEMA_CONTEXT}
    
    Translate this user question into a valid PostgreSQL query:
    "{user_question}"
    
    Return ONLY the SQL code, no explanation or markdown backticks.
    """
    
    response = model.generate_content(prompt)
    # Cleaning the response to ensure only raw SQL is returned
    sql = response.text.replace('```sql', '').replace('```', '').strip()
    return sql

def execute_query(sql):
    with engine.connect() as conn:
        result = conn.execute(text(sql))
        return result.fetchall()

# --- Quick Test ---
# question = "What is our total revenue from the Grocery category?"
# sql = generate_sql(question)
# print(f"Generated SQL: {sql}")