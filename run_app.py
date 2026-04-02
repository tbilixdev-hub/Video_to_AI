#!/usr/bin/env python
"""
Video AI Dataset Generator - Application Launcher
This script starts the web server and opens the browser automatically
"""

import os
import sys
import webbrowser
import time
import subprocess
from pathlib import Path

def main():
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║     Video AI Dataset Generator - Web Application           ║
    ║                                                            ║
    ║   Starting server...                                       ║
    ║                                                            ║
    ║   Open http://127.0.0.1:5000 in your browser              ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    # Start Flask app
    flask_app = project_dir / 'flask_app' / 'app.py'
    
    try:
        # Wait a moment, then open browser
        time.sleep(2)
        webbrowser.open('http://127.0.0.1:5000')
        
        # Run Flask
        subprocess.run([sys.executable, str(flask_app)], check=False)
        
    except KeyboardInterrupt:
        print("\n\nShutting down...")
    except Exception as e:
        print(f"Error: {e}")
        input("Press Enter to exit...")

if __name__ == '__main__':
    main()
