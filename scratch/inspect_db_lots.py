import sqlite3
import os

def inspect():
    db_path = 'ingama.db'
    if not os.path.exists(db_path):
        print(f"{db_path} does not exist.")
        return
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # List all tables
    tables = [r[0] for r in cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    print("Tables in DB:", tables)
    
    for table in tables:
        # Check column names
        cursor.execute(f"PRAGMA table_info({table})")
        columns = [col[1] for col in cursor.fetchall()]
        print(f"Table {table} columns: {columns}")
        
        # If there is a lot_name or similar column, show unique values
        lot_col = next((c for c in columns if 'lot' in c.lower()), None)
        if lot_col:
            unique_lots = [r[0] for r in cursor.execute(f"SELECT DISTINCT {lot_col} FROM {table}").fetchall()]
            print(f"  Unique values in {lot_col}: {unique_lots}")
            
    conn.close()

if __name__ == '__main__':
    inspect()
