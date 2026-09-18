import sys, os, codecs, re
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table

tabs = get_tabs(SHEETS['RC.CC.05'])
for i in range(55, min(108, len(tabs))):
    tab = tabs[i]
    rows = get_table(SHEETS['RC.CC.05'], tab['gid'])
    date = ''
    if len(rows) > 4 and len(rows[4]) > 15:
        date = str(rows[4][15]).strip()
    print(f"Tab {i+1}: {date}")
