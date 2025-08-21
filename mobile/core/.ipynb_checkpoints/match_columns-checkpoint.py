from sentence_transformers import SentenceTransformer, util
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, Filter, FieldCondition, MatchValue
import numpy as np
from core.config_loader import load_config

# Load SentenceTransformer and Qdrant
config = load_config()
model = SentenceTransformer(config["embedding"]["model"])
client = QdrantClient(path=config["qdrant"]["path"])

def match_columns_to_question(question, top_k=5):
    question_embedding = model.encode(question).tolist()
    search_result = client.search(
        collection_name=config["qdrant"]["collection_name"],
        query_vector=question_embedding,
        limit=top_k
    )
    return [hit.payload["column_name"] for hit in search_result]
