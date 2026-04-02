"""
RAG System Web Application - Flask
Query your video datasets with AI
"""

from flask import Flask, render_template, request, jsonify
import os
import sys
import json
import threading
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag_system import config
from rag_system.rag_engine import RAGEngine

app = Flask(__name__)

# Global RAG engine
rag_engine = None
rag_status = {
    'initialized': False,
    'error': None,
    'dataset_path': None,
    'stats': {}
}
_init_lock = threading.Lock()

def initialize_rag():
    """Initialize RAG engine (idempotent, thread-safe)."""
    global rag_engine, rag_status

    if rag_status['initialized']:
        return True

    with _init_lock:
        if rag_status['initialized']:
            return True
        try:
            dataset_dir = config.DEFAULT_DATASET_DIR
            if not os.path.exists(dataset_dir):
                rag_status['error'] = f"Dataset path not found: {dataset_dir}"
                return False

            rag_engine = RAGEngine(dataset_dir)
            rag_engine.load_models()
            rag_engine.load_dataset()

            rag_status['initialized'] = True
            rag_status['dataset_path'] = dataset_dir
            rag_status['stats'] = rag_engine.get_statistics()
            rag_status['error'] = None
            return True
        except Exception as e:
            rag_status['error'] = str(e)
            rag_status['initialized'] = False
            return False

def ensure_initialized():
    """Lazy init for environments without before_first_request (Flask 3)."""
    if not rag_status['initialized']:
        initialize_rag()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get RAG system status"""
    ensure_initialized()
    return jsonify(rag_status)

@app.route('/api/initialize', methods=['POST'])
def init():
    """Initialize RAG system"""
    if initialize_rag():
        return jsonify({'status': 'initialized', 'stats': rag_status['stats']})
    else:
        return jsonify({'error': rag_status['error']}), 500

@app.route('/api/search', methods=['POST'])
def search():
    """Search dataset"""
    ensure_initialized()
    if not rag_status['initialized']:
        return jsonify({'error': 'RAG system not initialized'}), 400
    
    data = request.json or {}
    query = data.get('query', '').strip()
    top_k = int(data.get('top_k', config.DEFAULT_TOP_K))
    
    if not query:
        return jsonify({'error': 'Query cannot be empty'}), 400

    try:
        results = rag_engine.semantic_search(query, top_k=top_k)
        return jsonify({
            'query': query,
            'results': results,
            'count': len(results)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Chat with RAG system"""
    ensure_initialized()
    if not rag_status['initialized']:
        return jsonify({'error': 'RAG system not initialized'}), 400
    
    data = request.json or {}
    query = data.get('query', '').strip()
    use_llm = bool(data.get('use_llm', False))
    
    if not query:
        return jsonify({'error': 'Query cannot be empty'}), 400

    try:
        response = rag_engine.chat(query, use_llm=use_llm)
        return jsonify(response)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/detailed-search', methods=['POST'])
def detailed_search():
    """Detailed search with context"""
    ensure_initialized()
    if not rag_status['initialized']:
        return jsonify({'error': 'RAG system not initialized'}), 400
    
    data = request.json or {}
    query = data.get('query', '').strip()
    top_k = int(data.get('top_k', 3))
    
    if not query:
        return jsonify({'error': 'Query cannot be empty'}), 400

    try:
        sources = rag_engine.semantic_search(query, top_k=top_k)
        context = rag_engine.get_context_for_query(query, top_k=top_k)
        
        return jsonify({
            'query': query,
            'sources': sources,
            'context': context,
            'keywords': rag_engine.extract_keywords(context, top_n=10),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/examples', methods=['GET'])
def get_examples():
    """Get example queries for trading"""
    return jsonify({'examples': config.EXAMPLE_QUERIES})

if __name__ == '__main__':
    print("=== RAG System - Starting Server ===")
    print(f"Dataset dir: {config.DEFAULT_DATASET_DIR}")
    print("Initializing RAG system...")
    
    initialize_rag()
    
    app.run(debug=config.DEBUG_MODE, host=config.SERVER_HOST, port=config.SERVER_PORT)
