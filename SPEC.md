# Project Specification: Retail AI Data Engineering & Analytics Pipeline

## 1. Objective
Build an idempotent, tested, and documented ELT + RAG pipeline ingesting multi-source retail data into DuckDB, modeling via dbt (with SCD Type 2), orchestrating with Prefect, serving via Streamlit, and indexing product/policy knowledge into ChromaDB.

## 2. Architecture & Deliverables
- **Sources (>=2):** `data/raw/orders.csv` (transactional) and `data/raw/customers.json` (customer master with PII).
- **Validation:** Pandera schema checks before warehouse load.
- **Warehouse & ELT:** DuckDB (`warehouse.duckdb`) + dbt (`stg_orders`, `stg_customers`, `snap_customers` SCD2, `dim_customers`, `fact_orders`).
- **Orchestration:** Prefect flow with retries (`retries=2`), failure alert logging (`pipeline.log`), and idempotent table replacement/merge.
- **Governance:** SHA-256 PII hashing (`email`, `phone`), dbt data dictionary (`schema.yml`), and lineage (`dbt docs`).
- **Consumption:** Streamlit app reconciling KPIs against DuckDB SQL + ChromaDB RAG vector search with Hit Rate @3 benchmark.