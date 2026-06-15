import json

def find():
    with open('Produccion/produccion_aggregates_generated.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Let's inspect the tabs of Sistema_Trazabilidad_2026
    traz = data.get('Sistema_Trazabilidad_2026', {})
    by_tab = traz.get('byTab', {})
    
    print("=== Unique tabs in Sistema_Trazabilidad_2026 ===")
    for tab_name, tab_data in list(by_tab.items())[:3]:
        print(f"Tab: {tab_name}, keys={list(tab_data.keys())}")
        if 'rows' in tab_data:
            print(f"  rows type={type(tab_data['rows'])}")
            if isinstance(tab_data['rows'], list):
                print(f"  sample rows={tab_data['rows'][:2]}")
            else:
                print(f"  rows={tab_data['rows']}")

if __name__ == '__main__':
    find()
