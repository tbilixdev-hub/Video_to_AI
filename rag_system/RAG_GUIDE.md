# RAG System Guide - Query Trading Videos with AI

## 📖 Overview

The **RAG (Retrieval-Augmented Generation) System** lets you search and query your video datasets using semantic AI. Instead of simple keyword search, you can ask questions in natural language and get intelligent answers backed by relevant video segments.

**Example Queries:**
- "What trading strategies were discussed?"
- "Find information about market volatility"
- "Show me technical analysis examples"
- "What were the key insights from this training session?"

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Ensure Main Pipeline is Complete

First, run the main video processing pipeline to generate the required datasets:

```terminal
cd d:\projects\video-ai-dataset
python pipeline.py
```

This generates:
- `output/dataset_with_embeddings.json` - All video segments with AI embeddings
- `output/search_index.index` - FAISS vector search index
- Other analysis files

### Step 2: Start RAG System

**Windows:**
```terminal
cd d:\projects\video-ai-dataset\rag_system
RUN_RAG.bat
```

**Python (any OS):**
```terminal
cd d:\projects\video-ai-dataset\rag_system
python run_rag.py
```

### Step 3: Open Web Interface

Automatically opens at: **http://localhost:5001**

You should see:
- 🔍 Search box for queries
- 💡 Example questions you can click
- 📊 Statistics about your dataset

---

## 💡 Usage Examples

### Example 1: Search for Trading Strategies

**Query:** "What trading strategies explained?"

**RAG Returns:**
- Top 5 matching video segments
- Confidence scores for each match
- Exact timestamps where strategy was discussed
- Combined context from all sources

### Example 2: Find Technical Analysis

**Query:** "technical analysis indicators"

**RAG Returns:**
- Video segments discussing indicators
- Time locations in your videos
- Key topics extracted (keywords)
- Semantic relevance scores

### Example 3: Market Insights

**Query:** "market volatility analysis"

**RAG Returns:**
- All segments discussing volatility
- Combined context from multiple parts
- Linked to exact video timestamps
- Related topics found in dataset

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────┐
│            RAG Query Interface               │
│        (Web browser - port 5001)             │
└──────────────────┬──────────────────────────┘
                   │ User Query
                   ▼
┌─────────────────────────────────────────────┐
│          Flask API Server                    │
│  - /api/search        (semantic search)     │
│  - /api/chat          (Q&A interface)      │
│  - /api/examples      (sample questions)   │
└──────────────────┬──────────────────────────┘
                   │
        ┌──────────┴──────────┐
        ▼                     ▼
   ┌────────────┐     ┌──────────────────┐
   │ Sentence   │     │   FAISS Index    │
   │ Transformer│     │  Vector Search   │
   │  (BERT)   │     │   (Fast)         │
   └─────┬──────┘     └────────┬─────────┘
         │                    │
         └──────────┬─────────┘
                    ▼
        ┌──────────────────────┐
        │  Embeddings Database │
        │ (dataset_with_       │
        │  embeddings.json)    │
        └──────────────────────┘
```

### How It Works:

1. **Encoding:** Your query is converted to a semantic embedding using Sentence-BERT
2. **Searching:** FAISS finds the 5 most similar segments from your videos
3. **Retrieving:** Exact text, timestamps, and metadata are retrieved
4. **Ranking:** Results ranked by relevance confidence score
5. **Formatting:** Results format with sources and context for easy reading

---

## 🔧 API Endpoints (Advanced)

### Semantic Search

**Endpoint:** `POST /api/search`

```json
Request:
{
  "query": "trading strategies",
  "top_k": 5
}

Response:
{
  "query": "trading strategies",
  "results": [
    {
      "text": "We use momentum...",
      "timestamp": 245.5,
      "duration": 45,
      "confidence": 0.87,
      "segment_id": "seg_142"
    }
  ]
}
```

### Detailed Search

**Endpoint:** `POST /api/detailed-search`

```json
Request:
{
  "query": "volatility",
  "top_k": 5
}

Response:
{
  "query": "volatility",
  "sources": [
    {
      "text": "Segment text...",
      "timestamp": 120.0,
      "confidence": 0.92
    }
  ],
  "context": "Combined context from all sources...",
  "keywords": {
    "volatility": 3,
    "market": 2,
    "analysis": 2
  }
}
```

### System Status

**Endpoint:** `GET /api/status`

```json
Response:
{
  "status": "ready",
  "model": "sentence-transformers/all-MiniLM-L6-v2",
  "embeddings_loaded": true,
  "index_loaded": true
}
```

### Example Queries

**Endpoint:** `GET /api/examples`

```json
Response:
{
  "examples": [
    "What trading strategies discussed?",
    "Show me technical analysis",
    "How does risk management work?",
    ...
  ]
}
```

---

## 🎯 Features Explained

### Semantic Search
- **What it does:** Understands meaning, not just keywords
- **Example:** Query "market risk" finds segments about "volatility analysis" because they're semantically similar
- **Benefit:** Finds relevant content even with different wording

### Confidence Scores
- **Range:** 0 to 1 (1.0 = perfect match)
- **How to read:** 0.9+ = highly relevant, 0.7+ = relevant, <0.7 = weak match
- **Visual:** Confidence bar shows at a glance

### Timestamps
- **Format:** MM:SS (minutes:seconds)
- **Use:** Click or note down to jump to exact location in video
- **Benefit:** Quickly find relevant parts of long videos

### Keyword Extraction
- **What it does:** Automatically finds main topics in search results
- **Example:** Searching for "trading" extracts keywords like "momentum", "analysis", "risk"
- **Use:** Understand themes across multiple video segments

---

## 📊 Performance Tips

### For Best Results:

1. **Specific Queries**
   - ✓ "momentum trading strategy"
   - ✗ "stuff" or "things"

2. **Follow-up Questions**
   - Try different phrasings to find all relevant content
   - Build on previous searches

3. **Combine Results**
   - Review multiple top results for comprehensive understanding
   - Use keyword extraction to refine follow-up queries

### Search Speed:
- Average query: <500ms
- Scales to 100,000+ video segments
- No additional setup needed

---

## 🔗 Integration with Main Project

### Connection Points:

```
Main Project (Video Processing)
    ↓
output/ folder with embeddings + FAISS index
    ↓
RAG System loads this data
    ↓
Provides query interface
```

### Data Flow:

1. Run main `pipeline.py` → generates embeddings
2. RAG system loads embeddings on startup
3. User queries through web interface
4. Results linked to original video timestamps

---

## 🛠️ Troubleshooting

### "ModuleNotFoundError: sentence_transformers"

**Solution:**
```terminal
python run_rag.py
```

The launcher automatically handles dependencies. If still failing:

```terminal
pip install sentence-transformers faiss-cpu
```

### "Cannot find embeddings file"

**Solution:**
1. Verify main pipeline completed
2. Check that `output/dataset_with_embeddings.json` exists
3. Run main pipeline again if missing

### "Server won't start"

**Solution:**
1. Check port 5001 is available (no other process running)
2. Verify Python environment is activated
3. Try: `netstat -an | find "5001"` to check port

### "Slow search results"

**Solution:**
- This is normal for first embedding load (few seconds)
- Subsequent searches are instant (<500ms)
- If consistently slow, check system resources

---

## 🚀 Advanced: Adding LLM Integration

To add AI-generated answers (not just search), integrate an LLM:

### Option 1: OpenAI API (Cloud)

```python
# In rag_engine.py, implement _generate_with_llm():
import openai

def _generate_with_llm(self, query, context):
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a trading analyst..."},
            {"role": "user", "content": f"Based on: {context}\n\nQuestionQuestion: {query}"}
        ]
    )
    return response.choices[0]['message']['content']
```

### Option 2: Ollama (Local, Free)

```bash
# Install: https://ollama.ai
# Pull model: ollama pull mistral
# Run server: ollama serve

# Then in rag_engine.py:
import requests

def _generate_with_llm(self, query, context):
    response = requests.post('http://localhost:11434/api/generate', json={
        'model': 'mistral',
        'prompt': f'Context: {context}\n\nQuestion: {query}',
        'stream': False
    })
    return response.json()['response']
```

---

## 📚 Related Documentation

- [README.md](../README.md) - Main project overview
- [GETTING_STARTED.md](../GETTING_STARTED.md) - Setup guide
- [USER_GUIDE.md](../USER_GUIDE.md) - Video processor usage
- [PORTABLE_SETUP.md](../PORTABLE_SETUP.md) - Portability guide

---

## 💬 Questions?

**Common Queries:**

- **Q: Can I query multiple videos at once?**  
  A: Yes! The RAG system searches across all segments from all processed videos

- **Q: How many videos can the system handle?**  
  A: Tested with 20+ videos. Scales to 100+ with proper resources

- **Q: Can I add new videos after initial processing?**  
  A: Run main pipeline again with all videos → generates new embeddings/index → restart RAG

- **Q: What languages does the BERT model support?**  
  A: English primarily. Multilingual version available via model selection

---

## 📝 Version Info

- **RAG System v1.0**
- **Framework:** Flask + Sentence-Transformers + FAISS
- **Model:** sentence-transformers/all-MiniLM-L6-v2 (384 dimensions)
- **Vector Index:** FAISS (Flat, CPU-based)
- **API Version:** 1.0

---

**Created:** 2024 | MIT License | Trading AI Dataset Project
