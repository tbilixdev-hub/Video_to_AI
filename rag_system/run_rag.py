#!/usr/bin/env python3
"""
RAG System Launcher Script
Starts the Retrieval-Augmented Generation system for querying video datasets
"""

import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def check_environment():
    """Check if Python environment is properly configured"""
    print("[*] Checking Python environment...")
    
    # Check if we're in the right directory
    if not Path('app.py').exists():
        print("[!] Error: app.py not found in current directory")
        print("    Please run this script from the rag_system folder")
        return False
    
    # Check if main venv exists
    venv_path = Path('../venv')
    if not venv_path.exists():
        print("[!] Error: Python environment not found")
        print("    Please run SETUP.bat from the main project folder first")
        return False
    
    print("[✓] Python environment found")
    return True

def check_dataset():
    """Check if required dataset files exist"""
    print("[*] Checking dataset files...")
    
    required_files = [
        '../output/dataset_with_embeddings.json',
        '../output/search_index.index'
    ]
    
    for file in required_files:
        if not Path(file).exists():
            print(f"[!] Warning: {file} not found")
            print("    Run the main pipeline first to generate datasets")
    
    print("[✓] Dataset check complete")
    return True

def start_server():
    """Start the Flask development server"""
    print("[*] Starting RAG server...")
    
    # Run the Flask app
    try:
        subprocess.run([
            sys.executable, 
            'app.py'
        ], check=False)
    except KeyboardInterrupt:
        print("\n[*] Server stopped")
        return False
    except Exception as e:
        print(f"[!] Error starting server: {e}")
        return False
    
    return True

def main():
    """Main launcher"""
    print("\n" + "="*50)
    print("  RAG Trading AI - Query System")
    print("="*50 + "\n")
    
    # Check environment
    if not check_environment():
        input("Press Enter to exit...")
        return 1
    
    # Check dataset
    if not check_dataset():
        print("[!] Some dataset files are missing")
        response = input("Continue anyway? (y/n): ").lower()
        if response != 'y':
            return 1
    
    print("\n[*] RAG system starting...")
    print("[*] Server will be available at: http://localhost:5001")
    print("[*] Press Ctrl+C to stop")
    
    # Give user a moment to read
    time.sleep(1)
    
    # Start server
    start_server()
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
