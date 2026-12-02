import duckdb
import streamlit as st
import chromadb

st.set_page_config(page_title="Retail AI Analytics & RAG", layout="wide")
st.title("Retail Analytics Mart & AI Knowledge Assistant")

con = duckdb.connect("warehouse.duckdb", read_only=True)
orders_df = con.execute("SELECT * FROM fact_orders").df()
customers_df = con.execute("SELECT * FROM dim_customers WHERE is_current = TRUE").df()
con.close()

# Reconciled KPIs
col1, col2, col3 = st.columns(3)
col1.metric("Total Orders", len(orders_df))
col2.metric("Net Reconciled Revenue", f"${orders_df['net_revenue'].sum():,.2f}")
col3.metric("Active Customers", len(customers_df))

st.subheader("Fact Orders (Reconciled Mart)")
st.dataframe(orders_df, use_container_width=True)

st.subheader("AI-Ready RAG Knowledge Search")
query = st.text_input("Ask a question about product revenue or return policies:", "What is the return window for Furniture?")
if query:
    client = chromadb.PersistentClient(path="./chroma_store")
    collection = client.get_collection("retail_knowledge")
    results = collection.query(query_texts=[query], n_results=2)
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        st.info(f"**Source ({meta['category']}):** {doc}")