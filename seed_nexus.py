import sqlite3
import random
from datetime import datetime, timedelta

def seed_data():
    conn = sqlite3.connect("finances.db")
    cursor = conn.cursor()
    
    # Try to add category column if seed is run standalone
    try:
        cursor.execute("ALTER TABLE transactions ADD COLUMN category TEXT DEFAULT 'Général'")
    except:
        pass
        
    types = ["Revenu", "Achat", "Vente", "Dépense", "Crédit", "Versement"]
    categories = ["Alimentation", "Loisirs", "Transport", "Santé", "Salaire", "Shopping", "Général"]
    
    today = datetime.now()
    
    print("Seeding 30 high-quality test transactions...")
    for i in range(30):
        t_type = random.choice(types)
        amount = round(random.uniform(100, 8000), 2)
        days_ago = random.randint(0, 10)
        date = (today - timedelta(days=days_ago)).strftime('%Y-%m-%d')
        cat = random.choice(categories)
        desc = f"Opération test #{i+1}"
        
        cursor.execute("INSERT INTO transactions (type, amount, date, category, description) VALUES (?, ?, ?, ?, ?)",
                       (t_type, amount, date, cat, desc))
    
    conn.commit()
    conn.close()
    print("Seeding complete. Database ready.")

if __name__ == "__main__":
    seed_data()
