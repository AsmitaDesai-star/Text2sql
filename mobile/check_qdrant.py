import os
import subprocess
import time
from qdrant_client import QdrantClient

def check_and_start_qdrant():
    try:
        client = QdrantClient('localhost', port=6333)
        collections = client.get_collections()
        print('Qdrant connection successful')
        print(f'Collections: {collections}')
        return True
    except Exception as e:
        print(f'Qdrant connection failed: {e}')
        print('Attempting to start Qdrant server...')
        
        if os.path.exists('./qdrant.exe'):
            subprocess.Popen(['./qdrant.exe'])
        else:
            try:
                subprocess.Popen(['qdrant'])
            except FileNotFoundError:
                print('Qdrant not found. Please install Qdrant or use Docker:')
                print('docker run -p 6333:6333 qdrant/qdrant')
                return False
        
        time.sleep(5)
        
        try:
            client = QdrantClient('localhost', port=6333)
            print('Qdrant started successfully')
            return True
        except Exception as e2:
            print(f'Failed to start Qdrant: {e2}')
            return False

if __name__ == "__main__":
    check_and_start_qdrant()
