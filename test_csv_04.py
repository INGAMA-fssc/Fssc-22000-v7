import sys, os, urllib.request, ssl
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

sheet_id = SHEETS['RC.CC.04']
tabs = get_tabs(sheet_id)
plla = next(t for t in tabs if '56' in t['name'])
url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={plla['gid']}"
req = urllib.request.Request(url)
with urllib.request.urlopen(req, context=ctx) as r:
    lines = r.read().decode('utf-8').split('\n')
for i, line in enumerate(lines[:10]):
    print(f'{i}: {line.strip()}')
