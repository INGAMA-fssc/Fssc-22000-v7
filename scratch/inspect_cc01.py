import json

def inspect_cc01():
    with open('scratch/audit_real_parsers_results.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    cc01_tabs = data.get('RC.CC.01', [])
    print(f"=== RC.CC.01 TABS DETAIL ===")
    for t in cc01_tabs:
        print(f"Tab index {t['tab_index']}: {t['tab_name']} -> lot: {t['detected_lot']} | has_real_data: {t['has_real_data']} | summary: {t['summary']}")

if __name__ == '__main__':
    inspect_cc01()
