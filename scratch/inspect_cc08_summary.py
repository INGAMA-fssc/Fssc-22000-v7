import json

def inspect():
    with open('scratch/audit_real_parsers_results.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    tabs = data.get('RC.CC.08', [])
    print("=== RC.CC.08 TABS DETAIL ===")
    for t in tabs[:5]:
        print(f"Tab {t['tab_name']}: has_real_data={t['has_real_data']} | summary={t['summary']}")

if __name__ == '__main__':
    inspect()
