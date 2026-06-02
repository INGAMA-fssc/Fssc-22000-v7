import sqlite3
import sys

def main():
    # Set stdout to UTF-8
    sys.stdout.reconfigure(encoding='utf-8')
    conn = sqlite3.connect('ingama.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [t[0] for t in cursor.fetchall()]
    print("Tables in ingama.db:", tables)
    for table in tables:
        cursor.execute(f"PRAGMA table_info({table});")
        columns = [c[1] for c in cursor.fetchall()]
        print(f"Table '{table}' columns:", columns)
        cursor.execute(f"SELECT COUNT(*) FROM {table};")
        count = cursor.fetchone()[0]
        print(f"Table '{table}' row count:", count)
        if count > 0:
            cursor.execute(f"SELECT id, module_name, LENGTH(json_payload), last_updated FROM {table};")
            for r in cursor.fetchall():
                print(f"Row: id={r[0]}, module={r[1]}, len_json={r[2]}, last_updated={r[3]}")
    conn.close()

if __name__ == '__main__':
    main()
