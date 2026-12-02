import hashlib
import json
import os
import duckdb
import pandas as pd
import pandera.pandas as pa
from pandera.pandas import Column, DataFrameSchema, Check

DB_PATH = "warehouse.duckdb"

def hash_pii(value: str) -> str:
    if pd.isna(value):
        return None
    salt = os.getenv("PII_SALT", "default_local_salt")
    return hashlib.sha256(f"{salt}:{value}".encode()).hexdigest()[:16]

def generate_sample_sources():
    os.makedirs("data/raw", exist_ok=True)
    orders_df = pd.DataFrame([
        {"order_id": "ORD-101", "customer_id": "CUST-1", "product_name": "Wireless Mouse", "category": "Electronics", "amount": 29.99, "order_date": "2026-11-25", "status": "COMPLETED"},
        {"order_id": "ORD-102", "customer_id": "CUST-2", "product_name": "Mechanical Keyboard", "category": "Electronics", "amount": 89.50, "order_date": "2026-11-26", "status": "COMPLETED"},
        {"order_id": "ORD-103", "customer_id": "CUST-1", "product_name": "USB-C Hub", "category": "Accessories", "amount": 45.00, "order_date": "2026-11-27", "status": "RETURNED"},
        {"order_id": "ORD-104", "customer_id": "CUST-3", "product_name": "Ergonomic Chair", "category": "Furniture", "amount": 249.00, "order_date": "2026-11-28", "status": "COMPLETED"},
    ])
    orders_df.to_csv("data/raw/orders.csv", index=False)

    customers_data = [
        {"customer_id": "CUST-1", "full_name": "Aarav Sharma", "email": "aarav@example.com", "phone": "9876543210", "city": "Hyderabad", "tier": "Gold", "updated_at": "2026-11-25"},
        {"customer_id": "CUST-2", "full_name": "Priya Nair", "email": "priya@example.com", "phone": "9123456780", "city": "Bengaluru", "tier": "Silver", "updated_at": "2026-11-26"},
        {"customer_id": "CUST-3", "full_name": "Rohan Verma", "email": "rohan@example.com", "phone": "9988776655", "city": "Pune", "tier": "Platinum", "updated_at": "2026-11-28"},
    ]
    with open("data/raw/customers.json", "w") as f:
        json.dump(customers_data, f, indent=2)

def validate_and_load():
    generate_sample_sources()
    orders_df = pd.read_csv("data/raw/orders.csv", dtype={"order_id": str, "customer_id": str, "product_name": str, "category": str, "order_date": str, "status": str})
    with open("data/raw/customers.json", encoding="utf-8") as f:
        customers_df = pd.DataFrame(json.load(f))
    for col in ["customer_id", "full_name", "email", "phone", "city", "tier", "updated_at"]:
        customers_df[col] = customers_df[col].astype(str)

    order_schema = DataFrameSchema({
        "order_id": Column(str, Check.str_startswith("ORD-"), unique=True),
        "customer_id": Column(str, nullable=False),
        "product_name": Column(str, nullable=False),
        "category": Column(str, nullable=False),
        "amount": Column(float, Check.greater_than(0)),
        "order_date": Column(str, nullable=False),
        "status": Column(str, Check.isin(["COMPLETED", "RETURNED", "CANCELLED"])),
    })

    customer_schema = DataFrameSchema({
        "customer_id": Column(str, Check.str_startswith("CUST-"), unique=True),
        "full_name": Column(str, nullable=False),
        "email": Column(str, Check.str_contains("@")),
        "phone": Column(str, nullable=False),
        "city": Column(str, nullable=False),
        "tier": Column(str, Check.isin(["Silver", "Gold", "Platinum"])),
        "updated_at": Column(str, nullable=False),
    })

    orders_valid = order_schema.validate(orders_df)
    customers_valid = customer_schema.validate(customers_df)

    # PII Masking & Hashing before warehouse ingestion
    customers_valid["email_hash"] = customers_valid["email"].apply(hash_pii)
    customers_valid["phone_hash"] = customers_valid["phone"].apply(hash_pii)
    customers_valid["masked_name"] = customers_valid["full_name"].apply(lambda x: x[0] + "***")
    customers_clean = customers_valid.drop(columns=["email", "phone", "full_name"])

    con = duckdb.connect(DB_PATH)
    con.execute("CREATE OR REPLACE TABLE raw_orders AS SELECT * FROM orders_valid")
    con.execute("CREATE OR REPLACE TABLE raw_customers AS SELECT * FROM customers_clean")
    con.close()
    print("Ingestion & Pandera validation succeeded.")

if __name__ == "__main__":
    validate_and_load()