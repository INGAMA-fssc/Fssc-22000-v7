import sys, os, codecs
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table

tabs = get_tabs(SHEETS['RC.CC.01'])
for i in range(8, 18):
    tab = tabs[i]
    rows = get_table(SHEETS['RC.CC.01'], tab['gid'])
    print(f"\n--- Tab {i+1}: {tab['name']} ---")
    for row in rows[:10]:
        non_empty = [(j, str(c).strip()) for j, c in enumerate(row) if str(c).strip()]
        if non_empty:
            print(non_empty)
