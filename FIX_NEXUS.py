import os
import shutil
import subprocess
import time

def log(msg):
    print(f"[FIX_NEXUS] {msg}")

def fix():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(base_dir, "frontend")
    dist_dir = os.path.join(frontend_dir, "dist")

    log("1. Cleaning old build artifacts...")
    if os.path.exists(dist_dir):
        try:
            shutil.rmtree(dist_dir)
            log("   - Deleted 'dist' folder.")
        except Exception as e:
            log(f"   ! Error deleting dist: {e}")
            log("   ! Please close any open apps/terminals using this folder.")
            return

    log("2. Installing dependencies (npm install)...")
    # Use shell=True to find npm in path on Windows
    try:
        subprocess.check_call("npm install", shell=True, cwd=frontend_dir)
    except subprocess.CalledProcessError:
        log("   ! npm install failed.")
        return

    log("3. Building Frontend (npm run build)...")
    try:
        subprocess.check_call("npm run build", shell=True, cwd=frontend_dir)
    except subprocess.CalledProcessError:
        log("   ! npm run build failed.")
        return

    log("4. SUCCESS! Frontend rebuilt.")
    log("   You can now run 'python launcher.py'")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    fix()
