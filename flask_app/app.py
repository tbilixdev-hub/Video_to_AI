"""
Video AI Dataset Generator - Flask Web Application
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import sys
import json
import threading
from pathlib import Path
from datetime import datetime
import logging
import tempfile
import shutil
import math

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.process_video import VideoProcessor
from src.embeddings import EmbeddingsGenerator, SearchIndex
from src.scene_detection import SceneDetector

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5000 * 1024 * 1024  # 5GB max file upload

# Global state for progress tracking
pipeline_state = {
    'status': 'idle',  # idle, running, completed, error
    'current_step': 0,
    'total_steps': 4,
    'message': '',
    'progress': 0,
    'error': None,
    'output_files': [],
    'video_path': None,
    'output_dir': None
}

def reset_state():
    """Reset pipeline state"""
    global pipeline_state
    pipeline_state = {
        'status': 'idle',
        'current_step': 0,
        'total_steps': 4,
        'message': '',
        'progress': 0,
        'error': None,
        'output_files': [],
        'video_path': None,
        'output_dir': None
    }

def update_progress(step, message, progress_pct):
    """Update pipeline progress"""
    global pipeline_state
    pipeline_state['current_step'] = step
    pipeline_state['message'] = message
    pipeline_state['progress'] = progress_pct
    logger.info(f"[Step {step}] {message} ({progress_pct}%)")

def run_pipeline(video_path, output_dir, output_name, extraction_method="fixed", extraction_param=2, cleanup_temp=False):
    """Run the complete pipeline
    
    Args:
        video_path: Path to input video
        output_dir: Output directory
        output_name: Name for output folder
        extraction_method: "fixed" (every Nth frame) or "smart" (scene detection)
        extraction_param: frame_rate for "fixed" method, sensitivity for "smart" method
        cleanup_temp: Whether to delete video_path after completion (for uploaded files)
    """
    global pipeline_state
    
    try:
        pipeline_state['status'] = 'running'
        pipeline_state['video_path'] = video_path
        pipeline_state['output_dir'] = output_dir
        pipeline_state['error'] = None
        
        # Create output directory
        output_full_path = os.path.join(output_dir, output_name)
        os.makedirs(output_full_path, exist_ok=True)
        
        # ===== STEP 1: VIDEO EXTRACTION =====
        if extraction_method == "smart":
            update_progress(1, f"Extracting key frames with scene detection (sensitivity={extraction_param})...", 5)
            processor = VideoProcessor(video_path, output_full_path, os.path.join(output_full_path, "frames"))
            processor.process_smart(sensitivity=extraction_param)
        else:
            update_progress(1, f"Extracting frames at {extraction_param}x rate, transcribing audio, detecting objects...", 5)
            processor = VideoProcessor(video_path, output_full_path, os.path.join(output_full_path, "frames"))
            processor.process(frame_rate=extraction_param)
        update_progress(1, "Step 1 completed!", 30)
        
        # ===== STEP 2: EMBEDDINGS & SEARCH =====
        update_progress(2, "Generating embeddings and building search index...", 35)
        dataset_path = os.path.join(output_full_path, "dataset.json")
        
        if os.path.exists(dataset_path):
            embeddings_gen = EmbeddingsGenerator()
            embeddings, enriched_dataset = embeddings_gen.enrich_dataset_with_embeddings(dataset_path)
            
            # Save enriched dataset
            enriched_path = os.path.join(output_full_path, "dataset_with_embeddings.json")
            with open(enriched_path, "w") as f:
                json.dump(enriched_dataset, f, indent=2)
            
            # Save embeddings numpy array
            import numpy as np
            np.save(os.path.join(output_full_path, "dataset_with_embeddings_embeddings.npy"), embeddings)
            
            # Build search index
            segments = enriched_dataset.get("segments", [])
            if segments and embeddings is not None:
                search_index = SearchIndex()
                search_index.build_index(embeddings, segments)
                search_index.save_index(os.path.join(output_full_path, "search_index.index"))
                
                # Save segments for search
                with open(os.path.join(output_full_path, "search_index_segments.json"), "w") as f:
                    json.dump(segments, f, indent=2)
        
        update_progress(2, "Step 2 completed!", 60)
        
        # ===== STEP 3: SCENE DETECTION =====
        update_progress(3, "Detecting scenes and segmenting video...", 65)
        scene_detector = SceneDetector()
        scenes = scene_detector.detect_scenes(video_path)
        update_progress(3, "Step 3 completed!", 80)
        
        # ===== STEP 4: EXPORT DATASETS =====
        update_progress(4, "Exporting datasets in multiple formats (LLM, Vision-Language, RAG)...", 85)
        
        # Load enriched dataset
        with open(enriched_path) as f:
            enriched_data = json.load(f)
        
        # Export formats
        export_summary = {
            "video": os.path.basename(video_path),
            "output_folder": output_full_path,
            "generated_at": datetime.now().isoformat(),
            "total_frames": len(enriched_data.get('frames', [])),
            "total_segments": len(enriched_data.get('segments', [])),
            "exports": {
                "llm_training": f"{output_name}/export_llm_training.json",
                "vision_language": f"{output_name}/export_vision_language.json",
                "rag": f"{output_name}/export_rag.json"
            }
        }
        
        # LLM Training Format
        llm_export = []
        for segment in enriched_data.get('segments', []):
            llm_export.append({
                "instruction": "Based on the video content, provide trading insights",
                "context": segment.get('text', ''),
                "response": segment.get('text', ''),
                "timestamp": segment.get('start_time', 0)
            })
        
        with open(os.path.join(output_full_path, "export_llm_training.json"), "w") as f:
            json.dump(llm_export, f, indent=2)
        
        # Vision-Language Format
        vision_export = []
        for frame in enriched_data.get('frames', [])[:100]:  # Limit to 100 frames for size
            detected_objs = [obj['class'] for obj in frame.get('detected_objects', [])]
            caption = f"Objects: {', '.join(detected_objs)}" if detected_objs else "Video frame"
            vision_export.append({
                "image_frame": frame.get('filename', ''),
                "caption": caption,
                "timestamp": frame.get('timestamp', 0),
                "detected_objects": detected_objs
            })
        
        with open(os.path.join(output_full_path, "export_vision_language.json"), "w") as f:
            json.dump(vision_export, f, indent=2)
        
        # RAG Format
        rag_export = []
        for segment in enriched_data.get('segments', []):
            rag_export.append({
                "text": segment.get('text', ''),
                "timestamp": segment.get('start_time', 0),
                "type": "segment",
                "metadata": {
                    "duration": segment.get('duration', 0),
                    "speaker_confidence": segment.get('confidence', 0)
                }
            })
        
        with open(os.path.join(output_full_path, "export_rag.json"), "w") as f:
            json.dump(rag_export, f, indent=2)
        
        # Save export summary
        with open(os.path.join(output_full_path, "EXPORT_SUMMARY.json"), "w") as f:
            json.dump(export_summary, f, indent=2)

        # Create GPT/Claude-ready context export (text + nearest frame objects)
        try:
            _generate_llm_context_export(output_full_path)
        except Exception as e:
            logger.warning(f"Could not create export_gpt_claude_context.jsonl: {e}")
        
        update_progress(4, "Step 4 completed!", 100)
        
        # Collect output files
        pipeline_state['output_files'] = [
            f for f in os.listdir(output_full_path) 
            if f.endswith(('.json', '.npy', '.index'))
        ]
        
        pipeline_state['status'] = 'completed'
        pipeline_state['message'] = '✓ Pipeline completed successfully!'
        logger.info(f"Pipeline completed! Output: {output_full_path}")
        
        # Clean up temp file if needed
        if cleanup_temp and os.path.exists(video_path):
            try:
                os.remove(video_path)
                logger.info(f"Cleaned up temp file: {video_path}")
            except Exception as e:
                logger.warning(f"Could not delete temp file: {str(e)}")
        
    except Exception as e:
        pipeline_state['status'] = 'error'
        pipeline_state['error'] = str(e)
        logger.error(f"Pipeline error: {str(e)}", exc_info=True)
        
        # Clean up temp file if needed
        if cleanup_temp and os.path.exists(video_path):
            try:
                os.remove(video_path)
            except:
                pass


def _generate_llm_context_export(output_dir: str):
    """Build a JSONL with transcript snippets + nearest frame objects for GPT/Claude uploads."""
    dataset_path = os.path.join(output_dir, "dataset_with_embeddings.json")
    frames_path = os.path.join(output_dir, "frames_metadata.json")
    out_path = os.path.join(output_dir, "export_gpt_claude_context.jsonl")

    if not os.path.exists(dataset_path):
        logger.warning(f"Context export skipped: missing {dataset_path}")
        return

    with open(dataset_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    segments = data.get("segments", [])

    frames = []
    if os.path.exists(frames_path):
        with open(frames_path, "r", encoding="utf-8") as f:
            frames = json.load(f)
    frames_sorted = sorted(frames, key=lambda fr: fr.get("timestamp", 0))

    def nearest_frame(ts):
        best = None
        bestdt = math.inf
        for fr in frames_sorted:
            dt = abs(fr.get("timestamp", 0) - ts)
            if dt < bestdt:
                best = fr
                bestdt = dt
            elif fr.get("timestamp", 0) > ts and dt > bestdt:
                break
        return best, bestdt

    with open(out_path, "w", encoding="utf-8") as wf:
        for seg in segments:
            start = seg.get("start", seg.get("start_time", 0))
            end = seg.get("end", seg.get("end_time", start))
            txt = (seg.get("text") or "").strip()

            frame_caption = ""
            if frames_sorted:
                fr, dt = nearest_frame(start)
                if fr:
                    objs = [
                        o.get("class", "")
                        for o in fr.get("detected_objects", [])
                        if isinstance(o, dict) and o.get("class")
                    ]
                    obj_txt = ", ".join(sorted(set(objs))) if objs else "(no objects detected)"
                    frame_caption = (
                        f"Nearest frame @ {fr.get('timestamp', 0):.2f}s (Δt={dt:.2f}s): objects: {obj_txt}"
                    )

            context = txt if not frame_caption else f"Transcript ({start:.2f}-{end:.2f}s): {txt}\n{frame_caption}"
            record = {
                "timestamp_start": start,
                "timestamp_end": end,
                "context": context,
            }
            wf.write(json.dumps(record, ensure_ascii=False) + "\n")

    logger.info(f"✓ export_gpt_claude_context.jsonl written to {out_path}")

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/videos', methods=['GET'])
def get_videos():
    """Get list of available videos"""
    import glob
    video_extensions = ['*.mp4', '*.avi', '*.mov', '*.mkv', '*.flv', '*.wmv']
    videos = []
    
    # Search in common locations
    search_paths = [
        os.path.expanduser('~/Videos'),
        os.path.expanduser('~/Desktop'),
        'D:\\ITPM',  # Your current location
        os.getcwd()
    ]
    
    for search_path in search_paths:
        if os.path.exists(search_path):
            for ext in video_extensions:
                videos.extend(glob.glob(os.path.join(search_path, ext)))
    
    # Remove duplicates and format
    videos = list(set(videos))
    video_list = [
        {
            'path': v,
            'name': os.path.basename(v),
            'size': f"{os.path.getsize(v) / (1024**3):.2f} GB"
        }
        for v in videos if os.path.exists(v)
    ]
    
    return jsonify(video_list)

@app.route('/api/folders', methods=['GET'])
def get_folders():
    """Get list of folders for output"""
    folders = []
    
    # Common output locations
    common_paths = [
        os.path.expanduser('~/Documents'),
        os.path.expanduser('~/Videos'),
        os.path.expanduser('~/Desktop'),
        'D:\\projects\\video-ai-dataset\\output',
        os.getcwd()
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            folders.append({
                'path': path,
                'name': os.path.basename(path) or path,
                'exists': True
            })
    
    return jsonify(folders)

@app.route('/api/submit-upload', methods=['POST'])
def submit_upload():
    """Submit pipeline job with file upload"""
    
    # Check if video file is provided
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400
    
    video_file = request.files['video']
    output_dir = request.form.get('output_dir', '').strip()
    output_name = request.form.get('output_name', 'video_dataset')
    extraction_method = request.form.get('extraction_method', 'fixed')
    extraction_param = int(request.form.get('extraction_param', 2))
    
    # Validate inputs
    if not video_file or video_file.filename == '':
        return jsonify({'error': 'Please select a video file'}), 400
    
    if not output_dir:
        return jsonify({'error': 'Please enter an output folder path'}), 400
    
    if not os.path.exists(output_dir):
        return jsonify({'error': f'Output folder not found:\n{output_dir}\n\nPlease create the folder first or check the path.'}), 400
    
    # Check file extension
    allowed_extensions = ('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv')
    if not video_file.filename.lower().endswith(allowed_extensions):
        return jsonify({'error': f'Invalid video format.\nSupported: MP4, AVI, MOV, MKV, FLV, WMV'}), 400
    
    try:
        # Save uploaded file to temp location
        temp_dir = tempfile.gettempdir()
        temp_video_path = os.path.join(temp_dir, video_file.filename)
        video_file.save(temp_video_path)
        
        if not os.path.exists(temp_video_path):
            return jsonify({'error': 'Failed to upload video file'}), 500
        
        reset_state()
        
        # Run pipeline in background thread with temp file path
        thread = threading.Thread(
            target=run_pipeline,
            args=(temp_video_path, output_dir, output_name, extraction_method, extraction_param, True)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({'status': 'started'})
        
    except Exception as e:
        return jsonify({'error': f'Upload error: {str(e)}'}), 500

@app.route('/api/submit', methods=['POST'])
def submit_job():
    """Submit pipeline job"""
    data = request.json
    video_path = data.get('video_path', '').strip()
    output_dir = data.get('output_dir', '').strip()
    output_name = data.get('output_name', 'video_dataset')
    extraction_method = data.get('extraction_method', 'fixed')  # 'fixed' or 'smart'
    extraction_param = data.get('extraction_param', 2)  # frame_rate or sensitivity
    
    # Validate video path
    if not video_path:
        return jsonify({'error': 'Please enter a video file path'}), 400
    
    if not os.path.exists(video_path):
        return jsonify({'error': f'Video file not found:\n{video_path}\n\nPlease check the path and try again. Make sure the file actually exists.'}), 400
    
    if not video_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv')):
        return jsonify({'error': f'Invalid video format.\nSupported: MP4, AVI, MOV, MKV, FLV, WMV'}), 400
    
    # Validate output directory
    if not output_dir:
        return jsonify({'error': 'Please enter an output folder path'}), 400
    
    if not os.path.exists(output_dir):
        return jsonify({'error': f'Output folder not found:\n{output_dir}\n\nPlease create the folder first or check the path.'}), 400
    
    reset_state()
    
    # Run pipeline in background thread
    thread = threading.Thread(
        target=run_pipeline,
        args=(video_path, output_dir, output_name, extraction_method, extraction_param)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'status': 'started'})

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get pipeline status"""
    return jsonify(pipeline_state)

@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    """Download output file"""
    if pipeline_state['output_dir'] is None:
        return jsonify({'error': 'No files available'}), 404
    
    file_path = os.path.join(pipeline_state['output_dir'], filename)
    
    if not os.path.exists(file_path):
        return jsonify({'error': 'File not found'}), 404
    
    return send_file(
        file_path,
        as_attachment=True,
        download_name=filename
    )

if __name__ == '__main__':
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║        VIDEO AI DATASET GENERATOR - WEB APP                ║
    ║                                                            ║
    ║   Starting server at http://127.0.0.1:5000                ║
    ║                                                            ║
    ║   Open your browser and navigate to the URL above         ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    app.run(debug=True, host='127.0.0.1', port=5000)
