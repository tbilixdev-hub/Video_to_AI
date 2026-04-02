"""
Main video processing pipeline for AI dataset generation
Extracts audio, frames, transcripts, and object detections
"""

import cv2
import os
import json
import whisper
from ultralytics import YOLO
import numpy as np
from pathlib import Path
from tqdm import tqdm
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VideoProcessor:
    def __init__(self, video_path, output_dir="output", frames_dir="frames"):
        """
        Initialize video processor
        
        Args:
            video_path: Path to input video
            output_dir: Directory for output files
            frames_dir: Directory to save extracted frames
        """
        self.video_path = video_path
        self.output_dir = output_dir
        self.frames_dir = frames_dir
        
        # Create directories if they don't exist
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(frames_dir, exist_ok=True)
        
        # Load AI models
        logger.info("Loading AI models...")
        self.whisper_model = whisper.load_model("base")
        self.yolo_model = YOLO("yolov8n.pt")
        
        logger.info("Models loaded successfully")
        
    def extract_frames(self, frame_rate=2):
        """
        Extract frames from video
        
        Args:
            frame_rate: Extract every Nth frame (default: every 2nd frame)
            
        Returns:
            List of frame file paths and their timestamps
        """
        logger.info(f"Extracting frames from {self.video_path}...")
        
        cap = cv2.VideoCapture(self.video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not fps or fps <= 0:
            logger.warning("FPS not detected from video; defaulting to 30 FPS to avoid division by zero")
            fps = 30.0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps
        
        logger.info(f"Video: {frame_count} frames, {fps} FPS, {duration:.1f} seconds")
        
        # Check if frames already exist
        existing_frames = len([f for f in os.listdir(self.frames_dir) if f.startswith("frame_") and f.endswith(".jpg")])
        expected_frames = (frame_count + frame_rate - 1) // frame_rate
        
        if existing_frames == expected_frames:
            logger.info(f"Frames already extracted ({existing_frames}). Loading from disk...")
            frames_data = []
            for i in range(existing_frames):
                frame_filename = f"frame_{i:04d}.jpg"
                frame_path = os.path.join(self.frames_dir, frame_filename)
                timestamp = (i * frame_rate) / fps
                frames_data.append({
                    "frame_id": i,
                    "timestamp": timestamp,
                    "filename": frame_filename,
                    "path": frame_path
                })
            logger.info(f"Loaded {existing_frames} frames")
            cap.release()
            return frames_data
        
        frames_data = []
        extracted_count = 0
        
        frame_idx = 0
        pbar = tqdm(total=frame_count, desc="Extracting frames")
        while True:
            success, frame = cap.read()
            
            if not success:
                break
            
            # Extract frame at specified rate
            if frame_idx % frame_rate == 0:
                timestamp = frame_idx / fps
                frame_filename = f"frame_{extracted_count:04d}.jpg"
                frame_path = os.path.join(self.frames_dir, frame_filename)
                
                cv2.imwrite(frame_path, frame)
                frames_data.append({
                    "frame_id": extracted_count,
                    "timestamp": timestamp,
                    "filename": frame_filename,
                    "path": frame_path
                })
                extracted_count += 1
            
            frame_idx += 1
            pbar.update(1)
        
        pbar.close()
        cap.release()
        logger.info(f"Extracted {extracted_count} frames")
        
        return frames_data
    
    def extract_frames_smart(self, sensitivity=30):
        """
        Extract frames using scene detection (only when visual content changes)
        
        Args:
            sensitivity: Change threshold (lower=more sensitive, higher=fewer frames)
                - 10-20: Very sensitive, catches small movements
                - 30: Good default, catches slide/chart changes
                - 50+: Only major scene changes
            
        Returns:
            List of frame file paths and their timestamps
        """
        logger.info(f"Extracting frames with scene detection (sensitivity={sensitivity})...")
        
        cap = cv2.VideoCapture(self.video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not fps or fps <= 0:
            logger.warning("FPS not detected from video; defaulting to 30 FPS to avoid division by zero")
            fps = 30.0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps
        
        logger.info(f"Video: {frame_count} frames, {fps} FPS, {duration:.1f} seconds")
        
        # Check if frames already exist
        existing_frames = len([f for f in os.listdir(self.frames_dir) if f.startswith("frame_") and f.endswith(".jpg")])
        
        if existing_frames > 0:
            logger.info(f"Frames already extracted ({existing_frames}). Loading from disk...")
            frames_data = []
            for i in range(existing_frames):
                frame_filename = f"frame_{i:04d}.jpg"
                frame_path = os.path.join(self.frames_dir, frame_filename)
                if os.path.exists(frame_path):
                    # Get timestamp from frame metadata if available
                    # For now, estimate based on frame number and fps
                    frames_data.append({
                        "frame_id": i,
                        "timestamp": i / fps if fps > 0 else 0,
                        "filename": frame_filename,
                        "path": frame_path
                    })
            logger.info(f"Loaded {len(frames_data)} frames")
            cap.release()
            return frames_data
        
        frames_data = []
        extracted_count = 0
        prev_gray = None
        frame_idx = 0
        frames_since_last_save = 0

        # Fallback: always capture at least every ~2 seconds so "smart" mode never returns only 1 frame
        max_gap_frames = max(int(fps * 2) if fps and fps > 0 else 60, 30)
        
        pbar = tqdm(total=frame_count, desc="Extracting key frames")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frames_since_last_save += 1
            
            # Convert to grayscale for comparison
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Always save the first frame
            should_save = False
            if prev_gray is None:
                should_save = True
                reason = "first frame"
            else:
                # Compare with previous frame
                diff = cv2.absdiff(gray, prev_gray)
                change_score = float(diff.mean())
                
                if change_score > sensitivity:
                    should_save = True
                    reason = f"change score {change_score:.2f}"
                elif frames_since_last_save >= max_gap_frames:
                    should_save = True
                    reason = f"fallback every {max_gap_frames} frames"
            
            if should_save:
                timestamp = frame_idx / fps if fps > 0 else 0
                frame_filename = f"frame_{extracted_count:04d}.jpg"
                frame_path = os.path.join(self.frames_dir, frame_filename)
                
                cv2.imwrite(frame_path, frame)
                frames_data.append({
                    "frame_id": extracted_count,
                    "timestamp": timestamp,
                    "filename": frame_filename,
                    "path": frame_path
                })
                extracted_count += 1
                frames_since_last_save = 0
                logger.info(f"Saved: {frame_filename} ({reason})")
            
            prev_gray = gray
            frame_idx += 1
            pbar.update(1)
        
        pbar.close()
        cap.release()
        logger.info(f"Extracted {extracted_count} key frames using scene detection")
        
        return frames_data
    
    def transcribe_audio(self):
        """
        Transcribe audio from video using Whisper
        
        Returns:
            Transcription result with timestamps
        """
        logger.info("Transcribing audio...")
        
        result = self.whisper_model.transcribe(
            self.video_path,
            language="en",
            verbose=False
        )
        
        logger.info(f"Transcription complete")
        
        return result
    
    def detect_objects_in_frames(self, frames_data):
        """
        Run object detection on extracted frames
        
        Args:
            frames_data: List of frame data with paths
            
        Returns:
            Enhanced frames_data with detection results
        """
        logger.info("Running object detection on frames...")
        
        for frame_data in tqdm(frames_data, desc="Detecting objects"):
            frame_path = frame_data["path"]
            
            # Run YOLO detection
            results = self.yolo_model(frame_path, verbose=False)
            
            detected_objects = []
            if results[0].boxes is not None:
                for box in results[0].boxes:
                    class_id = int(box.cls)
                    confidence = float(box.conf)
                    class_name = results[0].names[class_id]
                    
                    detected_objects.append({
                        "class": class_name,
                        "confidence": confidence,
                        "bbox": box.xyxy[0].tolist()
                    })
            
            frame_data["detected_objects"] = detected_objects
        
        logger.info("Object detection complete")
        return frames_data
    
    def process_transcript_segments(self, transcript):
        """
        Extract temporal segments from transcript
        
        Args:
            transcript: Whisper transcription result
            
        Returns:
            List of transcript segments with timing
        """
        logger.info("Processing transcript segments...")
        
        segments = []
        for segment in transcript.get("segments", []):
            segments.append({
                "id": segment.get("id", 0),
                "start": segment.get("start", 0),
                "end": segment.get("end", 0),
                "text": segment.get("text", ""),
                "confidence": segment.get("confidence", 0)
            })
        
        return segments
    
    def save_results(self, frames_data, transcript, segments):
        """
        Save all processing results to output directory
        
        Args:
            frames_data: Extracted frames with detections
            transcript: Full transcription result
            segments: Transcript segments
        """
        logger.info("Saving results...")
        
        # Save transcript
        transcript_path = os.path.join(self.output_dir, "transcript.json")
        with open(transcript_path, "w") as f:
            json.dump(transcript, f, indent=2)
        logger.info(f"Transcript saved: {transcript_path}")
        
        # Save segments
        segments_path = os.path.join(self.output_dir, "segments.json")
        with open(segments_path, "w") as f:
            json.dump(segments, f, indent=2)
        logger.info(f"Segments saved: {segments_path}")
        
        # Save frames metadata
        frames_metadata_path = os.path.join(self.output_dir, "frames_metadata.json")
        with open(frames_metadata_path, "w") as f:
            json.dump(frames_data, f, indent=2)
        logger.info(f"Frames metadata saved: {frames_metadata_path}")
        
        # Create combined dataset
        dataset = {
            "video_info": {
                "path": self.video_path,
                "frame_count": len(frames_data),
                "full_transcript": transcript.get("text", "")
            },
            "frames": frames_data,
            "segments": segments
        }
        
        dataset_path = os.path.join(self.output_dir, "dataset.json")
        with open(dataset_path, "w") as f:
            json.dump(dataset, f, indent=2)
        logger.info(f"Complete dataset saved: {dataset_path}")
    
    def process(self, frame_rate=2):
        """
        Run complete video processing pipeline
        
        Args:
            frame_rate: Frame extraction rate (default: every 2nd frame)
        """
        logger.info("=" * 60)
        logger.info("Starting video processing pipeline")
        logger.info("=" * 60)
        
        try:
            # Step 1: Extract frames
            frames_data = self.extract_frames(frame_rate=frame_rate)
            
            # Step 2: Transcribe audio
            transcript = self.transcribe_audio()
            
            # Step 3: Process segments
            segments = self.process_transcript_segments(transcript)
            
            # Step 4: Detect objects in frames
            frames_data = self.detect_objects_in_frames(frames_data)
            
            # Step 5: Save all results
            self.save_results(frames_data, transcript, segments)
            
            logger.info("=" * 60)
            logger.info("Pipeline completed successfully!")
            logger.info("=" * 60)
            
            return True
            
        except Exception as e:
            logger.error(f"Error during processing: {str(e)}")
            raise
    
    def process_smart(self, sensitivity=30):
        """
        Run complete video processing pipeline with smart scene detection
        
        Args:
            sensitivity: Scene detection sensitivity (default: 30)
                - Lower values: more sensitive, catches small changes
                - Higher values: less sensitive, only major changes
        """
        logger.info("=" * 60)
        logger.info("Starting video processing pipeline (SMART SCENE DETECTION)")
        logger.info("=" * 60)
        
        try:
            # Step 1: Extract frames using scene detection
            frames_data = self.extract_frames_smart(sensitivity=sensitivity)
            
            # Step 2: Transcribe audio
            transcript = self.transcribe_audio()
            
            # Step 3: Process segments
            segments = self.process_transcript_segments(transcript)
            
            # Step 4: Detect objects in frames
            frames_data = self.detect_objects_in_frames(frames_data)
            
            # Step 5: Save all results
            self.save_results(frames_data, transcript, segments)
            
            logger.info("=" * 60)
            logger.info("Pipeline completed successfully!")
            logger.info("=" * 60)
            
            return True
            
        except Exception as e:
            logger.error(f"Error during processing: {str(e)}")
            raise


def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python process_video.py <video_path> [output_dir] [frames_dir]")
        print("Example: python process_video.py ../data/video.mp4")
        sys.exit(1)
    
    video_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "output"
    frames_dir = sys.argv[3] if len(sys.argv) > 3 else "frames"
    
    # Validate video file exists
    if not os.path.exists(video_path):
        print(f"Error: Video file not found: {video_path}")
        sys.exit(1)
    
    # Create processor and run
    processor = VideoProcessor(video_path, output_dir, frames_dir)
    processor.process(frame_rate=2)


if __name__ == "__main__":
    main()
