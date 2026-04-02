import sys
import traceback
from src.process_video import VideoProcessor

try:
    print("Initializing VideoProcessor...")
    processor = VideoProcessor('D:\\ITPM\\video.mp4')
    
    print("Running extract_frames...")
    frames_data = processor.extract_frames(frame_rate=2)
    print(f"Extracted {len(frames_data)} frames")
    print(f"First frame data: {frames_data[0] if frames_data else 'NO FRAMES'}")
    
    print("\n[Would run transcribe next - Whisper takes 15+ min]")
    print("Script completed successfully!")
    
except Exception as e:
    print(f"\nERROR: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
