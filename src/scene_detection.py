"""
Scene detection module for logical video segmentation
"""

import json
import os
import logging

logger = logging.getLogger(__name__)


class SceneDetector:
    """Detect scene boundaries in videos"""
    
    def __init__(self, threshold=27.0):
        """
        Initialize scene detector
        
        Args:
            threshold: Sensitivity threshold (default: 27.0)
        """
        self.threshold = threshold
    
    def detect_scenes(self, video_path):
        """
        Detect scene boundaries using time-based segmentation
        
        Args:
            video_path: Path to video file
            
        Returns:
            List of scenes with start/end times
        """
        logger.info(f"Detecting scenes in {video_path}...")
        
        # Use fallback scene detection (time-based segmentation)
        return self._fallback_scene_detection(video_path)
    
    def _fallback_scene_detection(self, video_path, segment_duration=10):
        """
        Fallback scene detection - divide video into fixed segments
        
        Args:
            video_path: Path to video file
            segment_duration: Duration of each segment in seconds
            
        Returns:
            List of scenes
        """
        import cv2
        
        logger.info(f"Using fallback scene detection (segment_duration={segment_duration}s)")
        
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not fps or fps <= 0:
            logger.warning("FPS not detected from video; defaulting to 30 FPS to avoid division by zero")
            fps = 30.0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        total_duration = frame_count / fps
        
        cap.release()
        
        scenes = []
        scene_id = 0
        current_time = 0
        
        while current_time < total_duration:
            end_time = min(current_time + segment_duration, total_duration)
            scenes.append({
                "scene_id": scene_id,
                "start_time": current_time,
                "end_time": end_time,
                "duration": end_time - current_time
            })
            current_time = end_time
            scene_id += 1
        
        logger.info(f"Created {len(scenes)} scenes from fallback detection")
        return scenes
    
    def match_segments_to_scenes(self, segments, scenes):
        """
        Match transcript segments to detected scenes
        
        Args:
            segments: List of transcript segments with timestamps
            scenes: List of detected scenes
            
        Returns:
            Segments with scene assignments
        """
        logger.info("Matching segments to scenes...")
        
        for segment in segments:
            start_time = segment.get("start", 0)
            
            for scene in scenes:
                if scene["start_time"] <= start_time < scene["end_time"]:
                    segment["scene_id"] = scene["scene_id"]
                    break
        
        return segments
    
    def save_scenes(self, scenes, output_path):
        """
        Save detected scenes to JSON
        
        Args:
            scenes: List of scene dictionaries
            output_path: Path to save scenes.json
        """
        logger.info(f"Saving scenes to {output_path}")
        
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        
        with open(output_path, "w") as f:
            json.dump(scenes, f, indent=2)


def integrate_scenes_with_dataset(dataset_path, output_path, video_path=None):
    """
    Helper function to add scene detection to existing dataset
    
    Args:
        dataset_path: Path to dataset.json
        output_path: Path to save enriched dataset
        video_path: Path to video file (if not in dataset)
    """
    logger.info("Integrating scene detection with dataset...")
    
    # Load dataset
    with open(dataset_path, "r") as f:
        dataset = json.load(f)
    
    # Get video path
    if video_path is None:
        video_path = dataset.get("video_info", {}).get("path")
    
    if not video_path:
        logger.error("Video path not found in dataset and not provided")
        return
    
    # Detect scenes
    detector = SceneDetector()
    scenes = detector.detect_scenes(video_path)
    
    # Match segments to scenes
    segments = dataset.get("segments", [])
    segments = detector.match_segments_to_scenes(segments, scenes)
    
    # Update dataset
    dataset["scenes"] = scenes
    dataset["segments"] = segments
    
    # Save
    with open(output_path, "w") as f:
        json.dump(dataset, f, indent=2)
    
    logger.info(f"Scene-enriched dataset saved: {output_path}")
