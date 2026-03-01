from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime
import sqlite3
import os
from typing import List, Optional
import traceback
import sys
import time

# SHARED LOGGING SETUP
# SHARED LOGGING SETUP
# Determine BASE_DIR
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LOG_DIR = os.path.join(os.path.expanduser("~"), ".nexus_finance")
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "nexus.log")

def backend_log(msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] [BACKEND] {msg}\n")
    print(f"[{timestamp}] {msg}")
    try:
        # Log to project root for debugging
        root_log = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "nexus_backend_debug.txt")
        with open(root_log, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] [BACKEND] {msg}\n")
    except Exception as e:
        print(f"Log Error: {e}")

app = FastAPI(title="Nexus Finance API")

# Enable CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/shutdown")
async def shutdown():
    backend_log("Shutdown requested via API.")
    # Use a separate thread to shutdown after response is sent
    import threading
    def kill_soon():
        time.sleep(1)
        os._exit(0)
    threading.Thread(target=kill_soon).start()
    return {"message": "Shutting down..."}

import sys

# Path resolution for Bundled Apps
if getattr(sys, 'frozen', False):
    # RESOURCE_DIR is for HTML/JS files (inside the temporary bundle folder)
    RESOURCE_DIR = sys._MEIPASS
else:
    # Development mode
    RESOURCE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# STORAGE_DIR is for the database (permanent, user-writable)
STORAGE_DIR = os.path.join(os.path.expanduser("~"), ".nexus_finance")
if not os.path.exists(STORAGE_DIR):
    try:
        os.makedirs(STORAGE_DIR)
    except:
        # Fallback to current folder if Home is restricted
        STORAGE_DIR = "."

DB_PATH = os.path.join(STORAGE_DIR, "finances.db")
STATIC_DIR = os.path.join(RESOURCE_DIR, "frontend", "dist")
print(f"DEBUG: STATIC_DIR IS RESOLVED TO: {os.path.abspath(STATIC_DIR)}")
if os.path.exists(STATIC_DIR):
    print("DEBUG: STATIC_DIR EXISTS!")
    print("DEBUG: CONTENTS:", os.listdir(STATIC_DIR))
    if os.path.exists(os.path.join(STATIC_DIR, "index.html")):
         with open(os.path.join(STATIC_DIR, "index.html"), "r", encoding="utf-8") as f:
             content = f.read()
             print(f"DEBUG: INDEX.HTML CHECK: 'v2.0' in content? {'v2.0' in content}")
else:
    print("DEBUG: STATIC_DIR DOES NOT EXIST")

class Transaction(BaseModel):
    id: Optional[int] = None
    type: str
    amount: float
    date: str
    category: str
    description: str
    contact_id: Optional[int] = None

class Contact(BaseModel):
    name: str
    role: str
    phone: str
    notes: str

def get_db_conn():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

@app.on_event("startup")
def startup():
    backend_log(f"--- DB INIT AT: {DB_PATH} ---")
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        
        # Create tables if not exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                amount REAL NOT NULL,
                date DATE NOT NULL,
                category TEXT,
                description TEXT
            )
        """)
        
        # Migration: Check for 'category' column if transactions existed
        cursor.execute("PRAGMA table_info(transactions)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'category' not in columns:
            print("--- MIGRATION: ADDING 'category' COLUMN ---")
            cursor.execute("ALTER TABLE transactions ADD COLUMN category TEXT DEFAULT 'Général'")

        try:
            cursor.execute("SELECT contact_id FROM transactions LIMIT 1")
        except Exception:
            print("Migrating DB: Adding contact_id column...")
            try:
                cursor.execute("ALTER TABLE transactions ADD COLUMN contact_id INTEGER")
            except Exception as e:
                print(f"Migration warning: {e}")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                role TEXT,
                phone TEXT,
                notes TEXT
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                first_name TEXT DEFAULT '',
                last_name TEXT DEFAULT '',
                theme TEXT DEFAULT 'pink',
                exchange_rate_eur REAL DEFAULT 240.0,
                exchange_rate_usd REAL DEFAULT 210.0
            )
        """)
        # Migration for Exchange Rates
        cursor.execute("PRAGMA table_info(settings)")

        cursor.execute("INSERT OR IGNORE INTO settings (id, first_name, last_name, theme, exchange_rate_eur, exchange_rate_usd) VALUES (1, '', '', 'pink', 240.0, 210.0)")
        
        conn.commit()
        conn.close()
        print("--- DATABASE READY ---")
    except Exception as e:
        print(f"DATABASE INIT ERROR: {e}")
        traceback.print_exc()

# --- API ENDPOINTS (MUST come BEFORE StaticFiles mount) ---

@app.get("/api/transactions")
def get_transactions():
    conn = get_db_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT t.*, c.name as contact_name FROM transactions t LEFT JOIN contacts c ON t.contact_id = c.id ORDER BY date DESC, id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.post("/api/transactions")
def add_transaction(t: Transaction):
    print(f"--- SAVING TRANSACTION: {t.description} ({t.amount} DA) ---")
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO transactions (type, amount, date, category, description, contact_id) VALUES (?, ?, ?, ?, ?, ?)",
            (t.type, t.amount, t.date, t.category, t.description, t.contact_id)
        )
        conn.commit()
        conn.close()
        print("--- TRANSACTION SAVED ---")
        return {"status": "success"}
    except Exception as e:
        print(f"SAVE ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/transactions/{transaction_id}")
def update_transaction(transaction_id: int, t: Transaction):
    print(f"--- UPDATING TRANSACTION {transaction_id}: {t.description} ---")
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE transactions SET type = ?, amount = ?, date = ?, category = ?, description = ?, contact_id = ? WHERE id = ?",
            (t.type, t.amount, t.date, t.category, t.description, t.contact_id, transaction_id)
        )
        conn.commit()
        conn.close()
        return {"status": "success"}
    except Exception as e:
        print(f"UPDATE ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
def get_stats():
    conn = get_db_conn()
    cursor = conn.cursor()
    
    # Balance logic matching PyQt5 system - UPDATED FOR CREDIT OPS
    # Balance logic - UPDATED TO INCLUDE CREDIT/DEBT (TOTAL WEALTH)
    # Assets (+): Revenu, Vente, Créance (Money owed to me)
    # Liabilities/Expenses (-): Achat, Dépense, Dette (Money I owe)
    # Payments (Paiement Reçu/Emis) are TRANSFERS between Cash and Credit, so they don't change Total Wealth.
    # (e.g. Receive Payment: Cash increasing (+), Credit decreasing (-). Net 0 for Total Wealth).
    
    # Balance logic - REVERTED TO CASH FLOW ONLY (User Request)
    # Assets (+): Revenu, Vente, Paiement Reçu (Cash In)
    # Liabilities/Expenses (-): Achat, Dépense, Paiement Emis (Cash Out)
    # 'Créance' and 'Dette' are purely virtual/credit positions and do not affect Cash Balance until paid.
    
    cursor.execute("""
        SELECT SUM(CASE 
            WHEN type IN ('Revenu', 'Vente', 'Paiement Reçu') THEN amount 
            WHEN type IN ('Achat', 'Dépense', 'Paiement Emis', 'Versement') THEN -amount
            ELSE 0
        END) FROM transactions
    """)
    balance = cursor.fetchone()[0] or 0.0
    
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT SUM(CASE 
            WHEN type IN ('Revenu', 'Vente', 'Paiement Reçu') THEN amount 
            WHEN type IN ('Achat', 'Dépense', 'Paiement Emis', 'Versement') THEN -amount
            ELSE 0
        END) FROM transactions WHERE date = ?
    """, (today,))
    today_diff = cursor.fetchone()[0] or 0.0
    
    month_start = datetime.now().replace(day=1).strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT SUM(CASE 
            WHEN type IN ('Revenu', 'Vente', 'Paiement Reçu') THEN amount 
            WHEN type IN ('Achat', 'Dépense', 'Paiement Emis', 'Versement') THEN -amount
            ELSE 0
        END) FROM transactions WHERE date >= ?
    """, (month_start,))
    month_total = cursor.fetchone()[0] or 0.0
    
    conn.close()
    return {
        "balance": balance,
        "today_diff": today_diff,
        "month_total": month_total
    }

@app.get("/api/settings")
def get_settings():
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT first_name, last_name, theme, exchange_rate_eur, exchange_rate_usd FROM settings WHERE id = 1")
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return {"first_name": "", "last_name": "", "theme": "pink", "exchange_rate_eur": 240.0, "exchange_rate_usd": 210.0}

class SettingsUpdate(BaseModel):
    first_name: str
    last_name: str
    theme: str
    exchange_rate_eur: float = 240.0
    exchange_rate_usd: float = 210.0

@app.post("/api/settings")
def update_settings(s: SettingsUpdate):
    print(f"--- UPDATING SETTINGS: {s.first_name} {s.last_name} ---")
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE settings SET first_name = ?, last_name = ?, theme = ?, exchange_rate_eur = ?, exchange_rate_usd = ? WHERE id = 1",
            (s.first_name, s.last_name, s.theme, s.exchange_rate_eur, s.exchange_rate_usd)
        )
        conn.commit()
        conn.close()
        print("--- SETTINGS UPDATED ---")
        return {"status": "success"}
    except Exception as e:
        print(f"SETTINGS SAVE ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/reset")
def reset_software():
    print("--- RESETTING SOFTWARE DATA ---")
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transactions")
    cursor.execute("UPDATE settings SET first_name='', last_name='', theme='pink', exchange_rate_eur=240.0, exchange_rate_usd=210.0 WHERE id=1")
    conn.commit()
    conn.close()
    return {"status": "success"}

@app.delete("/api/transactions/{transaction_id}")
def delete_transaction(transaction_id: int):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    conn.commit()
    conn.close()
    return {"status": "success"}
@app.get("/api/contacts")
def get_contacts():
    conn = get_db_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM contacts ORDER BY name")
    rows = cursor.fetchall()
    
    contacts = []
    for row in rows:
        c = dict(row)
        # Calculate totals
        cursor.execute("SELECT type, SUM(amount) FROM transactions WHERE contact_id = ? GROUP BY type", (c['id'],))
        totals = cursor.fetchall()
        
        # Init
        dette = 0.0 # I owe them (Liability)
        creance = 0.0 # They owe me (Asset)
        pay_in = 0.0 # They paid me
        pay_out = 0.0 # I paid them
        
        for t_type, amount in totals:
            if t_type == "Dette": dette += amount
            elif t_type == "Créance": creance += amount
            elif t_type == "Paiement Reçu": pay_in += amount
            elif t_type == "Paiement Emis": pay_out += amount
            
        c['total_dette'] = dette
        c['total_creance'] = creance
        c['total_pay_in'] = pay_in
        c['total_pay_out'] = pay_out
        c['net_balance'] = (creance - pay_in) - (dette - pay_out) 
        # Logic: (Allowed Credit - Paid Back) - (My Debt to them - What I paid back)
        # Simplification:
        # If I gave them credit (Créance), they owe me +X. If they paid (Paiement Reçu), they owe me -X.
        # If I took debt (Dette), I owe them +Y. If I paid (Paiement Emis), I owe them -Y.
        
        contacts.append(c)
        
    conn.close()
    return contacts

@app.post("/api/contacts")
def add_contact(c: Contact):
    print(f"--- ADDING CONTACT: {c.name} ---")
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO contacts (name, role, phone, notes) VALUES (?, ?, ?, ?)",
                       (c.name, c.role, c.phone, c.notes))
        conn.commit()
        conn.close()
        return {"status": "success"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Contact already exists")
    except Exception as e:
        print(f"SAVE ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/contacts/{contact_id}")
def delete_contact(contact_id: int):
    conn = get_db_conn()
    cursor = conn.cursor()
    # Check if contact has transactions
    cursor.execute("SELECT id FROM transactions WHERE contact_id = ? LIMIT 1", (contact_id,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Cannot delete contact with existing transactions")
    
    cursor.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
    conn.commit()
    conn.close()
    return {"status": "success"}

@app.get("/favicon.png")
def get_favicon():
    from fastapi.responses import FileResponse
    return FileResponse(DB_PATH.replace("finances.db", "nexus.png"))

# --- STATIC FILES (LAST) ---
if os.path.exists(STATIC_DIR):
    backend_log(f"--- MOUNTING STATIC FILES FROM: {STATIC_DIR} ---")
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
else:
    backend_log(f"--- ERROR: STATIC DIR NOT FOUND: {STATIC_DIR} ---")

if __name__ == "__main__":
    import uvicorn
    import logging
    
    # Use a simpler port and host for compatibility
    PORT = 8020
    print(f"--- STARTING API ON http://127.0.0.1:{PORT} ---")
    
    try:
        # Explicitly configure logging to avoid uvicorn issues
        logging.basicConfig(level=logging.INFO)
        uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info", log_config=None)
    except Exception as e:
        error_msg = f"FATAL ERROR: {str(e)}\n{traceback.format_exc()}"
        with open(os.path.join(BASE_DIR, "backend_fatal.txt"), "w") as f:
            f.write(error_msg)
        print(f"!!! CRITICAL FAIL: {e}")
