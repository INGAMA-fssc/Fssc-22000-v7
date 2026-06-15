import json

def inspect_cc09():
    with open('scratch/audit_real_parsers_results.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    cc09_tabs = data.get('RC.CC.09', [])
    print(f"=== RC.CC.09 TABS DETAIL ===")
    for t in cc09_tabs:
        print(f"Tab index {t['tab_index']}: {t['tab_name']} -> lot: {t['detected_lot']} | has_real_data: {t['has_real_data']} | summary: {t['summary']}")

if __name__ == '__main__':
    inspect_cc09()
