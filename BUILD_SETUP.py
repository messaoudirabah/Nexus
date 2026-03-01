import os
import shutil
import subprocess
import time
import sys

def log(msg):
    print(f"[BUILD_SETUP] {msg}")

def run_command(cmd, cwd=None):
    try:
        log(f"Running: {cmd}")
        subprocess.check_call(cmd, shell=True, cwd=cwd)
    except subprocess.CalledProcessError as e:
        log(f"ERROR executing {cmd}: {e}")
        sys.exit(1)

def build():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(base_dir, "frontend")
    dist_dir = os.path.join(frontend_dir, "dist")
    build_dir = os.path.join(base_dir, "build")
    dist_output_dir = os.path.join(base_dir, "dist")

    log("--- STARTING NEXUS FINANCE BUILD PROCESS ---")

    # 1. Clean old builds
    log("1. Cleaning clean-up...")
    if os.path.exists(build_dir): shutil.rmtree(build_dir)
    if os.path.exists(dist_output_dir): shutil.rmtree(dist_output_dir)
    
    # 2. Rebuild Frontend (Critical for v2.0)
    log("2. Building Frontend (v2.0)...")
    if os.path.exists(dist_dir): shutil.rmtree(dist_dir)
    run_command("npm install", cwd=frontend_dir)
    run_command("npm run build", cwd=frontend_dir)

    # 3. Verify Frontend Build
    if not os.path.exists(os.path.join(dist_dir, "index.html")):
        log("CRITICAL: Frontend build failed. index.html not found.")
        sys.exit(1)
    
    # 4. Run PyInstaller
    log("3. Packaging with PyInstaller...")
    # Clean pyinstaller cache if possible
    run_command("pyinstaller --clean --noconfirm nexus.spec", cwd=base_dir)

    # 5. Final check
    exe_path = os.path.join(dist_output_dir, "Nexus Finance Pro.exe")
    if os.path.exists(exe_path):
        log("--- BUILD SUCCESSFUL ---")
        log(f"Executable created at: {exe_path}")
        log("You can zip this file or create an installer from it.")
        
        # Open the folder
        os.startfile(dist_output_dir)
    else:
        log("--- BUILD FAILED: Exe not found ---")

    input("\nPress Enter to exit...")

if __name__ == "__main__":
    build()
