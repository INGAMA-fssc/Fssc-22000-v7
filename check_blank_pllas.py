
import sys, os, codecs, json, re
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table

tabs = get_tabs(SHEETS['RC.CC.04'])
for idx in range(55, 66):
    tab = tabs[idx]
    rows = get_table(SHEETS['RC.CC.04'], tab['gid'])
    found = False
    for r_idx, row in enumerate(rows[:15]):
        for c_idx, cell in enumerate(row):
            s = str(cell).strip()
            if s and re.search(r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}', s):
                tab_name = tab['name']
                print('PLL ' + tab_name + ' Row ' + str(r_idx+1) + ' Col ' + str(c_idx+1) + ': ' + s)
                found = True
                break
        if found:
            break
    if not found:
        print('PLL ' + tab['name'] + ': NO DATE FOUND IN 15 ROWS')
