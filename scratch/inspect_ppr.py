import urllib.request
import re
import sys
import json
import sqlite3
import datetime
from pathlib import Path

# Adjust path to import sheets_config
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
import sheets_config

sys.stdout.reconfigure(encoding='utf-8')

def fetch_text(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=15) as response:
        return response.read().decode('utf-8', 'ignore')

def get_tabs(sheet_id):
    html = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview')
    pattern = re.compile(r'items\.push\(\{name: "([^"]+)", pageUrl: "[^"]+", gid: "([^"]+)"')
    tabs = []
    for name, gid in pattern.findall(html):
        tabs.append({'name': name, 'gid': gid})
    return tabs

DATE_PATTERN = re.compile(r'(?<!\d)(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})(?!\d)')

def parse_date_value(day, month, year):
    day_i = int(day)
    month_i = int(month)
    year_i = int(year)
    if year_i < 100:
        year_i += 2000
    try:
        parsed = datetime.date(year_i, month_i, day_i)
        return parsed
    except ValueError:
        return None

def find_latest_date_in_text(text):
    latest = None
    for match in DATE_PATTERN.finditer(text):
        parsed = parse_date_value(match.group(1), match.group(2), match.group(3))
        if parsed:
            if latest is None or parsed > latest:
                latest = parsed
    return latest

def main():
    print("=== INSPECTING GOOGLE SHEETS PPR ===")
    ppr_results = {}
    for name, sheet_id in sheets_config.PPR_SHEETS.items():
        print(f"Fetching {name}...")
        try:
            tabs = get_tabs(sheet_id)
            print(f"  Found {len(tabs)} tabs: {[t['name'] for t in tabs[:5]]}")
            
            # Let's inspect the latest tab and try to find the latest date
            latest_tab = tabs[-1] if tabs else None
            latest_date_found = None
            if latest_tab:
                # Fetch CSV or HTML of the tab to look for dates
                tab_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={latest_tab['gid']}"
                tab_csv = fetch_text(tab_url)
                latest_date_found = find_latest_date_in_text(tab_csv)
                
            ppr_results[name] = {
                'sheet_id': sheet_id,
                'tabs_count': len(tabs),
                'latest_tab': latest_tab['name'] if latest_tab else 'N/A',
                'latest_date': latest_date_found.strftime('%d-%m-%Y') if latest_date_found else 'SIN FECHA'
            }
        except Exception as e:
            print(f"  Error fetching {name}: {e}")
            ppr_results[name] = {'error': str(e)}

    print("\n=== PPR RESULTS ===")
    print(json.dumps(ppr_results, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
