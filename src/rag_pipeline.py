import duckdb
import chromadb
from chromadb.utils import embedding_functions

DB_PATH = "warehouse.duckdb"
CHROMA_PATH = "./chroma_store"

def build_and_evaluate_rag():
    con = duckdb.connect(DB_PATH, read_only=True)
    df = con.execute("""
        SELECT product_name, category, COUNT(*) AS total_orders, SUM(net_revenue) AS revenue
        FROM fact_orders
        GROUP BY 1, 2
        ORDER BY product_name
    """).df()
    con.close()

    client = chromadb.PersistentClient(path=CHROMA_PATH)
    ef = embedding_functions.DefaultEmbeddingFunction()
    try:
        client.delete_collection("retail_knowledge")
    except Exception:
        pass
    collection = client.create_collection(name="retail_knowledge", embedding_function=ef)

    docs, metadatas, ids = [], [], []
    product_id_map = {}
    for idx, row in df.iterrows():
        slug = row["product_name"].lower().replace(" ", "_")
        doc_id = f"prod_{slug}"
        product_id_map[row["product_name"]] = doc_id
        text = (
            f"Product: {row['product_name']} | Category: {row['category']} | "
            f"Total Orders: {row['total_orders']} | Net Revenue: ${row['revenue']:.2f}."
        )
        docs.append(text)
        metadatas.append({"category": row["category"], "product": row["product_name"]})
        ids.append(doc_id)

    docs.append("Return Policy: Electronics and Accessories can be returned within 14 days in original packaging. Furniture has a 30-day return window.")
    metadatas.append({"category": "Policy", "product": "General"})
    ids.append("policy_1")

    collection.add(documents=docs, metadatas=metadatas, ids=ids)

    eval_queries = [
        {"query": "What is the return window for Furniture?", "expected_id": "policy_1"},
        {"query": "How much net revenue did Ergonomic Chair generate?", "expected_id": product_id_map["Ergonomic Chair"]},
        {"query": "Show performance for Mechanical Keyboard", "expected_id": product_id_map["Mechanical Keyboard"]},
    ]

    hits = 0
    for item in eval_queries:
        res = collection.query(query_texts=[item["query"]], n_results=3)
        retrieved_ids = res["ids"][0]
        if item["expected_id"] in retrieved_ids:
            hits += 1

    hit_rate_at_3 = (hits / len(eval_queries)) * 100
    print(f"RAG Indexing Complete: {len(docs)} chunks | Hit Rate @3: {hit_rate_at_3:.1f}%")
    return hit_rate_at_3

if __name__ == "__main__":
    build_and_evaluate_rag()