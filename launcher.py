#!/usr/bin/env python3
# Save as launcher.py

import subprocess
import sys
import os
import signal
import time
import webbrowser
import socket
from pathlib import Path

def check_port_in_use(port):
    """Check if a port is already in use"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(('localhost', port))
            return False
        except OSError:
            return True

def find_streamlit():
    """Find streamlit executable"""
    # Try different ways to find streamlit
    streamlit_paths = [
        'streamlit',
        sys.executable + ' -m streamlit',
        'uv run streamlit'
    ]
    
    for path in streamlit_paths:
        try:
            # Test if the command exists
            if 'uv run' in path:
                result = subprocess.run(['uv', 'run', 'streamlit', '--version'], 
                                      capture_output=True, timeout=10)
            else:
                cmd = path.split()
                result = subprocess.run(cmd + ['--version'], 
                                      capture_output=True, timeout=10)
            if result.returncode == 0:
                return path
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError, FileNotFoundError):
            continue
    
    return None

def main():
    # Get the directory of the current script
    if getattr(sys, 'frozen', False):
        # Running in PyInstaller bundle
        app_dir = os.path.dirname(sys.executable)
    else:
        # Running in normal Python environment
        app_dir = os.path.dirname(os.path.abspath(__file__))
    
    app_path = os.path.join(app_dir, "app.py")
    
    # Check if app.py exists
    if not os.path.exists(app_path):
        print("❌ Error: app.py not found!")
        print(f"Looking for: {app_path}")
        input("Press Enter to exit...")
        return 1
    
    port = 8501
    
    # Check if already running
    if check_port_in_use(port):
        print(f"✅ Claude Chatbot appears to be already running on port {port}")
        print("🌐 Opening browser...")
        webbrowser.open(f'http://localhost:{port}')
        input("Press Enter to exit...")
        return 0
    
    # Find streamlit
    streamlit_cmd = find_streamlit()
    if not streamlit_cmd:
        print("❌ Error: Could not find streamlit!")
        print("Please install streamlit: pip install streamlit")
        input("Press Enter to exit...")
        return 1
    
    print("🚀 Starting Claude Chatbot...")
    print(f"📍 App will open at: http://localhost:{port}")
    print("⏹️  Press Ctrl+C to stop the app")
    print("")
    
    # Change to app directory
    os.chdir(app_dir)
    
    # Prepare command
    if 'uv run' in streamlit_cmd:
        cmd = ['uv', 'run', 'streamlit', 'run', 'app.py']
    else:
        cmd_parts = streamlit_cmd.split() + ['run', 'app.py']
        cmd = cmd_parts
    
    cmd.extend([
        '--server.port', str(port),
        '--server.address', 'localhost',
        '--server.headless', 'true',
        '--browser.gatherUsageStats', 'false'
    ])
    
    # Start streamlit process
    try:
        # Start the process
        process = subprocess.Popen(cmd, 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.STDOUT,
                                 universal_newlines=True,
                                 bufsize=1)
        
        # Give streamlit time to start
        time.sleep(3)
        
        # Check if process is still running
        if process.poll() is not None:
            print("❌ Error: Streamlit failed to start")
            stdout, _ = process.communicate()
            print("Output:", stdout)
            input("Press Enter to exit...")
            return 1
        
        # Open browser
        print("🌐 Opening browser...")
        webbrowser.open(f'http://localhost:{port}')
        
        # Set up signal handlers for clean shutdown
        def signal_handler(signum, frame):
            print("\n🛑 Shutting down...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Wait for the process to complete
        try:
            # Monitor the process and show output
            while process.poll() is None:
                output = process.stdout.readline()
                if output:
                    print(output.strip())
                time.sleep(0.1)
            
            # Get remaining output
            remaining_output, _ = process.communicate()
            if remaining_output:
                print(remaining_output)
                
        except KeyboardInterrupt:
            print("\n🛑 Received interrupt signal...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
        
        return process.returncode
        
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        input("Press Enter to exit...")
        return 1

if __name__ == "__main__":
    sys.exit(main())
    
