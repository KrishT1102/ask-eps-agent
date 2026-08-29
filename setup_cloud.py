import os, json, chromadb
from xmlrpc import client
def build_db_if_needed():
    '''Build ChromaDB from chunks if it does not exist'''
    db_path = 'data/vectordb'
    chunks_path = 'data/chunks/all_chunks.json'

    # Skip if already built
    if os.path.exists(db_path) and os.listdir(db_path):
        return
    
    if not os.path.exists(chunks_path):
        print('No chunks file found — skipping DB build')
        return
    
    print('Building ChromaDB for first time...')
    with open(chunks_path) as f:
        chunks = json.load(f)

    os.makedirs(db_path, exist_ok=True)
    client = chromadb.PersistentClient(path=db_path)
    collection = client.get_or_create_collection('eps_knowledge')

    for i in range(0, len(chunks), 50):
        batch = chunks[i:i+50]
        collection.add(
            documents=[c['text'] for c in batch],
            ids= [c['id'] for c in batch],
            metadatas=[{'page_name': c['page_name'],
                        'source_url': c['source_url']}
                       for c in batch],
        )
    print(f'Built DB with {collection.count()} chunks')