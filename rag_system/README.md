# RAG System - Semantic Search and Query Interface

Query your trading video datasets using natural language AI.

## Quick Start

### 1️⃣ Prerequisites

Ensure the **main pipeline has run** to generate embeddings:
```terminal
cd ..
python pipeline.py
```

### 2️⃣ Start RAG Server

**Windows:**
```terminal
RUN_RAG.bat
```

**Python:**
```terminal
python run_rag.py
```

### 3️⃣ Open Web Interface

Navigate to: **http://localhost:5001**

## Features

✨ **Semantic Search** - Ask questions, not keywords  
📊 **Confidence Scores** - See relevance at a glance  
🎬 **Video Timestamps** - Jump to exact locations  
🔑 **Keyword Extraction** - Understand main topics  
💡 **Example Queries** - Try preset questions  

## Files

- `app.py` - Flask server with API endpoints
- `rag_engine.py` - Semantic search + ranking engine
- `templates/index.html` - Web interface
- `RUN_RAG.bat` - Windows launcher
- `run_rag.py` - Python launcher
- `RAG_GUIDE.md` - Detailed documentation

## API Endpoints

| Method | Endpoint | Purpose |
|--------|-------------|---------|
| POST | `/api/search` | Semantic search with top-k results |
| POST | `/api/chat` | Chat interface (future: with LLM) |
| POST | `/api/detailed-search` | Search + context + keywords |
| GET | `/api/examples` | Get example queries |
| POST | `/api/initialize` | Initialize RAG system |
| GET | `/api/status` | System status |

## Example Query

```json
POST http://localhost:5001/api/search
{
  "query": "trading strategies momentum",
  "top_k": 5
}
```

**Response:**
```json
{
  "results": [
    {
      "text": "We use momentum strategies to capture...",
      "timestamp": 245.5,
      "duration": 45,
      "confidence": 0.92
    },
    ...
  ]
}
```

## Configuration

### Models

**Embedding Model:** `sentence-transformers/all-MiniLM-L6-v2`
- Fast & lightweight (22MB)
- 384 dimensions
- Multilingual compatible

**Vector Search:** FAISS (CPU-optimized)
- Fast exact search
- Scales to 100k+ segments

### Ports

- **RAG Web UI:** `http://localhost:5001`
- **Main App:** `http://localhost:5000`

## Troubleshooting

**"embeddings not loaded"**
→ Run main pipeline first: `python ../pipeline.py`

**"Port 5001 in use"**
→ Change port in `app.py` line: `app.run(port=5001)`

**"Slow search"**
→ First search loads models (~3s), then <500ms each

## Documentation

- **[RAG_GUIDE.md](RAG_GUIDE.md)** - Complete usage guide
- **[../README.md](../README.md)** - Main project docs
- **[../GETTING_STARTED.md](../GETTING_STARTED.md)** - Setup guide

## Architecture

```
Query (Natural Language)
    ↓
Sentence-BERT Encoding
    ↓
FAISS Vector Search
    ↓
Retrieve Top-K Results
    ↓
Format with Metadata
    ↓
Web UI Display
```

## Next Steps

1. ✅ Search your videos semantically
2. ✅ Explore all trading discussions
3. ⏳ Integrate LLM for AI-generated answers
4. ⏳ Build trading strategy insights

---

**Ready?** Start RAG and ask your first question! 🚀

See [RAG_GUIDE.md](RAG_GUIDE.md) for complete documentation.
