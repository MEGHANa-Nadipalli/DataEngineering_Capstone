# Retail AI-Assisted Data Engineering & Analytics Pipeline (Days 19–20 | DE11 & DE12)

## Overview & Architecture
Spec-first, idempotent data engineering, dimensional modeling, orchestration, analytics dashboard, and RAG retrieval pipeline built with Python, DuckDB, Pandera, dbt (`dbt-duckdb`), Prefect, ChromaDB, Streamlit, and `pytest`.

```text
data/raw/orders.csv + data/raw/customers.json
       │
       ▼  Pandera validation + salted SHA-256 PII hashing (src/ingest.py)
DuckDB raw layer (raw_orders, raw_customers)
       │
       ▼  dbt staging -> SCD Type 2 snapshot (snap_customers) -> marts (dim_customers, fact_orders)
       ├──► Streamlit app (src/app.py) — reconciled KPIs ($368.49 net revenue)
       └──► ChromaDB vector store (src/rag_pipeline.py) — retail_knowledge + Hit Rate @3