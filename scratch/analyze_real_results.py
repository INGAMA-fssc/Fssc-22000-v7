import json
from collections import defaultdict

def analyze():
    with open('scratch/audit_real_parsers_results.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    print("==================================================")
    print("      PARSER-BASED REAL DATA AUDIT REPORT")
    print("==================================================")
    
    total_tabs = 0
    total_with_data = 0
    
    for code in sorted(data.keys()):
        tabs = data[code]
        print(f"\n[{code}] - Total tabs: {len(tabs)}")
        
        # Group by detected_lot
        lot_data_status = defaultdict(list)
        for t in tabs:
            lot = t['detected_lot']
            if not lot:
                lot = f"[UNMAPPED: {t['tab_name']}]"
            lot_data_status[lot].append(t['has_real_data'])
            total_tabs += 1
            if t['has_real_data']:
                total_with_data += 1
                
        # Analyze data presence per lot
        real_lots = []
        empty_lots = []
        for lot, statuses in lot_data_status.items():
            if any(statuses):
                real_lots.append((lot, sum(statuses), len(statuses)))
            else:
                empty_lots.append((lot, len(statuses)))
                
        print(f"  * Lots WITH REAL DATA ({len(real_lots)}):")
        for lot, data_count, tab_count in sorted(real_lots):
            print(f"    - {lot:<15} (Real data in {data_count}/{tab_count} tabs)")
            
        print(f"  * Lots WITH NO DATA / EMPTY ({len(empty_lots)}):")
        for lot, tab_count in sorted(empty_lots):
            print(f"    - {lot:<15} (All {tab_count} tabs are empty/template)")
            
    print("\n==================================================")
    print(f"Summary: {total_with_data}/{total_tabs} total tabs have real data.")
    print("==================================================")

if __name__ == '__main__':
    analyze()
