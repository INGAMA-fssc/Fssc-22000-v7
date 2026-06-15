import urllib.request
import re
import json
import sys
import time
from pathlib import Path
from html.parser import HTMLParser

sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS

# Exclude RC.CC.16 as it's an alias for RC.CC.14
SHEETS = {k: v for k, v in RC_CC_SHEETS.items() if k != "RC.CC.16"}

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

def log_progress(msg):
    timestamp = time.strftime('%H:%M:%S')
    line = f"[{timestamp}] {msg}\n"
    print(line, end='', flush=True)
    with open('scratch/audit_progress.log', 'a', encoding='utf-8') as f:
        f.write(line)

def fetch_text(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=15) as response:
                return response.read().decode('utf-8', 'ignore')
        except Exception as e:
            if attempt == 2:
                return f"ERROR: {e}"
            time.sleep(1)
    return "ERROR: unknown"

def get_tabs(sheet_id):
    text = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview')
    if text.startswith("ERROR"):
        return []
    pattern = re.compile(r'items\.push\(\{name: "([^"]+)", pageUrl: "([^"]+)", gid: "([^"]+)"')
    tabs = []
    for name, page_url, gid in pattern.findall(text):
        tabs.append({
            'name': name,
            'gid': gid
        })
    return tabs

def get_table(sheet_id, gid):
    text = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:html&gid={gid}')
    if text.startswith("ERROR"):
        return []
    parser = TableParser()
    parser.feed(text)
    return parser.tables[0] if parser.tables else []

def to_float(value):
    text = str(value).strip().replace('%', '').replace(',', '.')
    text = text.replace('<', '').replace('>', '').replace('~', '')
    if not text:
        return None
    sci = re.search(r'([0-9]+(?:\.[0-9]+)?)\s*[xX]\s*10\^(\-?[0-9]+)', text)
    if sci:
        base = float(sci.group(1))
        exp = int(sci.group(2))
        return base * (10 ** exp)
    text = re.sub(r'[^0-9.\-]', '', text)
    if text.count('.') > 1:
        parts = text.split('.')
        text = ''.join(parts[:-1]) + '.' + parts[-1]
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None

def normalize_text(value):
    import unicodedata
    text = str(value or '').strip().upper()
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r'[^A-Z0-9]+', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def pll_number(tab_name):
    normalized = normalize_text(tab_name)
    match = re.search(r'PLL\s*0*(\d+)', normalized)
    if not match and re.fullmatch(r'\d+', normalized):
        match = re.match(r'(\d+)', normalized)
    if not match:
        return None
    return int(match.group(1))

def _lot_from_rows(rows):
    for row in rows[:15]:
        for cell in row:
            s = str(cell).strip().upper()
            if 'ORG. 01' in s:             return 'AA 01-26'
            if 'ORG. 02' in s:             return 'AA 02-26'
            if 'ORG. 03' in s:             return 'BSI 01'
            if 'BSI 01' in s or 'BSI01' in s: return 'BSI 01'
            if 'RG.02-CV' in s or 'RG 02-CV' in s: return 'RG 02-CV'
            if 'RG.01-CV' in s or 'RG 01-CV' in s: return 'RG 01-CV'
            if 'DA 01-CV' in s or 'DA.01-CV' in s: return 'DA 01-CV'
            if 'DA 02-CV' in s or 'DA.02-CV' in s: return 'DA 02-CV'
            if 'RE 01-CV' in s or 'RE.01-CV' in s: return 'RE 01-CV'
            if 'AA 01-26' in s:            return 'AA 01-26'
            if 'AA 02-26' in s:            return 'AA 02-26'
            if 'AA 03-26' in s:            return 'AA 03-26'
            if 'FV 01-CV' in s or 'FV.01-CV' in s: return 'FV 01-CV'
            if 'RG 03-CV' in s or 'RG.03-CV' in s: return 'RG 03-CV'
            if 'RG 04-CV' in s or 'RG.04-CV' in s: return 'RG 04-CV'
    return None

def canonical_tab_name(tab_name):
    name = normalize_text(tab_name)
    compact = re.sub(r'[^A-Z0-9]', '', str(tab_name or '').upper())
    if re.search(r'\bRG\s*01\s*CV\b', name) or 'RG01CV' in compact:
        return 'RG 01-CV'
    if re.search(r'\bRG\s*02\s*CV\b', name) or 'RG02CV' in compact:
        return 'RG 02-CV'
    if re.search(r'\bRG\s*03\s*CV\b', name) or 'RG03CV' in compact:
        return 'RG 03-CV'
    if re.search(r'\bRG\s*04\s*CV\b', name) or 'RG04CV' in compact:
        return 'RG 04-CV'
    if re.search(r'\bDA\s*01\s*CV\b', name) or 'DA01CV' in compact:
        return 'DA 01-CV'
    if re.search(r'\bDA\s*02\s*CV\b', name) or 'DA02CV' in compact:
        return 'DA 02-CV'
    if re.search(r'\bRE\s*01\s*CV\b', name) or 'RE01CV' in compact:
        return 'RE 01-CV'
    if re.search(r'\bBSI\s*01\b', name) or 'BSI01' in compact:
        return 'BSI 01'
    if re.search(r'\bBSI\s*02\b', name) or 'BSI02' in compact:
        return 'BSI 02-26'
    if re.search(r'\bBSI\s*03\b', name) or 'BSI03' in compact:
        return 'BSI 03-26'
    if re.search(r'\bBSI\s*04\b', name) or 'BSI04' in compact:
        return 'BSI 04-26'
    if re.search(r'\bAA\s*01\s*26\b', name) or 'AA0126' in compact:
        return 'AA 01-26'
    if re.search(r'\bAA\s*02\s*26\b', name) or 'AA0226' in compact:
        return 'AA 02-26'
    if re.search(r'\bAA\s*03\s*26\b', name) or 'AA0326' in compact:
        return 'AA 03-26'
    if re.search(r'\bFV\s*01\s*CV\b', name) or 'FV01CV' in compact:
        return 'FV 01-CV'
    if re.search(r'\bFV\s*02\s*CV\b', name) or 'FV02CV' in compact:
        return 'FV 02-CV'
    if re.search(r'\bBSI\s*05\b', name) or 'BSI05' in compact:
        return 'BSI 05-26'
    if re.search(r'\bRG\s*05\s*CV\b', name) or 'RG05CV' in compact:
        return 'RG 05-CV'
    return None

REFERENCE_TAB_ORDER = [
    'RG 01-CV',
    'RG 02-CV',
    'BSI 01',
    'DA 01-CV',
    'AA 01-26',
    'AA 02-26',
    'RG 03-CV',
    'AA 03-26',
    'RG 04-CV',
    'FV 01-CV',
    'DA 02-CV',
    'RE 01-CV',
    'FV 02-CV',
    'BSI 02-26',
    'BSI 03-26',
    'BSI 04-26',
    'BSI 05-26',
    'RG 05-CV',
]

def group_name(code, tab_name, tab_index=0, rows=None):
    direct_name = canonical_tab_name(tab_name)
    if code in {'RC.CC.01', 'RC.CC.1.1', 'RC.CC.06', 'RC.CC.08', 'RC.CC.09', 'RC.CC.13', 'RC.CC.14', 'RC.CC.17'}:
        if direct_name:
            return direct_name
        if 1 <= tab_index <= len(REFERENCE_TAB_ORDER):
            return REFERENCE_TAB_ORDER[tab_index - 1]
        return direct_name

    if direct_name:
        return direct_name

    if rows is not None:
        row_lot = _lot_from_rows(rows)
        if row_lot:
            return row_lot

    number = pll_number(tab_name)
    if number is None and code == 'RC.CC.07':
        number = tab_index
    if number is None:
        return None
    if number <= 8:         return 'RG 01-CV'
    if number <= 14:        return 'RG 02-CV'
    if number <= 21:        return 'BSI 01'
    if number <= 28:        return 'DA 01-CV'
    if number <= 34:        return 'BSI 01'
    if number <= 40:        return 'RG 03-CV'
    if number <= 47:        return 'RG 04-CV'
    if number <= 55:        return 'FV 01-CV'
    if number <= 60:        return 'DA 02-CV'
    if number <= 65:        return 'RE 01-CV'
    if number <= 70:        return 'BSI 02-26'
    if number <= 75:        return 'BSI 03-26'
    if number <= 82:        return 'FV 02-CV'
    return None

def audit_all():
    # Clear log file
    with open('scratch/audit_progress.log', 'w', encoding='utf-8') as f:
        f.write("=== AUDIT START ===\n")

    audit_results = {}
    for code in sorted(SHEETS.keys()):
        sheet_id = SHEETS[code]
        log_progress(f"Starting {code}...")
        tabs = get_tabs(sheet_id)
        log_progress(f"{code}: Found {len(tabs)} tabs.")
        tabs_details = []
        for index, tab in enumerate(tabs, start=1):
            log_progress(f"  {code}: Fetching tab {index}/{len(tabs)} ({tab['name']})...")
            rows = get_table(sheet_id, tab['gid'])
            lot_name = group_name(code, tab['name'], index, rows=rows)
            
            # Simple check if there are actual values
            start_row = 1
            if code == 'RC.CC.05':
                start_row = 7
            elif code == 'RC.CC.11':
                start_row = 6
                
            data_rows_count = 0
            valid_value_found = False
            for r in rows[start_row:]:
                if not r or len(r) == 0:
                    continue
                non_empty = [c for c in r if str(c or '').strip()]
                if not non_empty:
                    continue
                first_cell = str(r[0] or '').strip()
                if first_cell.isdigit() or (code == 'RC.CC.02' and len(r) > 3 and to_float(r[3]) is not None):
                    data_rows_count += 1
                    valid_value_found = True
                elif code in {'RC.CC.04', 'RC.CC.09'} and len(non_empty) > 2:
                    for val in r:
                        if to_float(val) is not None:
                            valid_value_found = True
                            break
            
            tabs_details.append({
                'tab_name': tab['name'],
                'tab_index': index,
                'detected_lot': lot_name,
                'rows_count': len(rows),
                'data_rows_count': data_rows_count,
                'has_real_data': valid_value_found
            })
        audit_results[code] = tabs_details
        log_progress(f"{code}: Audit finished with {len(tabs_details)} tabs.")
        
        # Save intermediate results
        with open('scratch/full_audit_results.json', 'w', encoding='utf-8') as f:
            json.dump(audit_results, f, ensure_ascii=False, indent=2)

    log_progress("AUDIT COMPLETED!")

if __name__ == '__main__':
    audit_all()
