#!/usr/bin/env python
"""
Quick test to verify installation and basic functionality
"""

import sys
import os

print("=" * 60)
print("VIDEO AI DATASET PIPELINE - INSTALLATION TEST")
print("=" * 60)

print("\n1. Checking Python version...")
python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
print(f"   ✓ Python {python_version}")

print("\n2. Checking required packages...")

packages = [
    ("torch", "PyTorch"),
    ("cv2", "OpenCV"),
    ("whisper", "Whisper"),
    ("ultralytics", "YOLOv8"),
    ("sentence_transformers", "Sentence-BERT"),
    ("sklearn", "Scikit-learn"),
    ("faiss", "FAISS"),
    ("scenedetect", "PySceneDetect"),
    ("tqdm", "Progress bars"),
]

all_installed = True
for module_name, display_name in packages:
    try:
        __import__(module_name)
        print(f"   ✓ {display_name}")
    except ImportError:
        print(f"   ✗ {display_name} - NOT INSTALLED")
        all_installed = False

if not all_installed:
    print("\n⚠️  Some packages are missing!")
    print("Run this to install missing packages:")
    print("   pip install -r requirements.txt")
    sys.exit(1)

print("\n3. Checking source modules...")

src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

try:
    from process_video import VideoProcessor
    print("   ✓ Video processing module")
except Exception as e:
    print(f"   ✗ Video processing module: {e}")
    all_installed = False

try:
    from embeddings import EmbeddingsGenerator
    print("   ✓ Embeddings module")
except Exception as e:
    print(f"   ✗ Embeddings module: {e}")
    all_installed = False

try:
    from scene_detection import SceneDetector
    print("   ✓ Scene detection module")
except Exception as e:
    print(f"   ✗ Scene detection module: {e}")
    all_installed = False

print("\n4. Checking directories...")

dirs_to_check = [
    ("output", "Output directory"),
    ("frames", "Frames directory"),
    ("data", "Data directory"),
    ("src", "Source modules"),
]

for dir_name, display_name in dirs_to_check:
    dir_path = os.path.join(os.path.dirname(__file__), dir_name)
    if os.path.exists(dir_path):
        print(f"   ✓ {display_name}")
    else:
        print(f"   ✗ {display_name} - NOT FOUND")

print("\n" + "=" * 60)

if all_installed:
    print("\n✓ INSTALLATION COMPLETE!")
    print("\nYou're ready to use the pipeline.")
    print("\nQuick start:")
    print("  python pipeline.py <video_file>")
    print("\nExample:")
    print("  python pipeline.py D:\\ITPM\\video.mp4")
    print("\nFor help:")
    print("  python pipeline.py --help")
    print("\n" + "=" * 60)
else:
    print("\n✗ INSTALLATION INCOMPLETE")
    print("Please install missing packages before proceeding.")
    sys.exit(1)
