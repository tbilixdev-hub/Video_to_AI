import os
import json
from src.embeddings import EmbeddingsGenerator

dataset_path = 'output/dataset.json'
print(f'Dataset exists: {os.path.exists(dataset_path)}')
print(f'File size: {os.path.getsize(dataset_path)} bytes')

if os.path.exists(dataset_path):
    with open(dataset_path) as f:
        data = json.load(f)
    print(f'Keys in dataset: {list(data.keys())}')
    segments = data.get('segments', [])
    print(f'Number of segments: {len(segments)}')
    if segments:
        print(f'First segment: {segments[0]}')
    
    print('\n--- Generating embeddings ---')
    gen = EmbeddingsGenerator()
    emb, enriched = gen.enrich_dataset_with_embeddings(dataset_path)
    print(f'✓ Embeddings type: {type(emb)}')
    if hasattr(emb, 'shape'):
        print(f'✓ Shape: {emb.shape}')
    print('✓ SUCCESS!')
else:
    print('❌ Dataset not found!')
