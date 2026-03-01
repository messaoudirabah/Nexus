import os
import sys
import threading
import time
import webview
import requests
import uvicorn
import traceback
import ctypes
from PyQt5.QtWidgets import QApplication
from services.license import LicenseService
from ui.activation import ActivationScreen

# FORCE TASKBAR ICON ON WINDOWS
try:
    myappid = 'com.nexus.finance.pro' 
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except:
    pass

# LOGGING SETUP
LOG_DIR = os.path.join(os.path.expanduser("~"), ".nexus_finance")
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "nexus.log")

def log(msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] [LAUNCHER] {msg}\n")
    print(f"[{timestamp}] {msg}")
    try:
        with open("nexus_debug_local.txt", "a", encoding="utf-8") as f:
             f.write(f"[{timestamp}] {msg}\n")
    except: pass

def alert(title, text):
    """Show a native Windows alert if something goes wrong."""
    log(f"ALERT: {title} - {text}")
    try:
        ctypes.windll.user32.MessageBoxW(0, text, title, 0)
    except:
        pass

WEBVIEW2_URL = "https://developer.microsoft.com/en-us/microsoft-edge/webview2/#download-section"
WEBVIEW2_MSG = f"Le moteur WebView2 est manquant.\n\nCe composant est nécessaire pour afficher l'interface du logiciel.\nVeuillez le télécharger et l'installer ici :\n\n{WEBVIEW2_URL}"

# Get the base directory for bundled assets or development
if hasattr(sys, '_MEIPASS'):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Add BASE_DIR to sys.path so we can import backend
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

def start_backend():
    log("Thread: Starting uvicorn...")
    try:
        from backend.main import app
        # Disable uvicorn's internal logging config to prevent "handler 'access'" errors on some Windows envs
        uvicorn.run(app, host="127.0.0.1", port=8020, log_level="info", log_config=None)
    except Exception as e:
        error_msg = f"BACKEND CRASH: {str(e)}\n{traceback.format_exc()}"
        log(error_msg)
        try:
            with open("launcher_crash.txt", "w") as f: f.write(error_msg)
        except: pass
        alert("Erreur Backend", f"Le serveur n'a pas pu démarrer.\nConsultez: {LOG_FILE}")

def check_backend():
    log("Checking backend health at http://127.0.0.1:8020/api/transactions")
    for i in range(30):
        try:
            r = requests.get("http://127.0.0.1:8020/api/transactions", timeout=2)
            if r.status_code == 200:
                log("Backend is ready!")
                return True
        except Exception as e:
            if i % 10 == 0:
                log(f"Waiting for backend... ({i}/30)")
            time.sleep(1)
    return False

def run_software():
    log(f"Starting run_software. BASE_DIR: {BASE_DIR}")
    
    # 0. Check Activation
    license_service = LicenseService()
    if not license_service.is_activated():
        log("App not activated. Showing activation screen...")
        # We need a QAplication to show the PyQt5 window
        qt_app = QApplication.instance()
        if not qt_app:
            qt_app = QApplication(sys.argv)
            
        activation_win = ActivationScreen(license_service)
        activated = [False]
        def on_success():
            activated[0] = True
            activation_win.close()
            
        activation_win.activation_success.connect(on_success)
        activation_win.show()
        qt_app.exec_()
        
        if not activated[0]:
            log("Activation cancelled or failed. Exiting.")
            return

    # 1. Start Backend in a thread
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    if not check_backend():
        # Fallback check if it's already running
        try:
            r = requests.get("http://127.0.0.1:8020/api/transactions", timeout=1)
            if r.status_code == 200:
                print("Backend was already running.")
            else:
                raise Exception("Not responding")
        except:
            alert("Erreur de Connexion", "Le serveur Nexus ne répond pas.\nVérifiez qu'une autre instance n'est pas déjà ouverte.")
            return

    # 2. Decide the URL - Use BASE_DIR for the path check!
    dist_path = os.path.join(BASE_DIR, "frontend", "dist")
    if os.path.exists(dist_path):
        url = "http://127.0.0.1:8020" # Bundled Mode
        mode = "PROD (Bundled)"
    else:
        url = "http://127.0.0.1:5173" # Development Mode
        mode = "DEV (Vite)"
    
    # 2.5 Verify URL
    print(f"Verifying {mode} access at {url}...")
    try:
        requests.get(url, timeout=2)
    except:
        print(f"ERROR: Cannot connect to {url}")
        return

    log(f"Determined URL: {url} (Mode: {mode})")
    
    # Path to icon
    icon_path = os.path.join(BASE_DIR, "nexus.png")
    
    # 3. Create native window
    log("Creating webview window...")
    window = webview.create_window(
        'Nexus Finance - Ultra Suite', 
        url, 
        width=1320, 
        height=900,
        resizable=True,
        min_size=(1024, 768)
    )
    
    log(f"Starting webview GUI (icon: {os.path.exists(icon_path)})...")
    if os.path.exists(icon_path):
        webview.start(icon=icon_path)
    else:
        webview.start()
    log("Webview process ended.")

def check_webview2():
    """Check if WebView2 Runtime is installed via registry (HKLM and HKCU)."""
    if sys.platform != 'win32':
        return True
    
    import winreg
    log("Checking WebView2 installation in registry...")
    
    # Common keys for WebView2 Runtime (Clients and ClientState)
    paths = [
        r"SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3C45350-3154-4C71-AFCE-0062DBF0E515}",
        r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3C45350-3154-4C71-AFCE-0062DBF0E515}",
        r"SOFTWARE\Microsoft\EdgeUpdate\ClientState\{F3C45350-3154-4C71-AFCE-0062DBF0E515}",
        r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\ClientState\{F3C45350-3154-4C71-AFCE-0062DBF0E515}"
    ]
    
    # Check HKLM
    for path in paths:
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_READ)
            winreg.CloseKey(key)
            log(f"Found WebView2 in HKLM: {path}")
            return True
        except WindowsError:
            continue
            
    # Check HKCU
    for path in paths:
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_READ)
            winreg.CloseKey(key)
            log(f"Found WebView2 in HKCU: {path}")
            return True
        except WindowsError:
            continue
            
    log("WebView2 not found in standard registry locations.")
    return False

if __name__ == "__main__":
    log("--- NEXUS STARTUP ---")
    if not check_webview2():
        log("WebView2 check failed. Alerting user.")
        alert("Composant Manquant", WEBVIEW2_MSG)
    
    try:
        run_software()
    except Exception as e:
        log(f"FATAL ERROR ON STARTUP: {str(e)}\n{traceback.format_exc()}")
        alert("Erreur Fatale", f"L'application n'a pas pu démarrer :\n{str(e)}")
