import os
import json
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

# Paths
SCHEMA_PATH = os.path.join('embeddings', 'schema.json')
CATEGORICAL_PATH = os.path.join('embeddings', 'categorical_semantics.json')
CHROMA_DIR = os.path.join('embeddings', 'chroma_db')

# Load schema
with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
    schema = json.load(f)

# Load categorical semantics
with open(CATEGORICAL_PATH, 'r', encoding='utf-8') as f:
    categorical = json.load(f)

# Initialize embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')

# Initialize ChromaDB client
client = chromadb.Client(Settings(persist_directory=CHROMA_DIR))
collection = client.get_or_create_collection('banking_semantics')

entries = []

# 1. Tables
for table, table_info in schema.items():
    text = f"Table: {table}. {table_info.get('description', '')}"
    entries.append({
        'type': 'table',
        'text': text,
        'table': table,
        'column': None,
        'value': None,
        'synonym': None,
        'metadata': {'table': table}
    })

# 2. Columns
for table, table_info in schema.items():
    for col, col_info in table_info.get('columns', {}).items():
        text = f"Column: {col} in table {table}. {col_info.get('description', '')}"
        entries.append({
            'type': 'column',
            'text': text,
            'table': table,
            'column': col,
            'value': None,
            'synonym': None,
            'metadata': {'table': table, 'column': col}
        })

# 3. Values & Synonyms
syn_map = categorical.get('synonym_to_value', {})
for table, table_syns in syn_map.items():
    for col, val_map in table_syns.items():
        for syn, canonical in val_map.items():
            text = f"Value: {syn} (synonym for {canonical}) in {table}.{col}"
            entries.append({
                'type': 'value',
                'text': text,
                'table': table,
                'column': col,
                'value': canonical,
                'synonym': syn,
                'metadata': {'table': table, 'column': col, 'value': canonical, 'synonym': syn}
            })

# Also embed canonical values and their descriptions
for table, table_vals in categorical.items():
    if table == 'synonym_to_value':
        continue
    for col, val_dict in table_vals.items():
        for val, vinfo in val_dict.items():
            text = f"Value: {val} in {table}.{col}. {vinfo.get('description', '')}"
            entries.append({
                'type': 'value',
                'text': text,
                'table': table,
                'column': col,
                'value': val,
                'synonym': None,
                'metadata': {'table': table, 'column': col, 'value': val}
            })
            # Also embed synonyms as separate entries
            for syn in vinfo.get('synonyms', []):
                text = f"Value: {syn} (synonym for {val}) in {table}.{col}"
                entries.append({
                    'type': 'value',
                    'text': text,
                    'table': table,
                    'column': col,
                    'value': val,
                    'synonym': syn,
                    'metadata': {'table': table, 'column': col, 'value': val, 'synonym': syn}
                })

# 4. (Optional) Add user input examples if you want to pre-populate
# entries.append({ ... })

# Batch embed and insert into ChromaDB
print(f"Embedding and inserting {len(entries)} entries into ChromaDB...")
BATCH_SIZE = 64
for i in tqdm(range(0, len(entries), BATCH_SIZE)):
    batch = entries[i:i+BATCH_SIZE]
    texts = [e['text'] for e in batch]
    embeddings = model.encode(texts, show_progress_bar=False).tolist()
    ids = [f"{e['type']}_{e['table']}_{e.get('column')}_{e.get('value')}_{e.get('synonym')}_{i+j}" for j, e in enumerate(batch)]
    metadatas = [e['metadata'] for e in batch]
    collection.add(
        embeddings=embeddings,
        documents=texts,
        ids=ids,
        metadatas=metadatas
    )

print(f"✅ Done! ChromaDB vector store is ready at {CHROMA_DIR}") 