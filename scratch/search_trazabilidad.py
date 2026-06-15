import json
import os

def search_trazabilidad():
    for filename in ['TRAZABILIDAD/rc_cc_data_clean.json', 'TRAZABILIDAD/rc_cc_data_raw.json']:
        if not os.path.exists(filename):
            print(f"{filename} does not exist.")
            continue
        print(f"\n=== Searching in {filename} ===")
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Check keys or search inside items
        if isinstance(data, dict):
            # If it's a dict, check keys first
            print("Keys:", list(data.keys())[:10])
            # Search for occurrences
            for k, v in data.items():
                v_str = str(v)
                for lot in ['CONV.09', 'CONV.09', 'CONV. 10', 'CONV. 11', 'CONV.11', 'ORG.09', 'ORG. 09']:
                    if lot in v_str:
                        print(f"Found {lot} in key '{k}'. Sample: {v_str[:150]}")
        elif isinstance(data, list):
            print(f"List of length {len(data)}")
            for idx, item in enumerate(data):
                item_str = str(item)
                for lot in ['CONV.09', 'CONV.09', 'CONV. 10', 'CONV. 11', 'CONV.11', 'ORG.09', 'ORG. 09']:
                    if lot in item_str:
                        print(f"Found {lot} at index {idx}. Sample: {item_str[:150]}")

if __name__ == '__main__':
    search_trazabilidad()
