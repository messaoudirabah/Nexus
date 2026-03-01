
import subprocess
import sys
import socket
import time

def check_port(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

def run_diagnosis():
    print("--- Nexus Diagnosis ---")
    
    port = 8020
    print(f"Checking if port {port} is already in use...")
    if check_port(port):
        print(f"FAILED: Port {port} is ALREADY IN USE by another program.")
        return

    print("Checking if required packages are installed...")
    try:
        import fastapi
        import uvicorn
        import webview
        import requests
        print("SUCCESS: All packages (fastapi, uvicorn, webview, requests) are installed.")
    except ImportError as e:
        print(f"FAILED: Missing package: {e}")
        print("Please run: pip install fastapi uvicorn pywebview requests")
        return

    print(f"Attempting to start backend manually on port {port}...")
    try:
        # Start backend in a separate process to avoid blocking
        process = subprocess.Popen([sys.executable, "backend/main.py"], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.STDOUT, 
                                 text=True)
        
        print("Waiting for backend to start (10 seconds)...")
        for _ in range(10):
            if check_port(port):
                print(f"SUCCESS: Backend is LISTENING on port {port}!")
                process.terminate()
                return
            time.sleep(1)
        
        print("FAILED: Backend did not start listening in time.")
        output, _ = process.communicate(timeout=2)
        print("Backend Output:")
        print(output)
        
    except Exception as e:
        print(f"ERORR: {e}")

if __name__ == "__main__":
    run_diagnosis()
