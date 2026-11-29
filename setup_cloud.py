import hashlib
import json
from pathlib import Path
from threading import Lock

import chromadb

_BUILD_LOCK = Lock()

def build_db_if_needed():
    with _BUILD_LOCK:
        _build_db_if_needed()


def _build_db_if_needed():
    """Build or repair the persistent ChromaDB from the committed chunks."""
    base_dir = Path(__file__).resolve().parent
    db_path = base_dir / 'data' / 'vectordb'
    chunks_path = base_dir / 'data' / 'chunks' / 'all_chunks.json'

    if not chunks_path.is_file():
        raise FileNotFoundError(
            f'Required chunk data is missing: {chunks_path}. '
            'Ensure data/chunks/all_chunks.json is included in the deployment.'
        )

    chunks_bytes = chunks_path.read_bytes()
    chunks_hash = hashlib.sha256(chunks_bytes).hexdigest()
    with chunks_path.open(encoding='utf-8') as f:
        chunks = json.load(f)
    if not chunks:
        raise ValueError(f'No chunks found in {chunks_path}')

    db_path.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(db_path))
    try:
        collection = client.get_collection('eps_knowledge')
    except chromadb.errors.NotFoundError:
        collection = None

    if (
        collection is not None
        and collection.count() == len(chunks)
        and collection.metadata
        and collection.metadata.get('chunks_sha256') == chunks_hash
    ):
        print(f'ChromaDB is ready with {collection.count()} chunks')
        return

    if collection is not None:
        client.delete_collection('eps_knowledge')

    print('Building ChromaDB from chunk data...')
    collection = client.get_or_create_collection(
        name='eps_knowledge',
        metadata={
            'hnsw:space': 'cosine',
            'chunks_sha256': chunks_hash,
        },
    )

    for i in range(0, len(chunks), 50):
        batch = chunks[i:i+50]
        collection.add(
            documents=[c['text'] for c in batch],
            ids=[c['id'] for c in batch],
            metadatas=[{'page_name': c['page_name'],
                        'source_url': c['source_url'],
                        'source_type': c.get('source_type', 'web')}
                       for c in batch],
        )
    print(f'Built DB with {collection.count()} chunks')