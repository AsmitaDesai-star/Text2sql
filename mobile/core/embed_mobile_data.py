import json
import pandas as pd
from core.config_loader import load_config
config = load_config()

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct

client = QdrantClient(config['qdrant']['host'], port=config['qdrant']['port'])
COLLECTION_NAME = "mobile_embeddings"
VECTOR_SIZE = 384

def create_mobile_embeddings():
    """Create embeddings for mobile test data columns and representative row data."""
    
    client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE)
    )
    
    df = pd.read_csv("mobile_test_data.csv")
    
    model = SentenceTransformer(config['sentence_transformer']['model'])
    
    texts = []
    payloads = []
    
    columns_info = {
        "Test ID": "Unique identifier for each test case",
        "Category": "Main testing category like Connectivity, UI/UX, Security, Hardware, Software, Audio, Camera, Performance, Usability, Compatibility",
        "Subcategory": "Specific subcategory within the main category",
        "Device Type": "Type of device being tested like Android, Tablet, Smart TV, Wearable",
        "Test Case Description": "Description of what is being tested",
        "Expected Result": "What the test should achieve",
        "Actual Result": "What actually happened during the test",
        "Status": "Test result status: Pass, Fail, Pending, Blocked",
        "Priority": "Test priority level: High, Medium, Low",
        "Execution Time (min)": "Time taken to execute the test in minutes",
        "Tester": "Person who executed the test",
        "Date": "Date when test was executed",
        "Build Version": "Software build version being tested",
        "Notes": "Additional notes about the test"
    }
    
    for col, description in columns_info.items():
        col_text = f"Column: {col}. {description}"
        texts.append(col_text)
        payloads.append({
            "type": "column",
            "column_name": col,
            "description": description
        })
    
    status_values = df["Status"].unique()
    for status in status_values:
        status_text = f"Test status: {status}. Tests with this status"
        texts.append(status_text)
        payloads.append({
            "type": "value",
            "column_name": "Status",
            "value": status,
            "description": f"Tests with status {status}"
        })
    
    priority_values = df["Priority"].unique()
    for priority in priority_values:
        priority_text = f"Test priority: {priority}. Tests with this priority level"
        texts.append(priority_text)
        payloads.append({
            "type": "value",
            "column_name": "Priority",
            "value": priority,
            "description": f"Tests with priority {priority}"
        })
    
    categories = df["Category"].unique()
    for category in categories:
        category_text = f"Test category: {category}. Tests in this category"
        texts.append(category_text)
        payloads.append({
            "type": "value",
            "column_name": "Category",
            "value": category,
            "description": f"Tests in category {category}"
        })
    
    device_types = df["Device Type"].unique()
    for device_type in device_types:
        device_text = f"Device type: {device_type}. Tests for this device"
        texts.append(device_text)
        payloads.append({
            "type": "value",
            "column_name": "Device Type",
            "value": device_type,
            "description": f"Tests for device {device_type}"
        })
    
    semantic_synonyms = [
        ("failed tests", "Tests with status Fail"),
        ("passed tests", "Tests with status Pass"),
        ("high importance", "Tests with priority High"),
        ("high priority", "Tests with priority High"),
        ("low priority", "Tests with priority Low"),
        ("medium priority", "Tests with priority Medium"),
        ("longest test", "Test with maximum execution time"),
        ("highest time", "Test with maximum execution time"),
        ("most failures", "Device type with most failed tests"),
        ("blocked tests", "Tests with status Blocked"),
        ("pending tests", "Tests with status Pending")
    ]
    
    for synonym, description in semantic_synonyms:
        texts.append(f"Semantic query: {synonym}. {description}")
        payloads.append({
            "type": "semantic",
            "synonym": synonym,
            "description": description
        })
    
    embeddings = model.encode(texts, convert_to_numpy=True)
    
    points = [PointStruct(id=i, vector=embeddings[i], payload=payloads[i]) for i in range(len(texts))]
    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"Uploaded {len(points)} embeddings to Qdrant collection '{COLLECTION_NAME}'.")

if __name__ == "__main__":
    create_mobile_embeddings()
