# QUICK START GUIDE

## Initial Setup (One-time)

### 1. Navigate to Project
```bash
cd D:\projects\video-ai-dataset
```

### 2. Activate Virtual Environment
```bash
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### 3. Verify Installation
```bash
python test_installation.py
```

You should see: ✓ INSTALLATION COMPLETE!

## Running the Pipeline

### Basic Usage
```bash
python pipeline.py "D:\ITPM\video.mp4"
```

### With Custom Output Directory
```bash
python pipeline.py "D:\ITPM\video.mp4" --output my_results --frames my_frames
```

### Run Only Specific Step
```bash
# Step 1: Extract frames & transcribe
python pipeline.py "D:\ITPM\video.mp4" --step 1

# Step 2: Generate embeddings
python pipeline.py "D:\ITPM\video.mp4" --step 2

# Step 3: Detect scenes
python pipeline.py "D:\ITPM\video.mp4" --step 3

# Step 4: Export datasets
python pipeline.py "D:\ITPM\video.mp4" --step 4
```

## What Gets Generated?

After running the full pipeline, you'll have:

```
output/
├── 📄 dataset.json                    → Complete dataset with all data
├── 📄 dataset_with_scenes.json        → Dataset organized by scenes
├── 📄 dataset_with_embeddings.json    → Dataset with text embeddings
├── 📄 transcript.json                 → Full transcription
├── 📄 segments.json                   → Transcription segments with timestamps
├── 📄 frames_metadata.json            → Frame info + detected objects
├── 📊 search_index.index              → FAISS vector database
├── 🎓 export_llm_training.json        → For LLM fine-tuning
├── 🖼️ export_vision_language.json     → For vision-language models  
├── 🔍 export_rag.json                 → For RAG systems
└── 📋 EXPORT_SUMMARY.json             → Summary of exports

frames/
├── frame_0000.jpg
├── frame_0001.jpg
├── ...
└── frame_XXXX.jpg
```

## Typical Processing Times

| Step | Task | Speed |
|------|------|-------|
| 1 | Extract frames + transcribe | ~1x video speed |
| 2 | Generate embeddings | ~30 segments/sec |
| 3 | Scene detection | ~30 sec (varies) |
| 4 | Export formats | <1 sec |

**Example**: 1-minute video takes ~2-3 minutes total

## Command Examples

### Example 1: Process Trading Tutorial Video
```bash
python pipeline.py "D:\ITPM\video.mp4"
```

This generates:
- Transcript of all trading concepts
- Frames with technical indicators
- Segments with timestamps
- Embeddings for semantic search
- Datasets ready for AI training

### Example 2: Process Only Step 1 (Extract)
```bash
python pipeline.py "D:\ITPM\video.mp4" --step 1 --output step1_output
```

Outputs:
- Extracted frames
- Transcription
- Object detections

### Example 3: Custom Directories
```bash
python pipeline.py "D:\ITPM\video.mp4" ^
  --output "D:\Results\trading_analysis" ^
  --frames "D:\Results\trading_analysis\extracted_frames"
```

## Advanced Usage

### Search Inside Your Video

After running Step 2, search semantically:

```python
from src.embeddings import EmbeddingsGenerator, SearchIndex

# Load
embeddings_gen = EmbeddingsGenerator()
search_index = SearchIndex()
search_index.load_index("output/search_index.index")

# Search
query = "when did speaker say about liquidity?"
query_vec = embeddings_gen.model.encode([query])[0]
results = search_index.search(query_vec, top_k=3)

# Results
for r in results:
    print(f"{r['segment']['start']:.1f}s: {r['segment']['text']}")
```

### Load and Analyze Dataset

```python
import json

# Load dataset
with open("output/dataset_with_embeddings.json") as f:
    data = json.load(f)

# Access components
print("Video:", data["video_info"]["path"])
print("Duration:", data["video_info"]["frame_count"])
print("Segments:", len(data["segments"]))

# Process each segment
for seg in data["segments"]:
    print(f"[{seg['start']:.1f}s] {seg['text']}")
```

## Troubleshooting

### Issue: Virtual environment not activating
**Solution:**
```bash
# Full path to activate
D:\projects\video-ai-dataset\venv\Scripts\activate.bat
```

### Issue: "ModuleNotFoundError"
**Solution:**
```bash
# Ensure venv is active, then:
pip install -r requirements.txt
```

### Issue: Very slow processing
**Solution:**
- First run downloads models (~2GB) - this is normal
- Subsequent runs are much faster
- Use GPU if available for 5-10x speedup

### Issue: Out of memory
**Solution:**
- Use tqdm for progress: `python pipeline.py video.mp4 --step 1`
- Process shorter videos first
- Close other applications

## Next Steps

1. **Check outputs**: Browse the `output/` directory
2. **Use for training**: Use export files with your AI framework
3. **Build applications**: Create search/RAG interfaces around datasets
4. **Scale up**: Process multiple videos in batches

## File Locations

- **Project**: `D:\projects\video-ai-dataset`
- **Test video**: `D:\ITPM\video.mp4`
- **Outputs**: `output/` (relative to working directory)
- **Frames**: `frames/` (relative to working directory)

## Documentation

For detailed information:
- See `README.md` for full documentation
- Check source code comments for implementation details
- Run `python pipeline.py --help` for all options

## Tips

✅ Start with a short test video to understand the pipeline
✅ Keep test videos under 5 minutes for quick feedback
✅ Use Step-by-step execution to debug issues  
✅ Check logs in terminal output for errors
✅ Use `output/EXPORT_SUMMARY.json` to track what was generated

---

**Ready to start?**

```bash
cd D:\projects\video-ai-dataset
venv\Scripts\activate
python pipeline.py "D:\ITPM\video.mp4"
```

Go! 🚀
