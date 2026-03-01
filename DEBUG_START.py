import subprocess
import time
import requests

print("--- DEBUGGING NEXUS BACKEND ---")
print("Starting backend to check paths...")

# Start backend as a subprocess
proc = subprocess.Popen(["python", "backend/main.py"], 
                        stdout=subprocess.PIPE, 
                        stderr=subprocess.PIPE,
                        text=True, 
                        cwd=".")

print("Backend process started... waiting for logs...")
time.sleep(3)

# Kill it after a short time
proc.terminate()
try:
    outs, errs = proc.communicate(timeout=2)
    print("\n[BACKEND OUTPUT START]")
    print(outs)
    print(errs)
    print("[BACKEND OUTPUT END]\n")
    
    if "DEBUG: INDEX.HTML CHECK: 'v2.0' in content? True" in outs:
        print(">>> SUCCESS: The backend SEES the new version (v2.0).")
        print(">>> This means the issue is likely your BROWSER CACHE.")
    elif "DEBUG: INDEX.HTML CHECK" in outs:
         print(">>> FAILURE: The backend sees index.html but NOT v2.0.")
         print(">>> This means the BUILD failed to update the file.")
    else:
        print(">>> UNKNOWN: Could not find debug tags.")

except Exception as e:
    print(f"Error reading output: {e}")

input("Press Enter to close...")
