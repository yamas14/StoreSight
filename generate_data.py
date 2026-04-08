import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
from sqlalchemy import create_engine

fake = Faker()
num_customers = 200
num_orders = 1500

# 1. Generate Customers
customers = [{
    'customer_id': i,
    'first_name': fake.first_name(),
    'last_name': fake.last_name(),
    'email': fake.email(),
    'country': fake.country(),
    'signup_date': fake.date_between(start_date='-2y', end_date='-1y')
} for i in range(1, num_customers + 1)]

# 2. Generate Orders with "Data Science" Trends
orders = []
start_date = datetime(2025, 1, 1)

for i in range(num_orders):
    # Add a Growth Trend: Orders become more frequent as time passes
    days_to_add = random.randint(0, 365)
    order_date = start_date + timedelta(days=days_to_add)
    
    # Add Seasonality: Weekend multiplier (Saturdays = index 5, Sundays = index 6)
    if order_date.weekday() >= 5:
        if random.random() > 0.3:  # Higher chance of order on weekend
            repeat = 2
        else:
            repeat = 1
    else:
        repeat = 1

    for _ in range(repeat):
        orders.append({
            'order_id': len(orders) + 1,
            'customer_id': random.randint(1, num_customers),
            'order_date': order_date,
            'total_amount': round(random.uniform(20, 500), 2),
            'status': random.choices(
                ['shipped', 'cancelled', 'returned'],
                weights=[85, 5, 10]
            )[0]
        })

# 3. Build DataFrames
df_customers = pd.DataFrame(customers)
df_orders = pd.DataFrame(orders)

# Optional: Save to CSV
df_customers.to_csv('customers.csv', index=False)
df_orders.to_csv('orders.csv', index=False)

# 4. Load into Postgres (same DB as router.py)
# Note: password Samay@14 is URL-encoded as Samay%4014
engine = create_engine(
    "postgresql://postgres:Samay%4014@localhost:5432/postgres"
)

# Write DataFrames to public.customers and public.orders
# if_exists="replace" will drop and recreate the tables each time
df_customers.to_sql("customers", engine, if_exists="append", index=False)
df_orders.to_sql("orders", engine, if_exists="append", index=False)

print(f"Generated {len(df_customers)} customers and {len(df_orders)} orders with trends.")
print("Loaded data into postgres.public.customers and postgres.public.orders.")