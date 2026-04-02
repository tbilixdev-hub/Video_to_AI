"""
Complete video AI dataset pipeline
Orchestrates all components: video processing, embeddings, scene detection
"""

import os
import sys
import json
import argparse
import logging
from pathlib import Path

# Add src to path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from process_video import VideoProcessor
from embeddings import EmbeddingsGenerator, SearchIndex
from scene_detection import SceneDetector, integrate_scenes_with_dataset

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class VideoAIDatasetPipeline:
    """Complete pipeline for converting videos to AI training datasets"""
    
    def __init__(self, video_path, output_dir="output", frames_dir="frames"):
        """
        Initialize the complete pipeline
        
        Args:
            video_path: Path to input video
            output_dir: Directory for output files
            frames_dir: Directory for extracted frames
        """
        self.video_path = video_path
        self.output_dir = output_dir
        self.frames_dir = frames_dir
        
        # Ensure directories exist
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(frames_dir, exist_ok=True)
    
    def run_step1_extraction(self):
        """Step 1: Extract frames, audio, and transcriptions"""
        logger.info("\n" + "="*60)
        logger.info("STEP 1: Video Extraction (Frames + Transcription)")
        logger.info("="*60)
        
        processor = VideoProcessor(self.video_path, self.output_dir, self.frames_dir)
        processor.process(frame_rate=2)
        
        logger.info("Step 1 completed successfully!")
    
    def run_step2_embeddings(self):
        """Step 2: Generate embeddings for semantic search"""
        logger.info("\n" + "="*60)
        logger.info("STEP 2: Generate Embeddings")
        logger.info("="*60)
        
        dataset_path = os.path.join(self.output_dir, "dataset.json")
        
        # Check if dataset exists
        if not os.path.exists(dataset_path):
            logger.error(f"Dataset not found: {dataset_path}")
            logger.error("Please run Step 1 first")
            return False
        
        # Generate embeddings
        embeddings_gen = EmbeddingsGenerator()
        embeddings, enriched_dataset = embeddings_gen.enrich_dataset_with_embeddings(dataset_path)
        
        # Build search index
        segments = enriched_dataset.get("segments", [])
        if segments and embeddings is not None:
            search_index = SearchIndex()
            search_index.build_index(embeddings, segments)
            
            # Save index
            index_path = os.path.join(self.output_dir, "search_index.index")
            search_index.save_index(index_path)
            logger.info(f"Search index saved: {index_path}")
        
        logger.info("Step 2 completed successfully!")
        return True
    
    def run_step3_scene_detection(self):
        """Step 3: Detect scenes and logically segment video"""
        logger.info("\n" + "="*60)
        logger.info("STEP 3: Scene Detection")
        logger.info("="*60)
        
        dataset_path = os.path.join(self.output_dir, "dataset.json")
        
        # Check if dataset exists
        if not os.path.exists(dataset_path):
            logger.error(f"Dataset not found: {dataset_path}")
            logger.error("Please run Step 1 first")
            return False
        
        output_path = os.path.join(self.output_dir, "dataset_with_scenes.json")
        
        integrate_scenes_with_dataset(dataset_path, output_path, self.video_path)
        
        logger.info("Step 3 completed successfully!")
        return True
    
    def run_step4_export(self):
        """Step 4: Export in various formats for AI use"""
        logger.info("\n" + "="*60)
        logger.info("STEP 4: Export Datasets")
        logger.info("="*60)
        
        dataset_path = os.path.join(self.output_dir, "dataset_with_scenes.json")
        
        if not os.path.exists(dataset_path):
            # Try base dataset
            dataset_path = os.path.join(self.output_dir, "dataset.json")
        
        if not os.path.exists(dataset_path):
            logger.error("No dataset found")
            return False
        
        logger.info(f"Loading dataset from {dataset_path}")
        with open(dataset_path, "r") as f:
            dataset = json.load(f)
        
        # Export 1: LLM Training format
        llm_dataset = self._create_llm_dataset(dataset)
        llm_path = os.path.join(self.output_dir, "export_llm_training.json")
        with open(llm_path, "w") as f:
            json.dump(llm_dataset, f, indent=2)
        logger.info(f"LLM training dataset: {llm_path}")
        
        # Export 2: Vision-Language format
        vl_dataset = self._create_vision_language_dataset(dataset)
        vl_path = os.path.join(self.output_dir, "export_vision_language.json")
        with open(vl_path, "w") as f:
            json.dump(vl_dataset, f, indent=2)
        logger.info(f"Vision-language dataset: {vl_path}")
        
        # Export 3: RAG format
        rag_dataset = self._create_rag_dataset(dataset)
        rag_path = os.path.join(self.output_dir, "export_rag.json")
        with open(rag_path, "w") as f:
            json.dump(rag_dataset, f, indent=2)
        logger.info(f"RAG dataset: {rag_path}")
        
        # Create summary
        self._create_summary(dataset, llm_dataset, vl_dataset, rag_dataset)
        
        logger.info("Step 4 completed successfully!")
        return True
    
    def _create_llm_dataset(self, dataset):
        """Create dataset in instruction-context-answer format"""
        llm_data = []
        
        for segment in dataset.get("segments", []):
            # Use detected objects and frame info as context
            context_parts = []
            
            # Find related frames
            segment_start = segment.get("start", 0)
            for frame in dataset.get("frames", []):
                if abs(frame.get("timestamp", 0) - segment_start) < 1:  # Within 1 second
                    objects = frame.get("detected_objects", [])
                    if objects:
                        obj_list = ", ".join([obj["class"] for obj in objects])
                        context_parts.append(f"Visual elements: {obj_list}")
            
            llm_data.append({
                "instruction": "Explain the content of this video segment",
                "context": " | ".join(context_parts) if context_parts else "Video segment",
                "answer": segment.get("text", ""),
                "timestamp": segment.get("start", 0),
                "scene_id": segment.get("scene_id")
            })
        
        return llm_data
    
    def _create_vision_language_dataset(self, dataset):
        """Create dataset in image-caption format"""
        vl_data = []
        
        for frame in dataset.get("frames", []):
            caption_parts = []
            
            # Add detected objects
            objects = frame.get("detected_objects", [])
            if objects:
                obj_list = ", ".join([obj["class"] for obj in objects])
                caption_parts.append(f"Objects: {obj_list}")
            
            # Find text from nearby segments
            frame_time = frame.get("timestamp", 0)
            for segment in dataset.get("segments", []):
                if segment.get("start", 0) <= frame_time < segment.get("end", float('inf')):
                    caption_parts.append(f"Text: {segment.get('text', '')}")
                    break
            
            vl_data.append({
                "image": frame.get("filename"),
                "caption": " | ".join(caption_parts) if caption_parts else "Video frame",
                "timestamp": frame_time
            })
        
        return vl_data
    
    def _create_rag_dataset(self, dataset):
        """Create dataset in RAG format (chunks + embeddings)"""
        rag_data = []
        
        for segment in dataset.get("segments", []):
            rag_data.append({
                "chunk_id": segment.get("id"),
                "chunk_text": segment.get("text", ""),
                "embedding": segment.get("embedding"),
                "timestamp": segment.get("start", 0),
                "scene_id": segment.get("scene_id"),
                "metadata": {
                    "video": dataset.get("video_info", {}).get("path"),
                    "duration": segment.get("end", 0) - segment.get("start", 0)
                }
            })
        
        return rag_data
    
    def _create_summary(self, *datasets):
        """Create a summary of all exports"""
        summary = {
            "file_exports": [
                "export_llm_training.json - For LLM fine-tuning",
                "export_vision_language.json - For vision-language models",
                "export_rag.json - For RAG systems",
                "dataset_with_scenes.json - Complete structured dataset",
                "search_index.index - FAISS vector index"
            ],
            "file_locations": self.output_dir,
            "processing_complete": True
        }
        
        summary_path = os.path.join(self.output_dir, "EXPORT_SUMMARY.json")
        with open(summary_path, "w") as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"\nSummary: {summary_path}")
    
    def run_full_pipeline(self):
        """Run complete pipeline from video to AI datasets"""
        logger.info("\n")
        logger.info("╔" + "="*58 + "╗")
        logger.info("║" + " "*15 + "VIDEO AI DATASET PIPELINE" + " "*18 + "║")
        logger.info("╚" + "="*58 + "╝")
        
        try:
            # Run all steps
            self.run_step1_extraction()
            self.run_step2_embeddings()
            self.run_step3_scene_detection()
            self.run_step4_export()
            
            logger.info("\n")
            logger.info("╔" + "="*58 + "╗")
            logger.info("║" + " "*20 + "✓ PIPELINE COMPLETED!" + " "*18 + "║")
            logger.info("╚" + "="*58 + "╝")
            logger.info(f"\nOutput files saved to: {os.path.abspath(self.output_dir)}")
            logger.info(f"Frames saved to: {os.path.abspath(self.frames_dir)}")
            
        except Exception as e:
            logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
            return False
        
        return True


def main():
    """Main entry point with argument parsing"""
    parser = argparse.ArgumentParser(
        description="Convert videos to AI-ready training datasets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pipeline.py video.mp4
  python pipeline.py video.mp4 --output my_output --frames my_frames
  python pipeline.py video.mp4 --step 1  # Run only step 1
        """
    )
    
    parser.add_argument("video", type=str, help="Path to input video file")
    parser.add_argument("--output", type=str, default="output", help="Output directory (default: output)")
    parser.add_argument("--frames", type=str, default="frames", help="Frames directory (default: frames)")
    parser.add_argument("--step", type=int, choices=[1, 2, 3, 4], help="Run only specific step (1-4)")
    
    args = parser.parse_args()
    
    # Validate video exists
    if not os.path.exists(args.video):
        logger.error(f"Video file not found: {args.video}")
        sys.exit(1)
    
    # Create and run pipeline
    pipeline = VideoAIDatasetPipeline(args.video, args.output, args.frames)
    
    if args.step:
        # Run specific step
        step_methods = {
            1: pipeline.run_step1_extraction,
            2: pipeline.run_step2_embeddings,
            3: pipeline.run_step3_scene_detection,
            4: pipeline.run_step4_export
        }
        success = step_methods[args.step]()
    else:
        # Run full pipeline
        success = pipeline.run_full_pipeline()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
