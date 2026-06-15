import urllib.request
import re
import json
import sys
from pathlib import Path

# Add parent dir to path to import sheets_config
sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS

def fetch_text(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return response.read().decode('utf-8', 'ignore')
    except Exception as e:
        return f"ERROR: {e}"

def get_tabs(sheet_id):
    text = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview')
    if text.startswith("ERROR"):
        print(text)
        return []
    pattern = re.compile(r'items\.push\(\{name: "([^"]+)", pageUrl: "([^"]+)", gid: "([^"]+)"')
    tabs = []
    for name, page_url, gid in pattern.findall(text):
        tabs.append({
            'name': name,
            'gid': gid
        })
    return tabs

def audit_sheet(code):
    sheet_id = RC_CC_SHEETS[code]
    print(f"\n=== Auditing {code} (ID: {sheet_id}) ===")
    tabs = get_tabs(sheet_id)
    print(f"Found {len(tabs)} tabs:")
    for t in tabs:
        print(f" - {t['name']} (gid: {t['gid']})")

if __name__ == '__main__':
    audit_sheet('RC.CC.02')
