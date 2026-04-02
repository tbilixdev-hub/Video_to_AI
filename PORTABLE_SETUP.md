# 📦 How to Move Project to Another PC

## ✅ YES, It's Portable!

You can **zip and move** this project to any other Windows PC. Here's how:

---

## 🚀 Step-by-Step Guide

### **Step 1: Clean Before Zipping**

Before zipping, delete these folders (they're machine-specific or regenerated):

```
Delete these folders:
❌ venv/              (virtual environment)
❌ __pycache__/       (Python cache)
❌ frames/            (extracted frames)
❌ models/            (AI models - can be 5GB+!)
❌ output/            (old results)

Keep everything else:
✅ src/
✅ flask_app/
✅ All Python files (.py)
✅ All config files (.txt, .md, .bat, .json)
✅ requirements.txt
```

**Or use the included `.gitignore` - it automatically excludes these**

### **Step 2: Zip the Folder**

```
1. Right-click: video-ai-dataset folder
2. Send to → Compressed (zipped) folder
3. Name: video-ai-dataset.zip
```

**ZIP FILE SIZE:** ~50-100 MB (much smaller without venv/models)

### **Step 3: Move to New PC**

```
1. Copy video-ai-dataset.zip to new PC
2. Extract it
3. Done!
```

---

## ⚙️ Step 4: Setup on New PC

### **Option A: Automatic Setup (Easiest)**

```
1. Open extracted folder
2. Double-click: SETUP.bat
3. Wait 5-10 minutes
4. Done!
```

This automatically:
- ✅ Checks Python installation
- ✅ Creates virtual environment
- ✅ Installs all dependencies
- ✅ Downloads AI models
- ✅ Verifies everything works

### **Option B: Manual Setup**

```bash
cd video-ai-dataset

# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python run_app.py
```

---

## ✅ Verify It Works

After setup, test with:

```bash
# Activate environment
venv\Scripts\activate

# Test imports
python -c "import flask; import torch; print('✅ All good!')"

# Or just run the app
RUN_APP.bat
```

---

## 📋 What Gets Downloaded (First Time)

On first run, the app downloads AI models (~3-5 GB):

| Model | Size | Downloaded On |
|-------|------|----------------|
| Whisper | ~1.4 GB | First transcription |
| YOLOv8 | ~0.1 GB | First object detection |
| BERT | ~0.4 GB | First embedding generation |

**After first run:** These are cached locally, no re-download needed

---

## 🎯 Complete Portable Workflow

```
Original PC:
1. Create video datasets (RUN_APP.bat)
2. Zip the project folder
   (excluding: venv/, frames/, models/, output/)

New PC:
1. Extract zip
2. Run SETUP.bat (4-5 minutes)
3. Run RUN_APP.bat
4. Process more videos!
```

---

## ✨ Requirements on Any PC

- ✅ Windows 10/11
- ✅ Python 3.8+ (from python.org)
- ✅ 20 GB disk space
- ✅ 8 GB RAM minimum

**That's it!** The project handles everything else.

---

## 🐛 Troubleshooting

### **Issue: "Python not found"**

```
Solution: Install Python 3.8+
1. Go to https://www.python.org
2. Download Python 3.10 or 3.11
3. Run installer
4. ✅ Check "Add Python to PATH"
5. Click Install
```

### **Issue: Setup takes too long**

```
This is normal on first run!
- First download: Whisper (1.4 GB), BERT (0.4 GB), etc.
- Can take 10-30 minutes depending on internet
- After this, always fast
```

### **Issue: "venv not working"**

```
Solution: Delete venv folder and recreate:
1. Delete: venv/ folder
2. Run: SETUP.bat again
```

### **Issue: Models not downloading**

```
Solution: Check internet connection
1. Test: ping google.com
2. If fails: Check your firewall/proxy
3. Models will auto-retry on next use
```

---

## 📚 Folder Structure (Portable)

```
video-ai-dataset/              ← This whole folder is portable!
├── src/                        ✅ Portable
│   ├── process_video.py
│   ├── embeddings.py
│   ├── scene_detection.py
│   └── __init__.py
├── flask_app/                  ✅ Portable
│   ├── app.py
│   └── templates/index.html
├── requirements.txt            ✅ Portable
├── SETUP.bat                   ✅ Portable (Run this first!)
├── RUN_APP.bat                 ✅ Portable
├── run_app.py                  ✅ Portable
├── README.md                   ✅ Portable
├── USER_GUIDE.md               ✅ Portable
│
├── venv/                       ❌ NOT portable (auto-created)
├── frames/                     ❌ NOT portable (auto-created)
├── models/                     ❌ NOT portable (auto-downloaded)
└── output/                     ❌ NOT portable (user-created)
```

---

## 🎉 You're Done!

The project is **fully portable**. Just:

1. **Zip it** (excluding non-portable folders)
2. **Move it** to any PC
3. **Run SETUP.bat** on new PC
4. **Use RUN_APP.bat** to start

That's it! The app will work identically on any Windows PC. 🚀

---

## 💾 Recommended Setup

**Best Practice for Teams/Multiple Machines:**

```
Setup on PC 1:
1. Run everything
2. Test it works
3. Zip folder (exclude venv, frames, models, output)
4. Send zip to colleagues

Setup on PC 2, 3, 4, etc:
1. Extract zip
2. Run SETUP.bat
3. Done! Works exactly like PC 1
```

---

## 🚀 Ready?

```bash
# On new PC:
1. Extract the zip
2. Double-click: SETUP.bat
3. Wait for completion
4. Double-click: RUN_APP.bat
5. Enjoy!
```
