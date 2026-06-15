import sys
from pathlib import Path
import json
import re
import urllib.request
from html.parser import HTMLParser

sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS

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
    with urllib.request.urlopen(url, timeout=15) as response:
        return response.read().decode('utf-8', 'ignore')

def get_tabs(sheet_id):
    text = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview')
    pattern = re.compile(r'items\.push\(\{name: "([^"]+)", pageUrl: "([^"]+)", gid: "([^"]+)"')
    return [{'name': name, 'gid': gid} for name, _, gid in pattern.findall(text)]

def get_table(sheet_id, gid):
    text = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:html&gid={gid}')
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

def new_parse_rc_cc_09(rows):
    map_values = {
        'aflatoxina b1': None,
        'total aflatoxinas': None,
        'humedad': None,
        'total bacterias': None,
        'e. coli': 'AUSENTE',
        'salmonella': 'AUSENTE',
    }
    for row in rows:
        if not row or len(row) < 1:
            continue
            
        # Detect offset: if col 0 is empty but col 1 contains text, shift by 1 column
        offset = 0
        col0 = str(row[0] or '').strip()
        col1 = str(row[1] or '').strip() if len(row) > 1 else ''
        if not col0 and col1:
            offset = 1
            
        label_raw = row[offset]
        label = normalize_text(label_raw)
        label_raw_lc = str(label_raw or '').lower()
        
        value_cell = row[4 + offset] if len(row) > (4 + offset) else ''
        value_num = to_float(value_cell)
        value_txt = normalize_text(value_cell)
        
        # Toxicological/chemical match
        if 'AFLATOXIN' in label and '(B1)' in label_raw_lc:
            map_values['aflatoxina b1'] = value_num
        elif 'TOTAL AFLATOXINS' in label:
            map_values['total aflatoxinas'] = value_num
        elif 'MOISTURE' in label or 'HUMEDAD' in label:
            if value_num is not None:
                map_values['humedad'] = value_num
        elif 'TOTAL BACTERIA' in label or 'TOTAL PLATE COUNT' in label:
            if value_num is not None:
                map_values['total bacterias'] = value_num
        elif 'E COLI' in label:
            if 'ABSENT' in value_txt or 'AUSENTE' in value_txt:
                map_values['e. coli'] = 'AUSENTE'
            elif value_txt:
                map_values['e. coli'] = 'OBSERVAR'
        elif 'SALMONELLA' in label:
            if 'ABSENT' in value_txt or 'AUSENTE' in value_txt:
                map_values['salmonella'] = 'AUSENTE'
            elif value_txt:
                map_values['salmonella'] = 'OBSERVAR'
                
    # Also support parsing Aflatoxinas when they are defined horizontally in row 0
    # (like in RG 02-CV where all toxicological names are in row 0 column 1, and results are in row 0 column 4/5)
    # Let's see: in RG 02-CV, row 0 col 4 has 'RESULT <0,35 <0,08 <0,11 <0,36 <0,90'
    for row in rows:
        if not row:
            continue
        for cell in row:
            cell_s = str(cell).upper()
            if 'RESULT' in cell_s:
                parts = cell_s.split('RESULT')
                if len(parts) > 1:
                    num_parts = re.findall(r'<\s*([0-9.,]+)|([0-9.,]+)', parts[1])
                    nums = []
                    for p in num_parts:
                        val_str = p[0] if p[0] else p[1]
                        val_str = val_str.strip().replace(',', '.')
                        if val_str and val_str not in {'.', ','}:
                            try:
                                nums.append(float(val_str))
                            except ValueError:
                                pass
                    if len(nums) >= 5:
                        map_values['aflatoxina b1'] = nums[0]
                        map_values['total aflatoxinas'] = nums[4]

    return {
        'Aflatoxina B1': map_values['aflatoxina b1'],
        'Total Aflatoxinas': map_values['total aflatoxinas'],
        'Humedad': map_values['humedad'],
        'Total Bacterias': map_values['total bacterias'],
        'E. coli': map_values['e. coli'],
        'Salmonella': map_values['salmonella'],
    }

def test():
    sheet_id = RC_CC_SHEETS['RC.CC.09']
    tabs = get_tabs(sheet_id)
    for index, t in enumerate(tabs, start=1):
        rows = get_table(sheet_id, t['gid'])
        summary = new_parse_rc_cc_09(rows)
        print(f"Tab {t['name']}: {summary}")

if __name__ == '__main__':
    test()
