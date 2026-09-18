import sys
import os
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))

from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table

tabs_04 = get_tabs(SHEETS['RC.CC.04'])
for i, tab in enumerate(tabs_04):
    print(f"Tab {i+1}: {tab['name']}")
    rows = get_table(SHEETS['RC.CC.04'], tab['gid'])
    found = False
    for r in rows[:15]:
        for c in r:
            s = str(c).strip().upper()
            if 'ORG' in s or 'CONV' in s or 'IA' in s or 'RG' in s or 'DA' in s or 'BSI' in s or 'AA' in s:
                print(f"   Row matched: {s}")
                found = True
    if not found:
        print("   No lot identifier found in first 15 rows")
