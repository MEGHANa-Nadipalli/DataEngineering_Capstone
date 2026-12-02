import os
import sys
import duckdb
sys.path.insert(0, os.path.abspath("src"))
from ingest import validate_and_load, hash_pii
from rag_pipeline import build_and_evaluate_rag

def test_pii_hashing_deterministic():
    assert hash_pii("aarav@example.com") == hash_pii("aarav@example.com")
    assert "aarav@example.com" not in hash_pii("aarav@example.com")

def test_idempotent_ingestion():
    validate_and_load()
    validate_and_load()  # Second run must not duplicate rows
    con = duckdb.connect("warehouse.duckdb", read_only=True)
    count = con.execute("SELECT COUNT(*) FROM raw_orders").fetchone()[0]
    cols = [c[0] for c in con.execute("DESCRIBE raw_customers").fetchall()]
    con.close()
    assert count == 4
    assert "email" not in cols and "phone" not in cols  # Raw PII stripped

def test_mart_reconciliation_and_rag():
    con = duckdb.connect("warehouse.duckdb", read_only=True)
    net_rev = con.execute("SELECT SUM(net_revenue) FROM fact_orders").fetchone()[0]
    con.close()
    assert round(float(net_rev), 2) == 368.49
    assert build_and_evaluate_rag() >= 80.0