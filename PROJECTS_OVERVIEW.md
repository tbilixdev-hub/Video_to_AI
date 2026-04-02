# Complete Project Architecture Overview

## 🎯 Three-Layer System

This project consists of **three integrated components** that work together:

```
Layer 1: Video Processing
    ↓ (generates)
Layer 2: REST APIs & Web Interfaces
    ↓ (uses)
Layer 3: RAG Query System
```

---

## 📊 System Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                   MAIN PROJECT STRUCTURE                         │
└──────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────┐   ┌──────────────────────────┐
│  LAYER 1: DATA GENERATION       │   │  YOUR TRADING VIDEOS     │
│                                 │   │  (any MP4 format)        │
│  • Video Frame Extraction       │──▶│                          │
│  • Audio Transcription          │   │                          │
│  • Object Detection (YOLOv8)    │   │                          │
│  • Scene Segmentation           │   │                          │
│  • Semantic Embeddings (BERT)   │   └──────────────────────────┘
│                                 │
│  Entry Point: python pipeline.py│
│  Time: 10-20 min per video      │
└────────────────┬────────────────┘
                 │ (Generates 13 output files)
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 2: OUTPUT DATA (in output/ folder)                       │
│                                 │
│  • export_llm_training.json     ◄──── [Input to LLM training]
│  • export_vision_language.json  ◄──── [Input to Vision models]
│  • export_rag.json             ◄──── [Input to RAG system]
│  • dataset_with_embeddings.json ◄──── [Vector database]
│  • search_index.index          ◄──── [FAISS index]
│  • Transcripts, metadata, etc   │
│                                 │
└─────────────────────────────────────────────────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
        ▼                 ▼
┌────────────────┐  ┌──────────────────────┐
│  LAYER 2A:     │  │  LAYER 2B:           │
│  MAIN WEB APP  │  │  RAG QUERY SYSTEM   │
│                │  │                      │
│  Flask Server  │  │  Flask Server        │
│  Port: 5000    │  │  Port: 5001         │
│  RUN_APP.bat   │  │  RUN_RAG.bat        │
│                │  │                      │
│  ✅ Upload     │  │  ✅ Semantic Search │
│  ✅ Process    │  │  ✅ Query Interface │
│  ✅ Download   │  │  ✅ Confidence      │
│  ✅ Results    │  │  ✅ Timestamps     │
│                │  │                      │
│ (HTML/CSS/JS)  │  │  (HTML/CSS/JS)      │
└────────────────┘  └──────────────────────┘
```

---

## 🚀 Detailed Workflow

### **Step 1: Data Generation (One-time)**

```terminal
cd d:\projects\video-ai-dataset
python pipeline.py
```

**What happens:**

1. **Frame Extraction** (Step 1)
   - Extract 2 frames per second from video
   - Save as individual files
   - Result: ~15,000 frames for a 2-hour video

2. **Transcription** (Part of Step 1)
   - Use Whisper AI to transcribe audio
   - Generate subtitle file
   - Create time-indexed text

3. **Object Detection** (Part of Step 1)
   - Run YOLOv8 on extracted frames
   - Detect trading charts, people, objects
   - Save detection metadata

4. **Embeddings Generation** (Step 2)
   - Use Sentence-BERT to create semantic embeddings
   - Convert text → 384-dimensional vectors
   - Create FAISS index for fast search

5. **Scene Detection** (Step 3)
   - Segment video into logical scenes
   - Group related content together
   - Enable topic-based analysis

6. **Export Formats** (Step 4)
   - Create LLM training format
   - Create Vision-language format
   - Create RAG-ready format
   - Save 13 files total

**Output:** `output/` folder with all datasets ready

---

### **Step 2A: Main Web Application (For Batch Processing)**

```terminal
cd d:\projects\video-ai-dataset
RUN_APP.bat
```

**Access:** http://localhost:5000

**Features:**
- 📁 Browse PC for video files
- 📊 Real-time processing display
- 📥 Download processed results
- 📈 View generation statistics

**Use Cases:**
- Process multiple videos
- Check generation status
- Download specific exports

---

### **Step 2B: RAG Query System (For Data Insight)**

```terminal
cd d:\projects\video-ai-dataset\rag_system
RUN_RAG.bat
```

**Access:** http://localhost:5001

**Features:**
- 🔍 Semantic search your videos
- 💡 Ask questions in natural language
- 📊 Get AI-ranked results
- ⏱️ Jump to exact timestamps

**Use Cases:**
- "What trading strategies were mentioned?"
- "Find technical analysis segments"
- "Show me volatility discussions"
- "List momentum trading examples"

---

## 📁 Directory Structure

```
video-ai-dataset/
│
├── 📄 PROJECTS_OVERVIEW.md (this file)
│
├── 🔄 MAIN PIPELINE
│   ├── pipeline.py ..................... Main orchestrator
│   ├── src/
│   │   ├── process_video.py ........... Frame extraction + transcription
│   │   ├── embeddings.py .............. BERT embeddings + FAISS 
│   │   └── scene_detection.py ......... Scene segmentation
│   ├── requirements.txt ................ Dependencies (14 packages)
│   └── output/ ......................... Generated datasets (13 files)
│
├── 🌐 MAIN WEB APPLICATION
│   ├── flask_app/
│   │   ├── app.py ...................... Flask server (port 5000)
│   │   ├── templates/
│   │   │   └── index.html ............. Web UI
│   │   └── static/ ..................... Assets
│   ├── RUN_APP.bat ..................... Windows launcher
│   └── run_app.py ...................... Python launcher
│
├── 🤖 RAG QUERY SYSTEM (NEW!)
│   ├── rag_engine.py ................... Semantic search engine
│   ├── app.py .......................... Flask server (port 5001)
│   ├── templates/
│   │   └── index.html ................. Chat-like UI
│   ├── config.py ....................... Configuration
│   ├── RUN_RAG.bat ..................... Windows launcher
│   ├── run_rag.py ...................... Python launcher
│   ├── README.md ....................... Quick start
│   ├── RAG_GUIDE.md .................... Complete guide
│   ├── COMPLETION_STATUS.md ........... Status & features
│   └── requirements.txt ................ Dependencies
│
├── 🛠️ SETUP & CONFIG
│   ├── SETUP.bat ....................... Auto-create environment
│   ├── CLEAN_FOR_ZIP.bat .............. Prepare for portable ZIP
│   ├── activate.bat .................... Activate venv
│   ├── venv/ ........................... Python environment
│   └── .gitignore ...................... Git config
│
├── 📚 DOCUMENTATION
│   ├── START_HERE.md ................... Overview
│   ├── GETTING_STARTED.md ............. 5-minute setup
│   ├── README.md ....................... Main guide
│   ├── USER_GUIDE.md ................... Detailed usage
│   ├── QUICKSTART.md ................... Fast reference
│   ├── PORTABLE_SETUP.md .............. Move to other PC
│   ├── PORTABLE_QUICK_REF.md .......... Portable quick tips
│   ├── FILE_BROWSER_GUIDE.md .......... File picker help
│   └── SETUP_COMPLETE.md .............. Post-setup info
│
└── 📦 UTILITIES
    ├── test_installation.py ........... Verify setup
    ├── debug_step1.py ................. Debug processing
    └── debug_step2.py ................. Debug embeddings
```

---

## 🔄 Data Flow

```
Your Video (MP4)
    │
    ├─▶ pipeline.py (Main Orchestrator)
    │   │
    │   ├─▶ [Step 1] process_video.py
    │   │   ├─▶ Extract Frames (OpenCV)
    │   │   ├─▶ Transcribe Audio (Whisper)
    │   │   └─▶ Detect Objects (YOLOv8)
    │   │
    │   ├─▶ [Step 2] embeddings.py
    │   │   ├─▶ Generate Embeddings (Sentence-BERT)
    │   │   └─▶ Create FAISS Index
    │   │
    │   ├─▶ [Step 3] scene_detection.py
    │   │   └─▶ Segment Scenes (Time-based)
    │   │
    │   └─▶ [Step 4] Exports
    │       ├─▶ export_llm_training.json
    │       ├─▶ export_vision_language.json
    │       ├─▶ export_rag.json
    │       ├─▶ dataset_with_embeddings.json
    │       └─▶ [+ 8 more files]
    │
    └─▶ output/ folder
        │
        ├─▶ Flask Main App (Port 5000)
        │   └─▶ Web UI for processing
        │
        └─▶ RAG System (Port 5001)
            ├─▶ Load embeddings
            ├─▶ Load FAISS index
            └─▶ Enable semantic search
```

---

## 🎯 Use Cases

### Use Case 1: Train Custom LLM
```
1. Run pipeline.py
2. Download export_llm_training.json
3. Fine-tune model with trading data
4. Deploy custom trading AI
```

### Use Case 2: Analyze Video Content
```
1. Run pipeline.py
2. Start main Flask app (RUN_APP.bat)
3. View all extracted data
4. Download results
```

### Use Case 3: Query Videos with AI
```
1. Run pipeline.py
2. Start RAG system (RUN_RAG.bat)
3. Ask questions in natural language
4. Get semantic results with timestamps
```

### Use Case 4: Combine All Features
```
1. Process videos → pipeline.py
2. Analyze data → main Flask app
3. Query intelligently → RAG system
4. Extract insights → Export results
```

---

## 💻 Technology Stack

| Layer | Component | Technology | Purpose |
|-------|-----------|-----------|---------|
| **Data Gen** | Video Processing | OpenCV | Extract frames |
| | Audio Transcription | Whisper | Convert speech to text |
| | Object Detection | YOLOv8 | Identify elements |
| | Embeddings | Sentence-BERT | Create vectors |
| | Vector Search | FAISS | Fast similarity search |
| | Scene Detection | NumPy | Time-based segmentation |
| **Web Layer** | Backend | Flask | REST API server |
| | Frontend | HTML5/CSS3/JS | Responsive UI |
| | File Dialogs | HTML5 File API | Native file pickers |
| **RAG Layer** | Engine | Sentence-BERT + FAISS | Semantic search |
| | Server | Flask | Query API |
| | UI | HTML5/CSS3/JS | Chat interface |

---

## 🚀 Quick Start Summary

### 1️⃣ Setup (First Time Only)
```terminal
cd d:\projects\video-ai-dataset
SETUP.bat
```

### 2️⃣ Process Videos
```terminal
python pipeline.py
```

### 3️⃣ Choose Your Interface

**Option A: Batch Processing UI**
```terminal
RUN_APP.bat
→ http://localhost:5000
```

**Option B: Query Videos with AI**
```terminal
cd rag_system
RUN_RAG.bat
→ http://localhost:5001
```

---

## 📊 Performance Expectations

| Operation | Time | Notes |
|-----------|------|-------|
| **Pipeline Run** | 10-20 min/video | Depends on length & PC speed |
| **Main App Startup** | 5 sec | Flask initialization |
| **RAG System Startup** | 2-3 sec | Model loading |
| **Video Search** | <500ms | Semantic search query |
| **Embedding Generation** | 2-3 min/video | BERT processing |

---

## 🔧 Configuration Files

### Main Pipeline
- `requirements.txt` - Python packages
- `src/config` - Processing settings

### Main App
- `flask_app/app.py` - Server config
- `flask_app/templates/index.html` - UI

### RAG System
- `rag_system/config.py` - Search settings
- `rag_system/app.py` - Server config
- `rag_system/templates/index.html` - UI

---

## 📝 Documentation Navigation

**New to the project?**
→ Start with [START_HERE.md](START_HERE.md)

**5-minute setup?**
→ [GETTING_STARTED.md](GETTING_STARTED.md)

**Video processing details?**
→ [USER_GUIDE.md](USER_GUIDE.md)

**Moving to another PC?**
→ [PORTABLE_SETUP.md](PORTABLE_SETUP.md)

**Query videos with AI?**
→ [rag_system/RAG_GUIDE.md](rag_system/RAG_GUIDE.md)

**Complete reference?**
→ [README.md](README.md)

---

## 🎓 Learning Paths

### Path 1: Data Processing Expert
```
1. Read: USER_GUIDE.md
2. Run: python pipeline.py
3. Explore: output/ files
4. Modify: step-by-step debugging
5. Master: pipeline.py architecture
```

### Path 2: Web App User
```
1. Read: QUICKSTART.md
2. Run: RUN_APP.bat
3. Process: videos via UI
4. Download: results
5. Analyze: CSV/JSON exports
```

### Path 3: AI Researcher
```
1. Read: rag_system/RAG_GUIDE.md
2. Run: rag_system/RUN_RAG.bat
3. Query: natural language
4. Integrate: LLM endpoint
5. Deploy: custom solution
```

### Path 4: Full Stack Developer
```
1. Read: README.md + Documentation
2. Run: All three components
3. Modify: Code & architecture
4. Extend: Add features
5. Deploy: Production setup
```

---

## ✅ Quality Assurance

All components have been:
- ✅ Tested and verified
- ✅ Documented thoroughly
- ✅ Made production-ready
- ✅ Optimized for performance
- ✅ Configured for portability

---

## 🎉 Summary

This is a **complete, production-ready system** for:

1. **Processing** trading videos into structured AI data
2. **Analyzing** the extracted information via web interface
3. **Querying** video content using natural language AI
4. **Exporting** in multiple formats for downstream use

All three layers work independently and together seamlessly.

---

**Next Step:** Run `SETUP.bat` to initialize your environment, then see [START_HERE.md](START_HERE.md) for the next steps!

**Questions?** Each major component has dedicated documentation in its folder.

---

Created 2024 | Ready for Production | MIT License
