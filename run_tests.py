"""
Test Runner - Start Backend + Frontend for Amazon Q Testing
"""

import subprocess
import sys
import time
import webbrowser
from threading import Thread

def start_backend():
    """Start backend server"""
    print("🚀 Starting backend server...")
    subprocess.run([sys.executable, "amazon_q_backend.py"])

def start_frontend():
    """Start Streamlit frontend"""
    print("🌐 Starting frontend interface...")
    subprocess.run([sys.executable, "-m", "streamlit", "run", "test_bot_interface.py"])

def main():
    print("🧪 Amazon Q Integration - Test Runner")
    print("=" * 50)
    
    # Start backend in background
    backend_thread = Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Wait for backend to start
    print("⏳ Waiting for backend to start...")
    time.sleep(3)
    
    # Start frontend
    print("🌐 Starting test interface...")
    start_frontend()

if __name__ == "__main__":
    main()