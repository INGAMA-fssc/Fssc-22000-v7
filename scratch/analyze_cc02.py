import json

def analyze_cc02():
    with open('scratch/audit_real_parsers_results.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    cc02_tabs = data.get('RC.CC.02', [])
    print(f"=== RC.CC.02 TAB AUDIT ({len(cc02_tabs)} tabs) ===")
    
    # We will print details for each tab: index, name, mapped lot, has_real_data, and summary
    for t in cc02_tabs:
        index = t['tab_index']
        name = t['tab_name']
        lot = t['detected_lot']
        has_data = t['has_real_data']
        summary = t['summary']
        
        # If it has data or if it's mapped to a suspicious lot, let's look at it.
        # We want to print all of them to understand exactly what is happening in the sheet.
        print(f"Tab {index:02d}: {name:<12} -> Mapped to: {str(lot):<12} | Has real data: {has_data} | Summary: {summary}")

if __name__ == '__main__':
    analyze_cc02()
