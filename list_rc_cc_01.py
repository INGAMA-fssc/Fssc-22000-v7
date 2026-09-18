import sys, os, codecs
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs

tabs = get_tabs(SHEETS['RC.CC.01'])
print('Total tabs in RC.CC.01:', len(tabs))
for i, tab in enumerate(tabs):
    print(f"{i+1}: {tab['name']}")
