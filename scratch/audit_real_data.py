import sys
from pathlib import Path
import json
import urllib.request
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from html.parser import HTMLParser

sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import (
    SHEETS, group_name,
    parse_rc_cc_01, parse_rc_cc_011, parse_rc_cc_02, parse_rc_cc_04,
    parse_rc_cc_05, parse_rc_cc_06, parse_rc_cc_07, parse_rc_cc_08,
    parse_rc_cc_09, parse_rc_cc_11, parse_rc_cc_13, parse_rc_cc_14,
    parse_rc_cc_17
)

PARSERS = {
    'RC.CC.01': parse_rc_cc_01,
    'RC.CC.1.1': parse_rc_cc_011,
    'RC.CC.02': parse_rc_cc_02,
    'RC.CC.04': parse_rc_cc_04,
    'RC.CC.05': parse_rc_cc_05,
    'RC.CC.06': parse_rc_cc_06,
    'RC.CC.07': parse_rc_cc_07,
    'RC.CC.08': parse_rc_cc_08,
    'RC.CC.09': parse_rc_cc_09,
    'RC.CC.11': parse_rc_cc_11,
    'RC.CC.13': parse_rc_cc_13,
    'RC.CC.14': parse_rc_cc_14,
    'RC.CC.17': parse_rc_cc_17,
}

class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self._in_td = False
        self._in_th = False
        self._in_tr = False
        self._table = None
        self._row = None
        self._cell = []

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self._table = []
        elif tag == 'tr' and self._table is not None:
            self._in_tr = True
            self._row = []
        elif tag in ('td', 'th') and self._in_tr:
            self._in_td = tag == 'td'
            self._in_th = tag == 'th'
            self._cell = []
        elif tag == 'br' and (self._in_td or self._in_th):
            self._cell.append(' ')

    def handle_endtag(self, tag):
        if tag in ('td', 'th') and (self._in_td or self._in_th):
            value = ''.join(self._cell).replace('\xa0', ' ')
            value = re.sub(r'\s+', ' ', value).strip()
            self._row.append(value)
            self._in_td = False
            self._in_th = False
            self._cell = []
        elif tag == 'tr' and self._in_tr:
            if self._row and any(cell for cell in self._row):
                self._table.append(self._row)
            self._row = None
            self._in_tr = False
        elif tag == 'table' and self._table is not None:
            self.tables.append(self._table)
            self._table = None

    def handle_data(self, data):
        if self._in_td or self._in_th:
            self._cell.append(data)

def fetch_text(url):
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req, timeout=8) as response:
                return response.read().decode('utf-8', 'ignore')
        except Exception as e:
            if attempt == 3:
                return f"ERROR: {e}"
            time.sleep(0.5)
    return "ERROR: unknown"

def get_tabs(sheet_id):
    text = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview')
    if text.startswith("ERROR"):
        print(f"Error fetching tabs: {text}")
        return []
    pattern = re.compile(r'items\.push\(\{name: "([^"]+)", pageUrl: "([^"]+)", gid: "([^"]+)"')
    tabs = []
    for name, page_url, gid in pattern.findall(text):
        tabs.append({
            'name': name,
            'gid': gid
        })
    return tabs

def get_table_data(sheet_id, gid):
    text = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:html&gid={gid}')
    if text.startswith("ERROR"):
        return []
    parser = TableParser()
    parser.feed(text)
    return parser.tables[0] if parser.tables else []

def is_valid_payload(summary):
    for k, v in summary.items():
        if isinstance(v, dict):
            if v.get('valor') is not None:
                # Also verify if the hist array has non-zero values if appropriate,
                # but typically if valor is not None, it's valid.
                return True
        elif v is not None:
            if isinstance(v, str):
                if v not in {'NO REGISTRA', 'SIN FECHA', 'AUSENTE'}:
                    return True
            else:
                return True
    return False

def audit_tab(code, sheet_id, tab, index, parser):
    try:
        rows = get_table_data(sheet_id, tab['gid'])
        if not rows:
            return {
                'tab_name': tab['name'],
                'tab_index': index,
                'detected_lot': None,
                'summary': {},
                'has_real_data': False,
                'status': 'empty_rows'
            }
        lot_name = group_name(code, tab['name'], index, rows=rows)
        summary = parser(rows)
        has_data = is_valid_payload(summary)
        return {
            'tab_name': tab['name'],
            'tab_index': index,
            'detected_lot': lot_name,
            'summary': summary,
            'has_real_data': has_data,
            'status': 'ok'
        }
    except Exception as e:
        return {
            'tab_name': tab['name'],
            'tab_index': index,
            'detected_lot': None,
            'summary': {},
            'has_real_data': False,
            'status': f'error: {e}'
        }

def audit_real_data():
    results = {}
    
    # First, fetch all tabs for all sheets
    all_tasks = []
    print("Fetching tabs for all sheets...")
    sheet_tabs = {}
    for code in sorted(PARSERS.keys()):
        sheet_id = SHEETS[code]
        tabs = get_tabs(sheet_id)
        print(f"Sheet {code}: found {len(tabs)} tabs.")
        sheet_tabs[code] = tabs

    # Execute tab auditing concurrently using ThreadPoolExecutor
    print("Auditing all tabs concurrently...")
    with ThreadPoolExecutor(max_workers=25) as executor:
        futures = {}
        for code, parser in PARSERS.items():
            sheet_id = SHEETS[code]
            tabs = sheet_tabs.get(code, [])
            for index, tab in enumerate(tabs, start=1):
                f = executor.submit(audit_tab, code, sheet_id, tab, index, parser)
                futures[f] = (code, tab['name'])

        completed_count = 0
        total_tabs = len(futures)
        for f in as_completed(futures):
            code, tab_name = futures[f]
            res = f.result()
            if code not in results:
                results[code] = []
            results[code].append(res)
            completed_count += 1
            if completed_count % 25 == 0 or completed_count == total_tabs:
                print(f"Progress: {completed_count}/{total_tabs} tabs completed.")

    # Sort results in each sheet by tab_index to preserve original order
    for code in results:
        results[code].sort(key=lambda x: x['tab_index'])

    with open('scratch/audit_real_parsers_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("Audit with real parsers completed successfully!")

if __name__ == '__main__':
    audit_real_data()
