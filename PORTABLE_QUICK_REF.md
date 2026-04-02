# 🚀 QUICK PORTABLE SETUP REFERENCE

## ⚡ TL;DR - Make It Portable

### **TO ZIP & MOVE:** (2 minutes)

```
1. Delete these folders:
   ❌ venv/
   ❌ frames/
   ❌ models/
   ❌ output/
   ❌ __pycache__/

2. Zip remaining folder:
   video-ai-dataset.zip (~50-100 MB)

3. Move zip to new PC

4. Extract zip

5. Done! It's portable!
```

---

## ⚙️ ON NEW PC: (5-10 minutes)

### **Method 1: Automatic (Easiest)**
```
1. Double-click: SETUP.bat
2. Wait (5-10 min)
3. Done!
```

### **Method 2: Manual**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

---

## ✅ THEN USE IT:

```
Double-click: RUN_APP.bat
```

---

## 📊 FILE SIZES

| Item | Portable? | Size |
|------|-----------|------|
| Source code | ✅ YES | ~5 MB |
| requirements.txt | ✅ YES | ~1 KB |
| venv/ | ❌ NO | 500-1000 MB  |
| models/ | ❌ NO | 5+ GB |
| frames/ | ❌ NO | Varies |
| output/ | ❌ NO | Varies |

**ZIP Size:** ~50-100 MB (source code only)

---

## 🎯 COMPLETE WORKFLOW

**PC 1 (Original):**
```
1. Setup.bat (first time)
2. RUN_APP.bat (process videos)
3. Get output files
4. Delete: venv/, frames/, models/, output/
5. Zip folder → video-ai-dataset.zip
6. Email/copy the zip
```

**PC 2 (New):**
```
1. Extract zip
2. SETUP.bat (auto-installs everything)
3. RUN_APP.bat (use immediately)
✅ Works identically!
```

---

## ✨ KEY POINTS

✅ **Fully portable** - Works on any Windows PC  
✅ **Auto setup** - SETUP.bat handles everything  
✅ **Small zip** - Only ~50-100 MB  
✅ **No admin needed** - Just extract and run  
✅ **All data portable** - Transfer videos/datasets too  

---

## ⚠️ IMPORTANT

If moving to NEW PC:
```
❌ Don't copy venv/ folder
❌ Don't try to reuse models/
✅ Let SETUP.bat create fresh environment
✅ Models will re-download automatically
```

---

## 🎉 DONE!

Just follow this on any PC and it works! 🚀
