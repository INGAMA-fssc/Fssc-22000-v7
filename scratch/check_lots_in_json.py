import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open('PPRo/aggregates_by_tab_generated.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("Lots present in aggregates_by_tab_generated.json:")
print(list(data.keys()))

print("\nDetail for 'RC.CC.02' across all lots:")
for lot, registers in data.items():
    if "RC.CC.02" in registers:
        reg_data = registers["RC.CC.02"]
        print(f"Lot {lot}: muestras={reg_data.get('muestras')}, controles={list(reg_data.get('controles', {}).keys())}")
    else:
        print(f"Lot {lot}: 'RC.CC.02' not present")
