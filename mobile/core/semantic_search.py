from core.config_loader import load_config
config = load_config()

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

COLLECTION_NAME = "mobile_embeddings"
model = SentenceTransformer(config['sentence_transformer']['model'])
client = QdrantClient(config['qdrant']['host'], port=config['qdrant']['port'])

def semantic_search_mobile(query):
    """Perform semantic search on mobile test data embeddings."""
    top_n = config['semantic_search']['general_top_k']
    query_emb = model.encode([query])[0]
    hits = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_emb,
        limit=top_n
    )
    return hits

def enhance_question_with_semantic_search(question):
    """Enhance natural language question with semantic search results."""
    hits = semantic_search_mobile(question)
    
    enhanced_context = []
    for hit in hits:
        if hit.score > 0.7:
            payload = hit.payload
            if payload.get("type") == "semantic":
                enhanced_context.append(f"Semantic match: {payload['synonym']} -> {payload['description']}")
            elif payload.get("type") == "value":
                enhanced_context.append(f"Value match: {payload['column_name']}={payload['value']}")
    
    return enhanced_context

if __name__ == "__main__":
    while True:
        query = input("Enter your question (or 'exit' to quit): ")
        if query.lower() == "exit":
            break
        results = semantic_search_mobile(query)
        for i, hit in enumerate(results):
            print(f"\nRank {i+1} (score: {hit.score:.4f}):")
            print(f"  Payload: {hit.payload}")
