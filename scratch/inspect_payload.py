import sqlite3
import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    conn = sqlite3.connect('ingama.db')
    cursor = conn.cursor()
    cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name='produccion';")
    row = cursor.fetchone()
    if row:
        payload = json.loads(row[0])
        print("Payload keys:", list(payload.keys()))
        if isinstance(payload, dict):
            # If it's a dict, maybe there is a 'lotes' key or similar. Let's inspect some of the values.
            for k, v in list(payload.items())[:5]:
                print(f"Key '{k}' type: {type(v)}")
                if isinstance(v, list):
                    print(f"  Length: {len(v)}")
                    if len(v) > 0:
                        print(f"  First item keys/type: {v[0] if not isinstance(v[0], dict) else list(v[0].keys())}")
                elif isinstance(v, dict):
                    print(f"  Keys: {list(v.keys())}")
        elif isinstance(payload, list):
            print("Payload is a list. Length:", len(payload))
            if len(payload) > 0:
                print("First item keys:", list(payload[0].keys()))
                print("First item sample:", {k: payload[0][k] for k in list(payload[0].keys())[:10]})
    conn.close()

if __name__ == '__main__':
    main()
