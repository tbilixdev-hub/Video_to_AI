# RAG System Deployment Guide

## 🚀 From Setup to Production

This guide covers everything needed to get the RAG system running and deployed.

---

## Phase 1: Prerequisites Check

### System Requirements

```
✓ Windows 10/11 or Mac/Linux
✓ Python 3.9+
✓ 4GB RAM minimum (8GB recommended)
✓ 500MB free disk space
✓ Internet connection (for model downloads)
```

### Check Installation

```terminal
python --version
# Should show: Python 3.x.x

pip --version
# Should show: pip x.x.x
```

---

## Phase 2: Environment Setup

### Step 1: Initialize Main Project Environment

```terminal
cd d:\projects\video-ai-dataset
SETUP.bat
```

**What it does:**
- Creates Python virtual environment
- Installs all dependencies
- Downloads AI models (Whisper, YOLOv8, BERT)
- Validates installation

**Time:** 5-10 minutes (first run)

### Step 2: Verify Installation

```terminal
python test_installation.py
```

**Expected Output:**
```
✓ Python environment OK
✓ Required packages installed
✓ CUDA/GPU support optional
✓ Models available
```

---

## Phase 3: Generate Data

### Step 1: Prepare Video

```
Required: MP4 video file
Size: Up to 2GB
Duration: Test with 10-30 min video first
Location: Any accessible path
```

### Step 2: Run Pipeline

```terminal
cd d:\projects\video-ai-dataset
python pipeline.py
```

**Progress Indicators:**
```
[Step 1] Extracting frames...      40%
[Step 2] Generating embeddings...  70%
[Step 3] Detecting scenes...       85%
[Step 4] Exporting datasets...    100%
```

**Generated Files:**
- `output/dataset_with_embeddings.json` ← RAG uses this
- `output/search_index.index` ← RAG uses this
- 11 other analysis files

**Time:** 10-20 minutes per video (depends on length)

---

## Phase 4: Deploy RAG System

### Step 1: Verify Data Files

```terminal
# Check output directory
cd output

# You should see:
dir /s dataset_with_embeddings.json
dir /s search_index.index
dir /s search_index_segments.json
```

If files missing: Run `python ../pipeline.py` again

### Step 2: Start RAG Server

**Windows:**
```terminal
cd rag_system
RUN_RAG.bat
```

**Expected Output:**
```
======================================
  RAG Trading AI - Query System
======================================

[*] Checking Python environment...
[✓] Python environment found
[*] Starting RAG server...
[*] RAG system starting...
[*] Server will be available at: http://localhost:5001
```

**Python (Cross-platform):**
```terminal
cd rag_system
python run_rag.py
```

### Step 3: Access Web Interface

Open browser: **http://localhost:5001**

**Expected UI:**
- Header: "RAG Trading AI"
- Search box with placeholder text
- Example questions list
- Statistics display (segments, frames)

---

## Phase 5: Testing

### Test 1: Basic Search

**Query:** "trading strategies"

**Expected Result:**
- Shows 5 results
- Each has confidence score
- Timestamps visible
- No errors in console

### Test 2: Example Queries

**Action:** Click any example question

**Expected Result:**
- Query auto-fills in search box
- Results appear automatically
- Related keywords display

### Test 3: Detailed Analysis

**After any search:**

**Check:**
- Context section visible
- Keywords extracted
- Confidence bars show
- Metadata displays

### Test 4: Edge Cases

```
✓ Empty search → Shows error message
✓ Special characters → Handled gracefully
✓ Very long query → Truncated appropriately
✓ Rapid searches → Each processes correctly
```

---

## Phase 6: Performance Optimization

### Monitor First Run

**First Search:**
```
Time: 2-5 seconds
Reason: Model loading
This is normal ✓
```

**Subsequent Searches:**
```
Time: <500ms
After models are loaded
```

### Memory Usage

**Typical:**
- Python process: 500-800MB
- Growth: Minimal over time
- No memory leaks

### CPU Usage

**Typical:**
- During search: 30-50%
- Idle: <5%
- Multi-core optimization: Enabled

---

## Phase 7: Production Configuration

### Edit `rag_system/config.py`

```python
# Server
SERVER_PORT = 5001  # Change if needed
DEBUG_MODE = False  # Disable debug for production

# Performance
CACHE_EMBEDDINGS = True  # Always cache
MAX_WORKERS = 4  # For parallel processing

# Search
DEFAULT_TOP_K = 5  # Results per query
SIMILARITY_THRESHOLD = 0.0  # Lower = more results
```

### Restart Server

Changes take effect after restart:
```terminal
# Press Ctrl+C to stop
# Run RUN_RAG.bat or python run_rag.py again
```

---

## Phase 8: API Integration

### Test API Endpoints

#### Endpoint 1: Status Check

```bash
curl http://localhost:5001/api/status
```

**Response:**
```json
{
  "status": "ready",
  "model": "sentence-transformers/all-MiniLM-L6-v2",
  "embeddings_loaded": true,
  "index_loaded": true
}
```

#### Endpoint 2: Search

```bash
curl -X POST http://localhost:5001/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "momentum trading", "top_k": 5}'
```

**Response:**
```json
{
  "query": "momentum trading",
  "results": [
    {
      "text": "...",
      "timestamp": 120.5,
      "confidence": 0.92
    },
    ...
  ]
}
```

#### Endpoint 3: Detailed Search

```bash
curl -X POST http://localhost:5001/api/detailed-search \
  -H "Content-Type: application/json" \
  -d '{"query": "risk management", "top_k": 5}'
```

**Response:**
```json
{
  "sources": [...],
  "context": "...",
  "keywords": {"risk": 3, "management": 2}
}
```

---

## Phase 9: Troubleshooting

### Issue: "Port 5001 already in use"

**Solution 1: Use different port**
```python
# Edit rag_system/config.py
SERVER_PORT = 5002
```

**Solution 2: Find and stop conflicting process**
```terminal
netstat -ano | find "5001"
taskkill /PID [PID] /F
```

### Issue: "Cannot find embeddings"

**Solution:**
```terminal
# Verify file exists
cd output
dir dataset_with_embeddings.json
# If missing, run: python ../pipeline.py
```

### Issue: "Slow searches"

**Check:**
1. First search loads models (normal 2-5s)
2. System resources (Task Manager)
3. FAISS index loading (usually <1s)

### Issue: "Results are empty"

**Check Steps:**
1. Did main pipeline complete?
2. Are output files generated?
3. Try different search terms
4. Check timestamps in results

---

## Phase 10: Deployment Checklist

Before going live, verify:

- ✅ Main pipeline runs successfully
- ✅ Output files generate (13 files)
- ✅ RAG system starts without errors
- ✅ Web UI loads at http://localhost:5001
- ✅ Search queries return results
- ✅ API endpoints respond correctly
- ✅ No error messages in console
- ✅ Performance is <500ms per search
- ✅ All example queries work
- ✅ Mobile browser displays correctly

---

## Extended Usage

### Adding New Videos

**Process:**
1. Place new video in project folder
2. Run: `python pipeline.py`
3. New data auto-adds to embeddings
4. Restart RAG system to load updates

### Batch Processing

**For multiple videos:**
```terminal
# Create processing script
for video in *.mp4
do
  echo "Processing $video"
  python pipeline.py
done
```

### Scheduled Updates

**Windows Task Scheduler:**
```
- Task: Process videos daily
- Schedule: 2 AM daily
- Script: d:\projects\video-ai-dataset\pipeline.py
- Condition: Only if video files updated
```

---

## Production Features

### Feature 1: Query Logging

```python
# Add to app.py to track queries
def log_query(query, results_count):
    with open('queries.log', 'a') as f:
        f.write(f"{datetime.now()} | {query} | {results_count}\n")
```

### Feature 2: Error Notifications

```python
# Add email notifications for errors
import smtplib
if error:
    send_email_alert("RAG System Error", error)
```

### Feature 3: Query Analytics

```python
# Track analytics
queries_today = len([q for q in queries if q.date == today])
avg_response_time = sum(times) / len(times)
```

---

## Scaling Guide

### Single Video
- ✓ Works perfectly
- Time: 10-20 minutes
- Resources: Minimal

### 5-10 Videos
- ✓ Fully supported
- Time: 1-2 hours total
- Memory: 4GB sufficient

### 20+ Videos
- ✓ Works with optimization
- Time: 3-5 hours total
- Memory: 8GB recommended
- Disk: Ensure 10GB free space

### 100+ Videos (Enterprise)
- Use GPU FAISS (faiss-gpu)
- Increase CACHE_EMBEDDINGS
- Consider database backend
- Implement query caching

---

## Backup & Recovery

### Backup Critical Files

```batch
@echo off
xcopy /Y output\ backup\output\
xcopy /Y rag_system\config.py backup\config.py
xcopy /Y venv\ backup\venv\ /E /I
```

### Restore from Backup

```terminal
xcopy backup\output output
xcopy backup\config.py rag_system\config.py
```

---

## Security Considerations

### Localhost Only (Default)

Runs on `127.0.0.1:5001` - only accessible locally

### Enable Network Access (Advanced)

```python
# ONLY if you need network access
SERVER_HOST = '0.0.0.0'  # Warning: opens to network
# Add authentication! See Flask docs
```

### Input Validation

```python
# Already implemented in app.py
if len(query) > 500:
    return {"error": "Query too long"}
```

---

## Monitoring

### System Health Check

```terminal
# Create monitoring script
@echo off
curl http://localhost:5001/api/status
if errorlevel 1 (
    echo ERROR: RAG system down
    REM restart it
    %s\run.bat
)
```

### Log Monitoring

```terminal
# Monitor real-time logs
tail -f rag_system.log
```

---

## Success Indicators

✅ **You're ready for production when:**

1. Pipeline generates all 13 files
2. RAG system starts without errors
3. All searches <500ms response time
4. All endpoints return valid JSON
5. No errors in browser console
6. Documentation is clear
7. Team can troubleshoot

---

## Next Steps

### For Users
- [ ] Run pipeline.py with your video
- [ ] Start RAG system
- [ ] Run test queries
- [ ] Bookmark http://localhost:5001

### For Developers
- [ ] Review source code
- [ ] Implement LLM integration
- [ ] Add authentication
- [ ] Deploy to server

### For Operations
- [ ] Set up monitoring
- [ ] Create backup plan
- [ ] Document recovery process
- [ ] Train users

---

## Support Resources

**Documentation:**
- [README.md](../README.md) - Overview
- [RAG_GUIDE.md](RAG_GUIDE.md) - Complete guide
- [PROJECTS_OVERVIEW.md](../PROJECTS_OVERVIEW.md) - Architecture
- [USER_GUIDE.md](../USER_GUIDE.md) - Detailed instructions

**Testing:**
- Run `python test_installation.py`
- Check `debug_step1.py`, `debug_step2.py`

**Quick Help:**
- Error? → Check troubleshooting section
- Config? → Edit `rag_system/config.py`
- Slow? → First search loads models (~3s)

---

## Version Info

- **Deployment Guide v1.0**
- **RAG System v1.0**  
- **Last Updated:** 2024
- **Status:** Production Ready

---

**Questions?** See [RAG_GUIDE.md](RAG_GUIDE.md) for comprehensive documentation or check project issue tracker.

🎉 **You're ready to deploy!**
