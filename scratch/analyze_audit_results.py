import json
from pathlib import Path

def analyze():
    with open('scratch/full_audit_results.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    print("=== SUMMARY OF REAL DATA DETECTED ===")
    for code in sorted(data.keys()):
        tabs = data[code]
        # Group by detected_lot and check if they have real data
        real_lots = set()
        all_lots_with_data_status = {}
        for tab in tabs:
            lot = tab['detected_lot']
            if not lot:
                lot = f"[UNMAPPED: {tab['tab_name']}]"
            has_data = tab['has_real_data']
            if lot not in all_lots_with_data_status:
                all_lots_with_data_status[lot] = False
            if has_data:
                all_lots_with_data_status[lot] = True
                real_lots.add(lot)
                
        print(f"\n{code}:")
        print(f"  All mapped lots in sheet: {sorted(all_lots_with_data_status.keys())}")
        print(f"  Lots WITH ACTUAL DATA:    {sorted(list(real_lots))}")
        # Identify lots that are in the sheet but have NO data (fictitious/empty)
        empty_lots = [l for l, has_d in all_lots_with_data_status.items() if not has_d]
        print(f"  Lots WITH NO DATA:        {sorted(empty_lots)}")

if __name__ == '__main__':
    analyze()
