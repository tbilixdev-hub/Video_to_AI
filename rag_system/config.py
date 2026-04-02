"""
RAG System Configuration
Override paths or model choices via environment variables when needed.
"""

import os

# Server Configuration
SERVER_HOST = '0.0.0.0'
SERVER_PORT = 5001
DEBUG_MODE = True

# AI Model Configuration
EMBEDDING_MODEL = os.getenv('RAG_EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
EMBEDDING_DIMENSION = int(os.getenv('RAG_EMBEDDING_DIM', '384'))  # all-MiniLM-L6-v2
MODEL_CACHE_DIR = os.getenv('RAG_MODEL_CACHE', os.path.join(os.path.dirname(__file__), '..', 'model_cache'))

# Search Configuration
DEFAULT_TOP_K = int(os.getenv('RAG_DEFAULT_TOP_K', '5'))
MAX_TOP_K = int(os.getenv('RAG_MAX_TOP_K', '20'))
SIMILARITY_THRESHOLD = float(os.getenv('RAG_SIMILARITY_THRESHOLD', '0.0'))

# Dataset Configuration
DEFAULT_DATASET_DIR = os.path.abspath(os.getenv('RAG_DATASET_DIR', os.path.join(os.path.dirname(__file__), '..', 'output')))
DATASET_JSON = os.path.join(DEFAULT_DATASET_DIR, 'dataset_with_embeddings.json')
EMBEDDINGS_NPY = os.path.join(DEFAULT_DATASET_DIR, 'dataset_with_embeddings_embeddings.npy')
FAISS_INDEX_PATH = os.path.join(DEFAULT_DATASET_DIR, 'search_index.index')
FAISS_SEGMENTS_PATH = os.path.join(DEFAULT_DATASET_DIR, 'search_index_segments.json')

# Processing Configuration
BATCH_SIZE = 32
MAX_CONTEXT_LENGTH = 2000  # Max characters in context response

# Example Queries (shown in web UI)
EXAMPLE_QUERIES = [
    "What trading strategies were discussed?",
    "Show me technical analysis examples",
    "Explain risk management approaches",
    "What market conditions were analyzed?",
    "Discuss volatility and market trends",
    "Share insights about momentum trading",
    "Explain fundamental analysis concepts",
    "What entry and exit strategies?",
    "How to manage portfolio allocation?",
    "Discuss trading psychology and discipline"
]

# Logging Configuration
LOG_LEVEL = os.getenv('RAG_LOG_LEVEL', 'INFO')  # DEBUG, INFO, WARNING, ERROR
LOG_FILE = os.getenv('RAG_LOG_FILE', 'rag_system.log')

# Performance Configuration
FAISS_GPU = False  # Use GPU acceleration (requires faiss-gpu)
CACHE_EMBEDDINGS = True  # Cache model embeddings in memory
MAX_WORKERS = 4  # For parallel processing

# Advanced Features (Future)
USE_RERANKER = False  # Re-rank results for better accuracy
USE_SUMMARY = True  # Generate context summaries
EXTRACT_KEYWORDS = True  # Extract key topics from results
