# 🎬 Video AI Dataset Generator - User Guide

## ⚡ Quick Start (3 Steps)

### **Step 1: Start the Application**

**Option A - Double-click (Easiest):**
```
Double-click: RUN_APP.bat
```

**Option B - Python:**
```bash
python run_app.py
```

**Option C - Manual:**
```bash
cd D:\projects\video-ai-dataset
.\venv\Scripts\activate
python flask_app\app.py
```

### **Step 2: Open in Browser**
- Browser will auto-open to: `http://127.0.0.1:5000`
- If not, manually navigate to that URL

### **Step 3: Use the App**
1. ✅ Select a video file
2. ✅ Choose output folder
3. ✅ Name your dataset
4. ✅ Click "Start Processing"
5. ✅ Wait for completion (~20-30 min)
6. ✅ Download your files

---

## 📖 How It Works

### **What the App Does:**

```
Video Input
    ↓
[Step 1] Extract Frames + Transcribe + Detect Objects
    ↓
[Step 2] Generate Embeddings + Build Search Index
    ↓
[Step 3] Detect Scenes + Segment Video
    ↓
[Step 4] Export in 3 AI-Ready Formats
    ↓
Datasets Ready for AI Training
```

### **Output Files Generated:**

| File | Size | Purpose |
|------|------|---------|
| `export_llm_training.json` | ~0.3-1 MB | Fine-tune ChatGPT/Llama |
| `export_vision_language.json` | ~2-5 MB | Train vision models (CLIP, LLaVA) |
| `export_rag.json` | ~0.1-1 MB | Build RAG knowledge bases |
| `dataset_with_embeddings.json` | ~5-15 MB | Full dataset with embeddings |
| `search_index.index` | ~0.3-1 MB | Vector search (semantic) |
| `transcript.json` | ~0.1-0.5 MB | Full video transcription |
| `frames_metadata.json` | ~5-10 MB | All frame data + detections |

---

## 🎯 Use Cases & Next Steps

### **Use Case 1: LLM Fine-tuning for Trading Strategies**

After generation:
```python
from datasets import load_dataset

# Load training dataset
dataset = load_dataset('json', data_files='export_llm_training.json')

# Fine-tune with any LLM framework
# Then ask: "Generate a trading checklist from video"
```

**Result:** AI model trained on your trading videos

---

### **Use Case 2: Search Your Video Content**

```python
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# Load search index
index = faiss.read_index('search_index.index')
with open('search_index_segments.json') as f:
    segments = json.load(f)

# Query encoder
model = SentenceTransformer('all-MiniLM-L6-v2')

# Search for topics
query = "What is the risk management strategy?"
query_emb = model.encode([query])[0].reshape(1, -1).astype(np.float32)
distances, indices = index.search(query_emb, k=5)

# Show top 5 matching segments
for idx in indices[0]:
    print(f"Match: {segments[idx]['text']}")
```

**Result:** Semantic search across all videos

---

### **Use Case 3: Vision-Language Models**

```python
# Train CLIP or LLaVA on video frames + captions
# Use export_vision_language.json

# Then: Upload image → Get video context
```

---

## 🚀 Running Multiple Videos

1. Click "🔄 Process Another Video" after completion
2. Or restart the app: `RUN_APP.bat`
3. Each video creates separate output folder

---

## ⚠️ Troubleshooting

### **Issue: "Video file not found"**
- Check video path exists
- Use absolute paths (e.g., `D:\Videos\trading.mp4`)

### **Issue: "Output folder not found"**
- Create folder first
- Make sure you have write permissions

### **Issue: App won't start**
- Install Flask: `pip install flask`
- Check Python path: `python --version`

### **Issue: Processing stuck**
- Whisper transcription is slow (~15-20 min on CPU)
- GPU would be 5-10x faster

### **Issue: Out of memory**
- Close other applications
- Use smaller videos first (< 1 hour)

---

## 📊 Processing Times

| Step | Time | Resource |
|------|------|----------|
| Step 1: Extract + Transcribe | 15-20 min | CPU + GPU (Whisper + YOLO) |
| Step 2: Embeddings | 2-5 min | CPU (Sentence-BERT) |
| Step 3: Scene Detection | 1-2 min | CPU |
| Step 4: Export | 1-2 min | Disk I/O |
| **Total** | **20-30 min** | 1-2 GB RAM |

---

## 🎓 What's Next?

Once you have your datasets:

### **Option 1: LLM Fine-tuning**
```bash
pip install axolotl
# Fine-tune on export_llm_training.json
```

### **Option 2: RAG Knowledge Base**
```bash
pip install langchain
pip install chromadb
# Build semantic search API
```

### **Option 3: Vision-Language Model**
```bash
pip install transformers
# Fine-tune LLaVA on export_vision_language.json
```

### **Option 4: Web API**
```python
# Create FastAPI server with semantic search
# Let users query your video database
```

---

## 💡 Pro Tips

1. **Use GPU** - Install `torch` with CUDA for 5-10x speedup
2. **Batch processing** - Process multiple videos in sequence
3. **Sample videos** - Test with short 5-min videos first
4. **Monitor folder** - Check output folder during processing to see intermediate files
5. **Keep originals** - Save original frames for reference

---

## 📞 Support

For errors, check:
1. Terminal output (will show detailed error messages)
2. Python version: `python --version` (should be 3.8+)
3. Dependencies: `pip list | grep -E "torch|whisper|opencv"`

---

## 🎉 You're Ready!

Run `RUN_APP.bat` or `python run_app.py` to start building AI datasets from videos!

Questions? The app provides real-time feedback and error messages during processing.
