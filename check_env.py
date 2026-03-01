
import sys
import os
import sqlite3
import traceback

def check():
    log_file = "env_check.log"
    with open(log_file, "w", encoding="utf-8") as f:
        f.write(f"Python Version: {sys.version}\n")
        f.write(f"Executable: {sys.executable}\n")
        f.write(f"CWD: {os.getcwd()}\n\n")

        # Check dependencies
        deps = ["fastapi", "uvicorn", "pydantic", "webview", "requests"]
        for dep in deps:
            try:
                __import__(dep)
                f.write(f"DEP CHECK: {dep} is INSTALLED\n")
            except ImportError:
                f.write(f"DEP CHECK: {dep} is MISSING\n")

        # Check DB
        db_path = "finances.db"
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            f.write(f"\nDB CHECK: Connected to {db_path}. Tables: {tables}\n")
            conn.close()
        except Exception as e:
            f.write(f"\nDB CHECK: FAILED to connect to {db_path}. Error: {e}\n")

    print(f"Check complete. Please see {log_file} for details.")

if __name__ == "__main__":
    check()
