import re
import urllib.request
import sys
from pathlib import Path
import socket

socket.setdefaulttimeout(10) # Evitar cuelgues

sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS

def get_sheet_tabs(sheet_id):
    url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            html = r.read().decode('utf-8', errors='replace')
        tabs = re.findall(r'items\.push\(\{name:\s*"([^"]+)"', html)
        result = []
        for t in tabs:
            t_clean = t.replace('\\"', '"').replace('\\\\', '\\').strip()
            if t_clean not in result:
                result.append(t_clean)
        return result
    except Exception as e:
        return [f"ERROR: {e}"]

for label in ["RC.CC.02", "RC.CC.13"]:
    sid = RC_CC_SHEETS.get(label)
    tabs = get_sheet_tabs(sid)
    print(f"{label} (id: {sid[:15]}...) -> Pestañas ({len(tabs)}): {tabs[:10]}")
