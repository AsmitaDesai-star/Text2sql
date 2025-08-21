# core/embed_columns.py
import json
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from core.config_loader import load_config

# Load config
config = load_config()
qdrant_path = config["qdrant"]["path"]
collection_name = config["qdrant"]["collection_name"]
model_name = config["embedding"]["model"]

# Load metadata
with open("core/column_metadata.json", "r") as f:
    column_metadata = json.load(f)

column_names = list(column_metadata.keys())
column_descriptions = [column_metadata[col] for col in column_names]

# Load model
model = SentenceTransformer(model_name)
embeddings = model.encode(column_descriptions)

# Qdrant client
client = QdrantClient(path=qdrant_path)

# Create collection if not exists
if collection_name not in [c.name for c in client.get_collections().collections]:
    client.recreate_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=embeddings.shape[1], distance=Distance.COSINE)
    )

# Upload points
points = [
    PointStruct(id=i, vector=embeddings[i].tolist(), payload={"column_name": column_names[i]})
    for i in range(len(column_names))
]

client.upsert(collection_name=collection_name, points=points)

print(f"✅ Embedded {len(column_names)} columns into Qdrant collection '{collection_name}'")
