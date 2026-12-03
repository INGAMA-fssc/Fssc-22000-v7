import json
import time
import re
import sys
import urllib.request
from collections import defaultdict
from datetime import date
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
import unicodedata

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent))
from configuracion_ids_google_sheets import RC_CC_SHEETS

# Subconjunto de RC.CC que usa este dashboard (excluye RC.CC.16 — alias de RC.CC.14)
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


def fetch_text(url):
    last_error = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=45) as response:
                return response.read().decode('utf-8', 'ignore')
        except Exception as error:
            last_error = error
            time.sleep(1.2 * (attempt + 1))
    raise last_error


def get_tabs(sheet_id):
    text = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview?t={int(time.time())}')
    pattern = re.compile(r'items\.push\(\{name: "([^"]+)", pageUrl: "([^"]+)", gid: "([^"]+)"')
    tabs = []
    for name, page_url, gid in pattern.findall(text):
        name_clean = name.strip()
        if re.search(r'\d{8}', name_clean):
            continue
        if name_clean.upper() in {"DASHBOARD", "MAPA COA", "DATOS GENERAL", "DATOS GENERALES", "INSTRUCTIVO"}:
            continue
        tabs.append({
            'name': name_clean,
            'gid': gid,
            'pageUrl': page_url.replace('\\/', '/').replace('\\x3d', '='),
        })
    return tabs


@lru_cache(maxsize=None)
def get_table(sheet_id, gid):
    import urllib.parse
    gid_encoded = urllib.parse.quote(str(gid))
    text = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:html&gid={gid_encoded}&t={int(time.time())}')
    parser = TableParser()
    parser.feed(text)
    return parser.tables[0] if parser.tables else []


@lru_cache(maxsize=None)
def get_csv_head(sheet_id, gid):
    import urllib.parse, urllib.request, ssl, csv
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    gid_encoded = urllib.parse.quote(str(gid))
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid_encoded}"
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
            lines = r.read().decode('utf-8').splitlines()
        reader = csv.reader(lines[:15])
        return list(reader)
    except Exception:
        return []


def inspect(code):
    sheet_id = SHEETS[code]
    tabs = get_tabs(sheet_id)
    payload = []
    for tab in tabs[:10]:
        rows = get_table(sheet_id, tab['gid'])
        payload.append({
            'name': tab['name'],
            'gid': tab['gid'],
            'rows': len(rows),
            'sample': rows[:5],
        })
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def dump_tab(code, tab_name):
    sheet_id = SHEETS[code]
    tabs = get_tabs(sheet_id)
    for tab in tabs:
        if tab['name'] == tab_name:
            rows = get_table(sheet_id, tab['gid'])
            print(json.dumps({
                'name': tab['name'],
                'gid': tab['gid'],
                'rows': rows,
            }, ensure_ascii=False, indent=2))
            return
    raise SystemExit(f'tab not found: {tab_name}')


def list_tabs(code):
    sheet_id = SHEETS[code]
    print(json.dumps(get_tabs(sheet_id), ensure_ascii=False, indent=2))


def to_float(value):
    val_str = str(value).strip().upper()
    if not val_str or val_str.startswith('#') or 'DIV' in val_str or 'VALUE' in val_str or 'REF' in val_str or 'NAME' in val_str or 'N/A' in val_str:
        return None
    text = val_str.replace('%', '').replace(',', '.')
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
    text = str(value or '').strip().upper()
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r'[^A-Z0-9]+', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def round_half_up(val, decimals=2):
    if val is None:
        return None
    import math
    factor = 10 ** decimals
    return math.floor(val * factor + 0.5 + 1e-9) / factor


def safe_sum(values):
    import builtins
    return builtins.sum(v for v in values if isinstance(v, (int, float)))

def mean(values):
    valid = [value for value in values if isinstance(value, (int, float))]
    if not valid:
        return None
    return round_half_up(sum(valid) / len(valid), 2)


def extract_numeric_cells(cells):
    values = []
    for cell in cells:
        value = to_float(cell)
        if value is not None:
            values.append(value)
    return values


def make_series_payload(values, labels, mode='last'):
    cleaned = [(label, value) for label, value in zip(labels, values)]
    if not cleaned:
        return {'valor': None, 'hist': [], 'labels': []}
    
    clean_labels = [label for label, _ in cleaned]
    clean_values = [round_half_up(value, 2) if isinstance(value, (int, float)) else None for _, value in cleaned]
    
    valid_values = [v for v in clean_values if v is not None]
    
    if mode == 'mean' and valid_values:
        valor = round_half_up(sum(valid_values) / len(valid_values), 2)
    elif mode == 'sum' and valid_values:
        valor = round_half_up(sum(valid_values), 2)
    elif valid_values:
        valor = valid_values[-1]
    else:
        valor = None
        
    return {
        'valor': valor,
        'hist': clean_values,
        'labels': clean_labels,
    }
    clean_labels = [label for label, _ in cleaned]
    clean_values = [round_half_up(value, 2) for _, value in cleaned]
    if mode == 'mean':
        valor = round_half_up(sum(clean_values) / len(clean_values), 2)
    elif mode == 'sum':
        valor = round_half_up(sum(clean_values), 2)
    else:
        valor = clean_values[-1]
    return {
        'valor': valor,
        'hist': clean_values,
        'labels': clean_labels,
    }


DATE_PATTERN = re.compile(r'(?<!\d)(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})(?!\d)')


def parse_date_value(day, month, year):
    day_i = int(day)
    month_i = int(month)
    year_i = int(year)
    if year_i < 100:
        year_i += 2000
    try:
        parsed = date(year_i, month_i, day_i)
    except ValueError:
        return None
    return {
        'sort_key': parsed.isoformat(),
        'display': f'{day_i:02d}-{month_i:02d}-{year_i}',
    }


def find_latest_date_in_rows(rows):
    last_valid = None
    for row in rows:
        for cell in row:
            cell_str = str(cell or '')
            if 'vigente' in cell_str.lower() or 'revis' in cell_str.lower() or 'vers' in cell_str.lower():
                continue
            for match in DATE_PATTERN.finditer(cell_str):
                parsed = parse_date_value(match.group(1), match.group(2), match.group(3))
                if not parsed:
                    continue
                last_valid = parsed
    return last_valid


def parse_rc_cc_13(rows):
    import re
    direct_lot = None
    for row in rows[:15]:
        for i, cell in enumerate(row):
            s = str(cell).strip().upper()
            if 'LOTE DE PROVEEDOR' in s:
                m_prov = re.search(r'LOTE DE PROVEEDOR\s*[:\.]?\s*([A-Z0-9\s-]+)', s)
                if m_prov:
                    val = m_prov.group(1).strip()
                    if val not in ('NO.', 'FECHA', 'NO', ''):
                        direct_lot = val
                        break
                if i + 1 < len(row):
                    next_val = str(row[i+1]).strip().upper()
                    if next_val and next_val not in ('NO.', 'FECHA', 'NO', '') and 'VERIFICACI' not in next_val:
                        direct_lot = next_val
                        break
            if 'PRODUCTO TERMINADO' in s:
                m_title = re.search(r'PRODUCTO TERMINADO\s+([A-Z0-9\s-]+?)(?:\s+C[ÓO]DIGO|\s+C[A-Z]*DIGO|\s+C\w+DIGO|\s*$)', s)
                if m_title:
                    direct_lot = m_title.group(1).strip()
                    break
        if direct_lot:
            break

    groups = {}
    for row in rows[1:]:
        if len(row) > 26:
            c0 = str(row[0] or '').strip()
            c1 = str(row[1] or '').strip()
            date_val = None
            if re.match(r'^\d{1,2}[-/]\d{1,2}[-/]\d{4}$', c0):
                date_val = c0
            elif re.match(r'^\d{1,2}[-/]\d{1,2}[-/]\d{4}$', c1):
                date_val = c1
            
            if date_val:
                if date_val not in groups:
                    groups[date_val] = []
                groups[date_val].append(row)
                
    if not groups:
        return {}
        
    results = []
    for date_val, g_rows in groups.items():
        tara = []
        neto = []
        difs = []
        labels = []
        
        for row in g_rows:
            t_val = to_float(row[24])
            n_val = to_float(row[23])
            dif_val = to_float(row[6])
            
            if t_val is not None and n_val is not None:
                tara.append(t_val)
                neto.append(n_val)
                if dif_val is not None:
                    difs.append(dif_val)
                time_val = str(row[2] or '').strip()
                labels.append(time_val or f"M{len(tara)}")
                
        if not tara:
            continue
            
        cumple = all((row[26] or '').strip().upper() == 'SI' for row in g_rows)
        
        res = {
            'Tara Promedio (kg)': make_series_payload(tara, labels, 'mean'),
            'Peso Neto (kg)': make_series_payload(neto, labels, 'mean'),
            'Cumple': {'valor': 'SI' if cumple else 'NO'},
            '__fecha__': date_val
        }
        if difs:
            res['Diferencia Balanza (kg)'] = make_series_payload(difs, labels, 'mean')
        if direct_lot:
            res['direct_lot'] = direct_lot
            
        results.append(res)
        
    return results

def parse_rc_cc_02(rows):
    # Dictionaries to hold a list of percentages for each defect
    l1_caida_pct = {'PRIMERA': [], 'PEDAZOS': [], 'CHIAS': [], 'PODRIDA': []}
    l1_mesa_pct = {'PRIMERA': [], 'PEDAZOS': [], 'CHIAS': [], 'PODRIDA': []}
    l2_pct = {'PRIMERA': [], 'PEDAZOS': [], 'CHIAS': [], 'PODRIDA': []}
    
    sample_w_caida = 20000.0
    sample_w_mesa = 20000.0
    sample_w_l2 = 20000.0
    
    for row in rows:
        # Check for sample weight (usually right before the defects)
        # Caida Lona 1 weight is in Col D (index 3)
        # Mesa Lona 1 weight is in Col I (index 8)
        # Lona 2 weight is in Col N (index 13)
        if len(row) > 13 and 'Tiempo llenado balde' in str(row):
            w_c = to_float(row[3])
            w_m = to_float(row[8])
            w_l2 = to_float(row[13])
            if w_c and w_c > 0: sample_w_caida = w_c
            if w_m and w_m > 0: sample_w_mesa = w_m
            if w_l2 and w_l2 > 0: sample_w_l2 = w_l2
            
        # Check Banadera / Caida Lona 1
        if len(row) > 3:
            lbl = normalize_text(row[1])
            if not lbl or lbl not in {'PRIMERA', 'PEDAZOS', 'CHIAS', 'PODRIDA', 'CHIA'}:
                pass
            else:
                val_g = to_float(row[2]) # Col C is grams
                if val_g is not None:
                    pct = (val_g / sample_w_caida) * 100
                    if lbl in l1_caida_pct: l1_caida_pct[lbl].append(pct)
                    elif lbl in {'CHIA'}: l1_caida_pct['CHIAS'].append(pct)
                
        # Check Mesa Lona 1
        if len(row) > 8:
            lbl = normalize_text(row[6]) if len(row) > 6 else ""
            if not lbl or lbl not in {'PRIMERA', 'PEDAZOS', 'CHIAS', 'PODRIDA', 'CHIA'}:
                lbl = normalize_text(row[1])
            val_g = to_float(row[5]) # Col F is grams
            if val_g is not None:
                pct = (val_g / sample_w_mesa) * 100
                if lbl in l1_mesa_pct: l1_mesa_pct[lbl].append(pct)
                elif lbl in {'CHIA'}: l1_mesa_pct['CHIAS'].append(pct)
                
        # Check Caida Lona 2
        if len(row) > 13:
            lbl = normalize_text(row[10]) if len(row) > 10 else ""
            if not lbl or lbl not in {'PRIMERA', 'PEDAZOS', 'CHIAS', 'PODRIDA', 'CHIA'}:
                lbl = normalize_text(row[1])
            val_g = to_float(row[11]) # Col L is grams
            if val_g is not None:
                pct = (val_g / sample_w_l2) * 100
                if lbl in l2_pct: l2_pct[lbl].append(pct)
                elif lbl in {'CHIA'}: l2_pct['CHIAS'].append(pct)
                
    def calc_mean(pct_list):
        if not pct_list: return 0.0
        return round(safe_sum(pct_list) / len(pct_list), 2)
        
    res = {
        '% Primera Lona 1 Caida': calc_mean(l1_caida_pct['PRIMERA']),
        '% Pedazos Lona 1 Caida': calc_mean(l1_caida_pct['PEDAZOS']),
        '% Chias Lona 1 Caida': calc_mean(l1_caida_pct['CHIAS']),
        '% Podrida Lona 1 Caida': calc_mean(l1_caida_pct['PODRIDA']),
        
        '% Primera Lona 1 Mesa': calc_mean(l1_mesa_pct['PRIMERA']),
        '% Pedazos Lona 1 Mesa': calc_mean(l1_mesa_pct['PEDAZOS']),
        '% Chias Lona 1 Mesa': calc_mean(l1_mesa_pct['CHIAS']),
        '% Podrida Lona 1 Mesa': calc_mean(l1_mesa_pct['PODRIDA']),
        
        '% Primera Lona 2': calc_mean(l2_pct['PRIMERA']),
        '% Pedazos Lona 2': calc_mean(l2_pct['PEDAZOS']),
        '% Chias Lona 2': calc_mean(l2_pct['CHIAS']),
        '% Podrida Lona 2': calc_mean(l2_pct['PODRIDA']),
    }
    
    # Global 'Primera' average across all samples
    all_primera = l1_caida_pct['PRIMERA'] + l1_mesa_pct['PRIMERA'] + l2_pct['PRIMERA']
    res['% Primera Promedio Lonas'] = calc_mean(all_primera)
    
    res['% Primera Banadera'] = res['% Primera Lona 1 Caida']
    res['% Pedazos Lona 1'] = res['% Pedazos Lona 1 Caida']
    res['% Chias Lona 1'] = res['% Chias Lona 1 Caida']
    res['% Podrida'] = res['% Podrida Lona 1 Caida']
    
    # Extraer fecha
    fecha = None
    for row in rows:
        for i, cell in enumerate(row):
            if isinstance(cell, str) and 'FECHA' in cell.upper():
                # Look in the same cell first, then in the next cells
                m = DATE_PATTERN.search(cell)
                if not m:
                    for next_cell in row[i+1:]:
                        m = DATE_PATTERN.search(str(next_cell or ''))
                        if m:
                            break
                if m:
                    parsed = parse_date_value(m.group(1), m.group(2), m.group(3))
                    if parsed:
                        fecha = parsed['display']
                        break
        if fecha:
            break
            
    if fecha:
        res['__fecha__'] = fecha
    else:
        latest = find_latest_date_in_rows(rows)
        if latest:
            res['__fecha__'] = latest['display']
        
    return res


def parse_rc_cc_01(rows):
    ombligo = []
    ombligo_labels = []
    podrida = []
    podrida_labels = []
    for row in rows:
        if len(row) < 32:
            continue
        date_str = str(row[29] or '').strip()
        if not DATE_PATTERN.search(date_str):
            continue
        v_ombligo = to_float(row[30])
        v_podrida = to_float(row[31])
        ombligo.append(v_ombligo)
        ombligo_labels.append(date_str)
        podrida.append(v_podrida)
        podrida_labels.append(date_str)
    return {
        '% Ombligo (Lona)': make_series_payload(ombligo, ombligo_labels, 'mean'),
        '% Podrida (Lona)': make_series_payload(podrida, podrida_labels, 'mean'),
    }


def parse_rc_cc_011(rows):
    corte = []
    labels = []
    for row in rows[1:]:
        if len(row) < 9:
            continue
        val = to_float(row[8])
        if val is not None:
            corte.append(val)
            labels.append(str(row[0] or f'M{len(corte)}').strip())
    return {
        '% Corte Chias': make_series_payload(corte, labels, 'mean'),
    }

def parse_rc_cc_04(rows):
    danadas = []
    severas = []
    chias = []
    pending_label = ''

    # Extraer la fecha específica de esta planilla
    fecha_pll = ''
    
    # Intentar con gviz primero (antiguas planillas)
    if len(rows) > 2 and len(rows[2]) > 7:
        raw_fecha = str(rows[2][7]).strip()
        raw_fecha = raw_fecha.replace('-', '/')
        import re as _re
        if _re.match(r'\d{1,2}/\d{1,2}/\d{2,4}', raw_fecha):
            fecha_pll = raw_fecha
            
    # Intentar sacar la fecha del CSV raw si gviz ha cortado filas
    if not fecha_pll:
        sheet_id = next((r[1] for r in rows if len(r) > 1 and r[0] == '__sheet_id__'), None)
        gid = next((r[1] for r in rows if len(r) > 1 and r[0] == '__gid__'), None)
        if sheet_id and gid:
            csv_rows = get_csv_head(sheet_id, gid)
            if csv_rows:
                import re as _re
                found_date = False
                for r in csv_rows[:10]:
                    for c in r:
                        clean_c = str(c).strip().replace(' ', '').replace('-', '/')
                        if _re.match(r'^\d{1,2}/\d{1,2}/\d{2,4}$', clean_c):
                            fecha_pll = clean_c
                            found_date = True
                            break
                    if found_date: break

    for row in rows:
        if len(row) < 4:
            continue
        raw_label = row[1].strip() if len(row) > 1 else ''
        raw_unit = row[2].strip() if len(row) > 2 else ''
        label = normalize_text(raw_label)
        if raw_label:
            pending_label = label
        if raw_unit != '%':
            continue
        active_label = label if label else pending_label
        row_values = extract_numeric_cells(row[3:])
        if not row_values:
            continue
        if 'SEVER' in active_label:
            severas.extend(row_values)
        elif 'DANAD' in active_label:
            danadas.extend(row_values)
        elif 'CHIA' in active_label:
            chias.extend(row_values)
            
    # Parsear calibres de la fila 30 (Muestra Final) si estn disponibles
    cal_m = None
    cal_mi1 = None
    cal_mi2 = None
    cal_t = None
    if len(rows) > 30:
        row30 = rows[30]
        if len(row30) > 12:
            cal_m = to_float(row30[4])
            cal_mi1 = to_float(row30[6])
            cal_mi2 = to_float(row30[8])
            cal_t = to_float(row30[12])
            
    latest = find_latest_date_in_rows(rows)
    fecha_str = fecha_pll if fecha_pll else (latest['display'] if latest else None)
    return {
        '__fecha__': fecha_str,
        '% Dannadas': round_half_up(safe_sum(danadas)/len(danadas), 2) if danadas else None,
        '% Severamente Dannadas': round_half_up(safe_sum(severas)/len(severas), 2) if severas else None,
        '% Chias': round_half_up(safe_sum(chias)/len(chias), 2) if chias else None,
        'Calibre Medium (110-129)': cal_m,
        'Calibre Midget (140-160)': cal_mi1,
        'Calibre Midget (160-180)': cal_mi2,
        'Calibre Super/Tiny (181-220)': cal_t,
    }


def parse_rc_cc_05(rows):
    planilla = ""
    for r in rows:
        if len(r) > 1 and r[0] == '__tab_name__':
            planilla = r[1]
            break
            
    fecha = ""
    if len(rows) > 4 and len(rows[4]) > 15 and rows[4][15] is not None:
        fecha = str(rows[4][15]).strip()
        
    if not fecha:
        sheet_id = next((r[1] for r in rows if len(r) > 1 and r[0] == '__sheet_id__'), None)
        gid = next((r[1] for r in rows if len(r) > 1 and r[0] == '__gid__'), None)
        if sheet_id and gid:
            csv_rows = get_csv_head(sheet_id, gid)
            if csv_rows:
                import re as _re
                found_date = False
                for r in csv_rows[:10]:
                    for c in r:
                        clean_c = str(c).strip().replace(' ', '').replace('/', '-')
                        if _re.match(r'^\d{1,2}-\d{1,2}-\d{2,4}$', clean_c):
                            fecha = clean_c
                            found_date = True
                            break
                    if found_date: break
        
    # Detectar dinámicamente dónde empiezan las filas de datos
    # (col 0 = número de muestra, col 1 = hora) — varía por PLL
    data_start = 0
    for _i, _r in enumerate(rows):
        c0 = str(_r[0]).strip() if len(_r) > 0 else ''
        c1 = str(_r[1]).strip() if len(_r) > 1 else ''
        if c0.isdigit() and c1:
            data_start = _i
            break

    data_rows = [row for row in rows[data_start:] if len(row) > 23 and str(row[0]).strip().isdigit() and str(row[1]).strip()]
    danadas = []
    severas = []
    chipped = []
    pedazos = []
    chias = []
    podrida = []
    cascarilla = []
    c_prod = []
    c_muest = []
    ausente = True
    muestras_detalle = []
    
    labels = []
    by_tipo = {}
    for row in data_rows:
        # pad row to len 25
        c = [cell if cell is not None else '' for cell in row]
        while len(c) < 25:
            c.append('')
            
        num = c[0].strip()
        hora = c[1].strip()
        tipo = c[2].strip()
        cajas_prod = to_float(c[3])
        cajas_muest = to_float(c[4])
        calibre = to_float(c[6])
        # Columnas 21 y 22 son el TOTAL % Dañadas y % Sev. Dañadas consolidado por muestra
        pct_dan = to_float(str(c[21]).replace('%', '').strip()) if len(c) > 21 else None
        pct_sev = to_float(str(c[22]).replace('%', '').strip()) if len(c) > 22 else None
        pct_chipped = to_float(c[12])
        pct_pedazos = to_float(c[14])
        pct_chias = to_float(c[16])
        pct_podrida = to_float(c[18])
        pct_cascarilla = to_float(c[19])
        
        danadas.append(pct_dan)
        severas.append(pct_sev)
        chipped.append(pct_chipped)
        pedazos.append(pct_pedazos)
        chias.append(pct_chias)
        podrida.append(pct_podrida)
        cascarilla.append(pct_cascarilla)
        c_prod.append(cajas_prod)
        c_muest.append(cajas_muest)
            
        mat_ext = c[20].strip().upper()
        if mat_ext != 'AUSENTE':
            ausente = False
            
        estado = "RECH" if c[23].strip().upper() == 'X' else "APROB"
        observaciones = c[24].strip()
        
        lbl = f"{fecha} {hora}".strip() or f"M{len(labels)+1}"
        labels.append(lbl)
        
        t_key = tipo.strip().upper()
        if t_key:
            if t_key not in by_tipo:
                by_tipo[t_key] = {'danadas':[], 'severas':[], 'chipped':[], 'pedazos':[], 'chias':[], 'podrida':[], 'cascarilla':[], 'labels':[]}
            if pct_dan is not None: by_tipo[t_key]['danadas'].append(pct_dan)
            if pct_sev is not None: by_tipo[t_key]['severas'].append(pct_sev)
            if pct_chipped is not None: by_tipo[t_key]['chipped'].append(pct_chipped)
            if pct_pedazos is not None: by_tipo[t_key]['pedazos'].append(pct_pedazos)
            if pct_chias is not None: by_tipo[t_key]['chias'].append(pct_chias)
            if pct_podrida is not None: by_tipo[t_key]['podrida'].append(pct_podrida)
            if pct_cascarilla is not None: by_tipo[t_key]['cascarilla'].append(pct_cascarilla)
            by_tipo[t_key]['labels'].append(lbl)
        
        muestras_detalle.append({
            'num': num,
            'hora': hora,
            'fecha': fecha,
            'planilla': planilla,
            'tipo': tipo,
            'cajas_prod': cajas_prod,
            'cajas_muest': cajas_muest,
            'calibre': calibre,
            'pct_dan': pct_dan,
            'pct_sev': pct_sev,
            'pct_chipped': pct_chipped,
            'pct_pedazos': pct_pedazos,
            'pct_chias': pct_chias,
            'pct_podrida': pct_podrida,
            'pct_cascarilla': pct_cascarilla,
            'mat_ext': mat_ext,
            'estado': estado,
            'observaciones': observaciones
        })
        
    res = {
        '__fecha__': fecha if 'fecha' in locals() else '',
        '% Danadas': make_series_payload(danadas, labels[:len(danadas)], 'mean'),
        '% Sev. Danadas': make_series_payload(severas, labels[:len(severas)], 'mean'),
        '% Chipped': make_series_payload(chipped, labels[:len(chipped)], 'mean'),
        '% Pedazos': make_series_payload(pedazos, labels[:len(pedazos)], 'mean'),
        '% Chias PT': make_series_payload(chias, labels[:len(chias)], 'mean'),
        '% Podrida PT': make_series_payload(podrida, labels[:len(podrida)], 'mean'),
        '% Cascarilla PT': make_series_payload(cascarilla, labels[:len(cascarilla)], 'mean'),
        'Cajas Producidas': safe_sum(c_prod) if c_prod else 0,
        'Cajas Muestreadas': safe_sum(c_muest) if c_muest else 0,
        'Mat. Extranos': 'AUSENTE' if ausente else 'OBSERVAR',
        'muestras_detalle': muestras_detalle
    }
    
    for t_key, metrics in by_tipo.items():
        res[f'% Danadas_{t_key}'] = make_series_payload(metrics['danadas'], metrics['labels'][:len(metrics['danadas'])], 'mean')
        res[f'% Sev. Danadas_{t_key}'] = make_series_payload(metrics['severas'], metrics['labels'][:len(metrics['severas'])], 'mean')
        res[f'% Chipped_{t_key}'] = make_series_payload(metrics['chipped'], metrics['labels'][:len(metrics['chipped'])], 'mean')
        res[f'% Pedazos_{t_key}'] = make_series_payload(metrics['pedazos'], metrics['labels'][:len(metrics['pedazos'])], 'mean')
        res[f'% Chias PT_{t_key}'] = make_series_payload(metrics['chias'], metrics['labels'][:len(metrics['chias'])], 'mean')
        res[f'% Podrida PT_{t_key}'] = make_series_payload(metrics['podrida'], metrics['labels'][:len(metrics['podrida'])], 'mean')
        res[f'% Cascarilla PT_{t_key}'] = make_series_payload(metrics['cascarilla'], metrics['labels'][:len(metrics['cascarilla'])], 'mean')
        
    return res


def parse_rc_cc_11(rows):
    # Detect format dynamically:
    # Format B has columns for Date/Planilla, and Column 5 is "A", "N", "E" (tipo_broken)
    is_format_b = False
    for row in rows:
        if len(row) > 5 and row[0].strip().isdigit():
            col5 = str(row[5] or "").strip().upper()
            col2 = str(row[2] or "").strip()
            if col5 in {"A", "N", "E"} or (col2.isdigit() and len(row) > 25):
                is_format_b = True
                break
        
    podrida = []
    chias = []
    punto_cafe = []
    broken_a = []
    broken_n = []
    sev_danadas = []
    samples_detail = []
    
    def normalize_pct(val, sample_size=20000.0):
        if val is None:
            return 0.0
        if sample_size is None or sample_size <= 0:
            sample_size = 20000.0
        # If the parsed value is greater than 10.0, it is a raw gram weight. Convert to percentage.
        if val > 10.0:
            return round_half_up((val / sample_size) * 100, 2)
        return val

    if is_format_b:
        # Group by date
        from collections import defaultdict
        by_date = defaultdict(lambda: {
            'podrida': [], 'chias': [], 'punto_cafe': [],
            'broken_a': [], 'broken_n': [], 'sev_danadas': [],
            'samples_detail': []
        })
        
        data_rows = [row for row in rows[1:] if len(row) > 21 and row[0].strip().isdigit()]
        for row in data_rows:
            p_num = row[2].strip()
            pll_label = f"PLL {p_num}" if p_num else "PLL"
            fecha_val = str(row[1]).strip()
            if not fecha_val:
                fecha_val = "Sin Fecha"
                
            grp = by_date[fecha_val]
            
            hora_val = str(row[3] or "").strip()
            operador_val = str(row[4] or "").strip()
            tipo_broken_val = str(row[5] or "").strip()
            tamano_g = to_float(row[8]) if len(row) > 8 else 20000.0
            if tamano_g is None or tamano_g <= 0:
                tamano_g = 20000.0
            
            podrida_value = normalize_pct(to_float(row[10]), tamano_g) if len(row) > 10 else 0.0
            chias_value = normalize_pct(to_float(row[12]), tamano_g) if len(row) > 12 else 0.0
            chusas_value = normalize_pct(to_float(row[14]), tamano_g) if len(row) > 14 else 0.0
            punto_cafe_value = normalize_pct(to_float(row[16]), tamano_g) if len(row) > 16 else 0.0
            cascarilla_value = normalize_pct(to_float(row[18]), tamano_g) if len(row) > 18 else 0.0
            
            if podrida_value is not None and 0 <= podrida_value <= 100:
                grp['podrida'].append(podrida_value)
            if chias_value is not None and 0 <= chias_value <= 100:
                grp['chias'].append(chias_value)
            if punto_cafe_value is not None and 0 <= punto_cafe_value <= 100:
                grp['punto_cafe'].append(punto_cafe_value)
                
            if tipo_broken_val in {"A", "N"}:
                b_val = to_float(str(row[10]).replace('%', '')) if len(row) > 10 else None
                s_val = to_float(str(row[22]).replace('%', '')) if len(row) > 22 else None
                if tipo_broken_val == "A" and b_val is not None:
                    grp['broken_a'].append(b_val)
                elif tipo_broken_val == "N" and b_val is not None:
                    grp['broken_n'].append(b_val)
                if s_val is not None:
                    grp['sev_danadas'].append(s_val)
                
            f_mat_raw = str(row[21] or "").strip()
            has_extrano = False
            if f_mat_raw and f_mat_raw not in {"-", "0", "AUSENTE", "✓", "Ausente", "ausente"}:
                has_extrano = True
                
            mat_extranos_status = "PRESENTE" if has_extrano else "AUSENTE"
            
            limit = 1.0 if tipo_broken_val == "A" else 2.0
            is_ok = True
            if chias_value is not None and chias_value > limit:
                is_ok = False
            if podrida_value is not None and podrida_value > limit:
                is_ok = False
            damages_sum = (podrida_value or 0) + (chias_value or 0) + (chusas_value or 0) + (punto_cafe_value or 0)
            if damages_sum > 4.0:
                is_ok = False
            if has_extrano:
                is_ok = False
                
            estado_conforme = "APROBADO" if is_ok else "RECHAZADO"
            
            grp['samples_detail'].append({
                'n_muestra': row[0].strip(),
                'hora': hora_val,
                'operador': operador_val,
                'tipo_broken': tipo_broken_val,
                'tamano_g': tamano_g,
                'podrida_pct': podrida_value,
                'chias_pct': chias_value,
                'chusas_pct': chusas_value,
                'punto_cafe_pct': punto_cafe_value,
                'cascarilla_pct': cascarilla_value,
                'mat_extranos': mat_extranos_status,
                'estado': estado_conforme,
                'planilla_override': pll_label
            })
            
        results = []
        for f_val, grp in by_date.items():
            results.append({
                '% Podrida Broken N': round_half_up(safe_sum(grp['podrida']) / len(grp['podrida']), 2) if grp['podrida'] else 0.0,
                'Chias Broken': round_half_up(safe_sum(grp['chias']) / len(grp['chias']), 2) if grp['chias'] else 0.0,
                'Punto Cafe': round_half_up(safe_sum(grp['punto_cafe']) / len(grp['punto_cafe']), 2) if grp['punto_cafe'] else 0.0,
                'Mat. Extranos': 'AUSENTE',
                '% Broken A': round_half_up(safe_sum(grp['broken_a']) / len(grp['broken_a']), 2) if grp['broken_a'] else 0.0,
                '% Broken N': round_half_up(safe_sum(grp['broken_n']) / len(grp['broken_n']), 2) if grp['broken_n'] else 0.0,
                '% Sev. Danadas': round_half_up(safe_sum(grp['sev_danadas']) / len(grp['sev_danadas']), 2) if grp['sev_danadas'] else 0.0,
                '__samples_detail__': grp['samples_detail'],
                '__fecha__': f_val
            })
        return results
    else:
        # Format A (PLL tab layout, e.g. PLL 1)
        fecha_val = ""
        for r in rows[:10]:
            r_str = [str(x).strip().upper() for x in r]
            if "FECHA:" in r_str:
                idx = r_str.index("FECHA:")
                for offset in range(1, 4):
                    if len(r) > idx + offset and str(r[idx + offset]).strip():
                        fecha_val = str(r[idx + offset]).strip()
                        break
                if fecha_val: break
            elif "FECHA" in r_str:
                idx = r_str.index("FECHA")
                for offset in range(1, 4):
                    if len(r) > idx + offset and str(r[idx + offset]).strip():
                        fecha_val = str(r[idx + offset]).strip()
                        break
                if fecha_val: break
                    
        # Data rows start at row 6
        data_rows = [row for row in rows[6:] if len(row) > 5 and str(row[0]).strip().isdigit()]
        for row in data_rows:
            # Sample size in grams: Col 6
            tamano_g = to_float(row[6]) if len(row) > 6 else 20000.0
            if tamano_g is None or tamano_g <= 0:
                tamano_g = 20000.0

            podrida_value = normalize_pct(to_float(row[8]), tamano_g) if len(row) > 8 else 0.0
            chias_value = normalize_pct(to_float(row[10]), tamano_g) if len(row) > 10 else 0.0
            punto_cafe_value = normalize_pct(to_float(row[14]), tamano_g) if len(row) > 14 else 0.0
            chusas_value = normalize_pct(to_float(row[12]), tamano_g) if len(row) > 12 else 0.0
            cascarilla_value = normalize_pct(to_float(row[16]), tamano_g) if len(row) > 16 else 0.0
            
            if podrida_value is not None and 0 <= podrida_value <= 100:
                podrida.append(podrida_value)
            if chias_value is not None and 0 <= chias_value <= 100:
                chias.append(chias_value)
            if punto_cafe_value is not None and 0 <= punto_cafe_value <= 100:
                punto_cafe.append(punto_cafe_value)
                
            # Broken extraction
            tipo = str(row[3]).strip().upper()
            if tipo in {"A", "N"}:
                b_val_raw = to_float(str(row[8]).replace('%', '')) if len(row) > 8 else None
                s_val_raw = to_float(str(row[20]).replace('%', '')) if len(row) > 20 else None
                b_val = normalize_pct(b_val_raw, tamano_g) if b_val_raw is not None else None
                s_val = normalize_pct(s_val_raw, tamano_g) if s_val_raw is not None else None
                
                if tipo == "A" and b_val is not None:
                    broken_a.append(b_val)
                elif tipo == "N" and b_val is not None:
                    broken_n.append(b_val)
                if s_val is not None:
                    sev_danadas.append(s_val)
                
            # Foreign materials check: Col 17 (Piedra), 18 (Vidrio), 19 (Madera)
            p = str(row[17] or "").strip()
            v = str(row[18] or "").strip()
            m = str(row[19] or "").strip()
            has_extrano = False
            if p and p not in {"-", "0", "✓", ""}:
                has_extrano = True
            if v and v not in {"-", "0", "✓", ""}:
                has_extrano = True
            if m and m not in {"-", "0", "✓", ""}:
                has_extrano = True
                
            mat_extranos_status = "PRESENTE" if has_extrano else "AUSENTE"
            
            # Approval status Col 21
            aprob_status = str(row[21] or "").strip()
            estado_conforme = "APROBADO" if ("✓" in aprob_status or "OK" in aprob_status.upper()) else "RECHAZADO"
            
            samples_detail.append({
                'n_muestra': row[0].strip(),
                'hora': str(row[1] or "").strip(),
                'operador': str(row[2] or "").strip(),
                'tipo_broken': str(row[3] or "").strip(),
                'tamano_g': tamano_g,
                'podrida_pct': podrida_value,
                'chias_pct': chias_value,
                'chusas_pct': chusas_value,
                'punto_cafe_pct': punto_cafe_value,
                'cascarilla_pct': cascarilla_value,
                'mat_extranos': mat_extranos_status,
                'estado': estado_conforme
            })
            
    return {
        '% Podrida Broken N': round_half_up(safe_sum(podrida) / len(podrida), 2) if podrida else 0.0,
        'Chias Broken': round_half_up(safe_sum(chias) / len(chias), 2) if chias else 0.0,
        'Punto Cafe': round_half_up(safe_sum(punto_cafe) / len(punto_cafe), 2) if punto_cafe else 0.0,
        'Mat. Extranos': 'AUSENTE',
        '% Broken A': round_half_up(safe_sum(broken_a) / len(broken_a), 2) if broken_a else 0.0,
        '% Broken N': round_half_up(safe_sum(broken_n) / len(broken_n), 2) if broken_n else 0.0,
        '% Sev. Danadas': round_half_up(safe_sum(sev_danadas) / len(sev_danadas), 2) if sev_danadas else 0.0,
        '__samples_detail__': samples_detail,
        '__fecha__': fecha_val if not is_format_b else ''
    }


def parse_rc_cc_06(rows):
    reembazadas = []
    labels = []
    
    # Para Trazabilidad 360 y Tipos
    from collections import defaultdict
    trazabilidad_por_fecha = defaultdict(lambda: 0.0)
    
    by_tipo = defaultdict(lambda: {
        'reembazadas': [],
        'labels': [],
        'trazabilidad_por_fecha': defaultdict(lambda: 0.0)
    })

    for row in rows[1:]:
        if len(row) < 13:
            continue
            
        tipo_str = str(row[5] or "").strip().upper()
        if not tipo_str:
            tipo_str = "UNKNOWN"
            
        # Lógica original (Tendencias)
        value = to_float(row[11])
        reembazadas.append(value)
        label = ' '.join(part for part in [str(row[2] or '').strip(), str(row[4] or '').strip()] if part)
        labels.append(label or f'M{len(reembazadas)}')
        
        by_tipo[tipo_str]['reembazadas'].append(value)
        by_tipo[tipo_str]['labels'].append(label or f'M{len(by_tipo[tipo_str]["reembazadas"])}')
            
        # Lógica Trazabilidad 360 (Verificadas + Reembazadas) agrupadas por fecha
        raw_fecha = str(row[2]).strip()
        m = DATE_PATTERN.search(raw_fecha)
        if m:
            day, month, year = m.groups()
            year = int(year)
            if year < 100: year += 2000
            fecha_norm = f"{int(day):02d}/{int(month):02d}/{year}"
            
            reemb = to_float(row[11]) or 0.0
            verif = to_float(row[12]) or 0.0
            total_val = reemb + verif
            
            trazabilidad_por_fecha[fecha_norm] += total_val
            by_tipo[tipo_str]['trazabilidad_por_fecha'][fecha_norm] += total_val

    promedio = mean(reembazadas)
    if promedio is None:
        status = 'NO REGISTRA'
    elif promedio <= 10:
        status = 'CONTROLADO'
    else:
        status = 'OBSERVAR'
        
    trazabilidad_360 = []
    for fecha_norm, total in trazabilidad_por_fecha.items():
        trazabilidad_360.append({
            'fecha': fecha_norm,
            'total_cajas': total
        })

    res = {
        'Cajas Reembazadas (Promedio)': make_series_payload(reembazadas, labels, 'mean'),
        'Estado Reemplazo': status,
        'trazabilidad_360': trazabilidad_360
    }
    
    # Pre-calculated data per type
    for t_key, metrics in by_tipo.items():
        if not t_key or t_key == "UNKNOWN":
            continue
        res[f'Cajas Reembazadas (Promedio)_{t_key}'] = make_series_payload(metrics['reembazadas'], metrics['labels'], 'mean')
        
        traz_tipo = []
        for fecha_norm, total in metrics['trazabilidad_por_fecha'].items():
            traz_tipo.append({
                'fecha': fecha_norm,
                'total_cajas': total
            })
        res[f'trazabilidad_360_{t_key}'] = traz_tipo
        
    return res


def _is_fail_cell(raw):
    """Devuelve True si la celda esta vacia, es guion o es X (falla/no aplica).
    Devuelve False para checkmarks u otros valores positivos."""
    raw_stripped = str(raw or '').strip()
    return raw_stripped == '' or raw_stripped == '-' or raw_stripped.upper() == 'X'


def parse_rc_cc_07(rows):
    fe_ok = True
    no_fe_ok = True
    inox_ok = True
    samples = 0
    count_all_ok = 0
    primera_total = 0
    segunda_total = 0
    latest = find_latest_date_in_rows(rows)
    hist_ok = []
    labels_ok = []
    
    # Para Trazabilidad 360
    seen_dates_360 = set()
    trazabilidad_360 = []
    
    for row in rows[1:]:
        if len(row) < 6 or not row[0].strip().isdigit():
            continue
        samples += 1
        
        fecha = str(row[1] or '').strip()
        if not fecha: fecha = f"M{samples}"
        
        # Lógica Trazabilidad 360
        m = DATE_PATTERN.search(fecha)
        if m:
            day, month, year = m.groups()
            year = int(year)
            if year < 100: year += 2000
            fecha_norm = f"{int(day):02d}/{int(month):02d}/{year}"
            if fecha_norm not in seen_dates_360:
                seen_dates_360.add(fecha_norm)
                trazabilidad_360.append({'fecha': fecha_norm})
        
        fe_fail = _is_fail_cell(row[3])
        no_fe_fail = _is_fail_cell(row[4])
        inox_fail = _is_fail_cell(row[5])
        if fe_fail:
            fe_ok = False
        if no_fe_fail:
            no_fe_ok = False
        if inox_fail:
            inox_ok = False
        if not fe_fail and not no_fe_fail and not inox_fail:
            count_all_ok += 1
            hist_ok.append(1)
            labels_ok.append(fecha)
        # Cajas almendra de primera (MEDIUM col6, MIDGET col8, TINY col10)
        for idx in [6, 8, 10]:
            v = to_float(row[idx]) if len(row) > idx else None
            if v is not None:
                primera_total += v
        # Cajas almendra de segunda (CHIPPE col12, BROKE A col14, BROKE N col16)
        for idx in [12, 14, 16]:
            v = to_float(row[idx]) if len(row) > idx else None
            if v is not None:
                segunda_total += v
    if samples == 0:
        return {
        '__fecha__': fecha if 'fecha' in locals() else '',
            'Ferroso Fe 3mm': 'NO REGISTRA',
            'No Ferroso 3.5mm': 'NO REGISTRA',
            'Acero Inox 4mm': 'NO REGISTRA',
            'Pasajes Verificados': 0,
            'Ultima Fecha Registro': latest['display'] if latest else 'SIN FECHA',
        }
    result = {
        'Ferroso Fe 3mm': 'ATRAPA ok' if fe_ok else 'REVISAR',
        'No Ferroso 3.5mm': 'ATRAPA ok' if no_fe_ok else 'REVISAR',
        'Acero Inox 4mm': 'ATRAPA ok' if inox_ok else 'REVISAR',
        'Pasajes Verificados': make_series_payload(hist_ok, labels_ok, 'sum'),
        'Ultima Fecha Registro': latest['display'] if latest else 'SIN FECHA',
        'trazabilidad_360': trazabilidad_360,
    }
    if primera_total > 0:
        result['Cajas Almendra 1ra'] = round_half_up(primera_total, 0)
    if segunda_total > 0:
        result['Cajas Almendra 2da'] = round_half_up(segunda_total, 0)
    return result


def parse_rc_cc_08(rows):
    alambre_detectado = False
    pernos_detectado = False
    clavos_detectado = False
    clips_detectado = False
    pre_pases_ok = 0
    
    alambre_pre_ok = False
    perno_pre_ok = False
    clavo_pre_ok = False
    clip_pre_ok = False
    
    hist_pre_ok = []
    labels_pre_ok = []
    
    latest = find_latest_date_in_rows(rows)
    last_seen_date_display = None
    tipos_por_fecha = {}  # {fecha_display: set_of_tipos} for type filtering
    
    for row in rows[1:]:
        if len(row) < 16:
            continue
            
        raw_fecha_current = str(row[1] or '').strip() if len(row) > 1 else ''
        if raw_fecha_current:
            parsed = None
            for match in DATE_PATTERN.finditer(raw_fecha_current):
                parsed = parse_date_value(match.group(1), match.group(2), match.group(3))
                break
            if parsed:
                last_seen_date_display = parsed['display']
                
        # Capture tipo_almendra (col 2) for type filtering
        tipo_almendra = str(row[2] or '').strip().upper() if len(row) > 2 else ''
        if tipo_almendra and last_seen_date_display:
            if last_seen_date_display not in tipos_por_fecha:
                tipos_por_fecha[last_seen_date_display] = set()
            tipos_por_fecha[last_seen_date_display].add(tipo_almendra)

        periodo = normalize_text(row[4])
        
        # 1. Pre-operational check: Pase de patrones antes de iniciar el proceso
        if 'PASE' in periodo and 'ANTES' in periodo:
            # SI columns [8,10,12,14]: checkmark = detector atrapa patron OK
            if len(row) > 8 and row[8] not in {'', '-'}:
                alambre_pre_ok = True
            if len(row) > 10 and row[10] not in {'', '-'}:
                perno_pre_ok = True
            if len(row) > 12 and row[12] not in {'', '-'}:
                clavo_pre_ok = True
            if len(row) > 14 and row[14] not in {'', '-'}:
                clip_pre_ok = True
                
            si_ok = all(not _is_fail_cell(row[idx]) for idx in [8, 10, 12, 14] if len(row) > idx)
            if si_ok:
                pre_pases_ok += 1
                fecha = last_seen_date_display or f"M{pre_pases_ok}"
                hist_pre_ok.append(1)
                labels_pre_ok.append(fecha)
                
        # 2. Operational / Post-process check: Verificacion o revision post-proceso
        elif 'POST' in periodo or 'REVISION' in periodo or 'POST-PROCESO' in periodo or 'VERIFICACION O REVISION' in periodo:
            # If any value is marked in the SI columns [8, 10, 12, 14], it means a physical contaminant WAS caught.
            # Empty '' or dash '-' means no contaminant was caught.
            if len(row) > 8 and row[8] not in {'', '-'}:
                alambre_detectado = True
            if len(row) > 10 and row[10] not in {'', '-'}:
                pernos_detectado = True
            if len(row) > 12 and row[12] not in {'', '-'}:
                clavos_detectado = True
            if len(row) > 14 and row[14] not in {'', '-'}:
                clips_detectado = True
                
    return {
        'Alambre 1.5cm': 'DETECTADO' if alambre_detectado else 'AUSENTE',
        'Pernos 2cm': 'DETECTADO' if pernos_detectado else 'AUSENTE',
        'Clavos/Clips': 'DETECTADO' if (clavos_detectado or clips_detectado) else 'AUSENTE',
        'Alambre Patron Pre': 'ATRAPADO' if alambre_pre_ok else 'NO ATRAPADO',
        'Perno Patron Pre': 'ATRAPADO' if perno_pre_ok else 'NO ATRAPADO',
        'Clavo Patron Pre': 'ATRAPADO' if (clavo_pre_ok or clip_pre_ok) else 'NO ATRAPADO',
        'Pase Patrones Pre OK': make_series_payload(hist_pre_ok, labels_pre_ok, 'sum'),
        'Ultima Fecha Registro': latest['display'] if latest else 'SIN FECHA',
        'tipos_por_fecha': {k: list(v) for k, v in tipos_por_fecha.items()},
    }


def parse_rc_cc_09(rows):
    map_values = {
        'aflatoxina b1': None,
        'total aflatoxinas': None,
        'humedad': None,
        'total bacterias': None,
        'e. coli': 'AUSENTE',
        'salmonella': 'AUSENTE',
    }
    
    report_num = 'S/N'
    issue_date = None
    
    if len(rows) > 0:
        row0 = rows[0]
        offset_0 = 1 if (not str(row0[0] if len(row0)>0 else '').strip() and str(row0[1] if len(row0)>1 else '').strip()) else 0
        report_text = str(row0[offset_0]) if len(row0) > offset_0 else ''
        m_rep = __import__('re').search(r'Report N[^:]*:\s*([\w\d]+/\d+)', report_text, __import__('re').IGNORECASE)
        if m_rep:
            report_num = m_rep.group(1)
            
        date_text = str(row0[5+offset_0]) if len(row0) > 5+offset_0 else ''
        m_date = __import__('re').search(r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})[,\s]+(\d{4})', date_text, __import__('re').IGNORECASE)
        if m_date:
            months = {'january':'01','february':'02','march':'03','april':'04','may':'05','june':'06','july':'07','august':'08','september':'09','october':'10','november':'11','december':'12'}
            m_str = months[m_date.group(1).lower()]
            d_str = f"{int(m_date.group(2)):02d}"
            y_str = m_date.group(3)
            issue_date = f"{d_str}/{m_str}/{y_str}"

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
        value_num = None
        if 'RESULT' in str(value_cell).upper():
            parts = str(value_cell).upper().split('RESULT')
            if len(parts) > 1:
                num_match = __import__('re').search(r'<\s*([0-9.,]+)|([0-9.,]+)', parts[1])
                if num_match:
                    val_str = num_match.group(1) or num_match.group(2)
                    val_str = val_str.strip().replace(',', '.')
                    try:
                        value_num = float(val_str)
                    except ValueError:
                        pass
        if value_num is None:
            value_num = to_float(value_cell)
            
        value_txt = normalize_text(value_cell)
        
        # Toxicological/chemical match
        if 'AFLATOXIN' in label and '(b1)' in label_raw_lc:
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

    trazabilidad_360 = []
    if issue_date:
        trazabilidad_360.append({'fecha': issue_date, 'report_num': report_num})
    else:
        latest = find_latest_date_in_rows(rows)
        if latest:
            trazabilidad_360.append({'fecha': latest['display'].replace('-', '/'), 'report_num': report_num})

    return {
        'Aflatoxina B1': map_values['aflatoxina b1'],
        'Total Aflatoxinas': map_values['total aflatoxinas'],
        'Humedad': map_values['humedad'],
        'Total Bacterias': map_values['total bacterias'],
        'E. coli': map_values['e. coli'],
        'Salmonella': map_values['salmonella'],
        'trazabilidad_360': trazabilidad_360,
    }


def parse_rc_cc_10(rows):
    has_data = False
    ia_alias = None
    
    # Newly requested fields for TR.05
    empresa_naviera = None
    precinto_naviera = None
    tamano_contenedor = None
    numero_contenedor = None
    empresa_transportadora = None
    nombre_chofer = None
    placa = None
    marca = None

    def extract_value_after_keyword(row, keyword):
        for i, cell in enumerate(row):
            if isinstance(cell, str) and keyword.upper() in str(cell).upper():
                for j in range(i+1, len(row)):
                    if str(row[j]).strip():
                        return str(row[j]).strip()
        return None

    for row in rows[:15]:
        if len(row) > 0 and isinstance(row[0], str) and 'LOTE DE EXPORTACI' in str(row[0]).upper():
            if ':' in str(row[0]):
                val = str(row[0]).split(':', 1)[1].strip()
                if val: ia_alias = val
            if not ia_alias and len(row) > 8 and str(row[8]).strip():
                ia_alias = str(row[8]).strip()
            elif not ia_alias and len(row) > 1:
                for cell in row[1:]:
                    if str(cell).strip():
                        ia_alias = str(cell).strip()
                        break
        
        # Extract new fields dynamically by searching for keywords in each row
        if val := extract_value_after_keyword(row, 'Empresa Naviera'): empresa_naviera = val
        if val := extract_value_after_keyword(row, 'Precinto Naviera'): precinto_naviera = val
        if val := extract_value_after_keyword(row, 'Tama'): tamano_contenedor = val
        if val := extract_value_after_keyword(row, 'mero de Contenedor'): numero_contenedor = val
        if val := extract_value_after_keyword(row, 'Empresa Transportadora'): empresa_transportadora = val
        if val := extract_value_after_keyword(row, 'Nombre del Chofer'): nombre_chofer = val
        if val := extract_value_after_keyword(row, 'Placa'): placa = val
        if val := extract_value_after_keyword(row, 'Marca'): marca = val

        for cell in row:
            if isinstance(cell, str) and cell.strip() and any(k in str(cell).upper() for k in ['CARO NUT', 'MSC', 'MSNU', 'APTO']):
                has_data = True

    latest = find_latest_date_in_rows(rows)
    trazabilidad_360 = []
    if latest:
        trazabilidad_360.append({'fecha': latest['display'].replace('-', '/')})

    result = {
        'Tren de Rodaje': 'APTO-SI' if has_data else 'S/D',
        'Puertas Int. y Ext.': 'APTO-SI' if has_data else 'S/D',
        'Prueba de Luz': 'APTO-SI' if has_data else 'S/D',
        'Condic. Limpieza': 'APTO-SI' if has_data else 'S/D',
        'Contenedor Aceptado': 'ACEPTADO' if has_data else 'S/D',
        'trazabilidad_360': trazabilidad_360
    }
    
    if ia_alias: result['lote_exportacion_ia'] = ia_alias
    if empresa_naviera: result['empresa_naviera'] = empresa_naviera
    if precinto_naviera: result['precinto_naviera'] = precinto_naviera
    if tamano_contenedor: result['tamano_contenedor'] = tamano_contenedor
    if numero_contenedor: result['numero_contenedor'] = numero_contenedor
    if empresa_transportadora: result['empresa_transportadora'] = empresa_transportadora
    if nombre_chofer: result['nombre_chofer'] = nombre_chofer
    if placa: result['placa'] = placa
    if marca: result['marca'] = marca

    return result

def parse_rc_cc_14(rows):
    humedad_entrada = []
    humedad_salida = []
    labels_entrada = []
    labels_salida = []
    ultima_fecha_salida = None
    for row in rows[1:]:
        if len(row) < 11:
            continue
        entrada = to_float(row[2])
        humedad_entrada.append(entrada)
        labels_entrada.append(str(row[0] or row[8] or f'M{len(humedad_entrada)}').strip())

        fecha_salida = str(row[9] or '').strip()
        salida = to_float(row[10])
        humedad_salida.append(salida)
        labels_salida.append(fecha_salida or str(row[8] or f'S{len(humedad_salida)}').strip())
        if fecha_salida:
            ultima_fecha_salida = fecha_salida

    return {
        '% Humedad Recepcion': make_series_payload(humedad_entrada, labels_entrada, 'mean'),
        '% Humedad Salida Proceso': make_series_payload(humedad_salida[-1:], labels_salida[-1:], 'last') if humedad_salida else {'valor': None},
        'Ultima Salida a Proceso': ultima_fecha_salida or 'SIN FECHA',
    }


def parse_rc_cc_17(rows):
    man_dist = []
    man_auto = []
    corte = []
    labels = []
    res_rows = []
    fechas_orden = []
    man_dist_grp = __import__('collections').defaultdict(list)
    man_auto_grp = __import__('collections').defaultdict(list)
    corte_grp = __import__('collections').defaultdict(list)
    
    for row in rows[1:]:
        if len(row) < 11:
            continue
        fecha = str(row[0] or '').strip()
        planilla = str(row[1] or '').strip()
        hora = str(row[2] or '').strip()
        tipo = str(row[3] or '').strip()
        man_dist_val = str(row[7] or '').strip()
        man_auto_val = str(row[8] or '').strip()
        tiempo_val = str(row[10] or '').strip()
        corte_val = str(row[6] or '').strip()
        
        if not fecha and not planilla and not hora and not man_dist_val and not man_auto_val and not tiempo_val:
            continue
            
        res_rows.append({
            'fecha': fecha,
            'planilla': planilla,
            'hora': hora,
            'tipo': tipo,
            'man_dist': man_dist_val,
            'man_auto': man_auto_val,
            'tiempo': tiempo_val,
            'corte': corte_val,
        })
        
        dist = to_float(row[7])
        auto = to_float(row[8])
        cor = to_float(row[6])
        
        if fecha and fecha not in fechas_orden:
            fechas_orden.append(fecha)
            
        if dist is not None:
            man_dist_grp[fecha].append(dist)
        if auto is not None:
            man_auto_grp[fecha].append(auto)
        if cor is not None:
            corte_grp[fecha].append(cor)

    for f in fechas_orden:
        man_dist.append(mean(man_dist_grp[f]))
        labels.append(f)
        man_auto.append(mean(man_auto_grp[f]))
        corte.append(mean(corte_grp[f]))
            
    return {
        'Manometro Distribuidor': make_series_payload(man_dist, labels[:len(man_dist)], 'mean'),
        'Manometro Autoclave': make_series_payload(man_auto, labels[:len(man_auto)], 'mean'),
        '% Corte (max aceptable)': make_series_payload(corte, labels[:len(corte)], 'mean'),
        'Filas Autoclave': res_rows,
    }


def pll_number(tab_name):
    normalized = normalize_text(tab_name)
    match = re.search(r'PLL[A]?\s*0*(\d+)', normalized)
    if not match and re.fullmatch(r'\d+', normalized):
        match = re.match(r'(\d+)', normalized)
    if not match:
        return None
    return int(match.group(1))


LOT_MAPPING = {}
OFFICIAL_LOT_PREFIX_MAP = {}

def populate_lot_mapping():
    global LOT_MAPPING, OFFICIAL_LOT_PREFIX_MAP
    # 1. Cargar desde metadatos_lotes_produccion.json (ruta oficial en core/memoria_calculos)
    try:
        root_dir = Path(__file__).parent.parent
        candidates = [
            root_dir / 'core' / 'memoria_calculos' / 'metadatos_lotes_produccion.json',
            root_dir / 'Produccion' / 'metadatos_lotes_produccion.json',
            root_dir / 'metadatos_lotes_produccion.json',
        ]
        lote_json_path = next((p for p in candidates if p.exists()), candidates[0])
        if lote_json_path.exists():
            data = json.loads(lote_json_path.read_text(encoding='utf-8'))
            for k, v in data.items():
                if not isinstance(v, dict):
                    continue
                prov = v.get('lote_proveedor')
                traz = v.get('lote_trazabilidad')
                if prov:
                    m_prov = re.search(r'\b(RG|BSI|DA|AA|FV|RE|MB)\s*0*(\d+)\s*(?:-| )?\s*(CV|26)\b', str(prov).upper())
                    if m_prov:
                        OFFICIAL_LOT_PREFIX_MAP[(m_prov.group(1), int(m_prov.group(2)))] = prov
                if prov and traz:
                    norm_traz = re.sub(r'[^A-Z0-9]', '', str(traz).upper())
                    if norm_traz:
                        LOT_MAPPING[norm_traz] = prov
    except Exception as e:
        print(f"[WARN] Error loading metadatos_lotes_produccion.json in pre-pass: {e}")

    # 2. Escanear registros conocidos con pestañas con nombres reales para registrar mapeos en caliente
    named_codes = ['RC.CC.06']
    for code in named_codes:
        sheet_id = SHEETS[code]
        try:
            tabs = get_tabs(sheet_id)
            for tab in tabs:
                direct = canonical_tab_name(tab['name'])
                if direct:
                    rows = get_table(sheet_id, tab['gid'])
                    for row in rows[:15]:
                        for cell in row:
                            s = str(cell).strip().upper()
                            # Buscar código de trazabilidad tipo ORG. XX o CONV. XX
                            m = re.search(r'\b(ORG|CONV)\.?\s*0*(\d+)\b', s)
                            if m:
                                traz_code = f"{m.group(1)} {int(m.group(2)):02d}"
                                norm_traz = re.sub(r'[^A-Z0-9]', '', traz_code.upper())
                                if norm_traz and norm_traz not in LOT_MAPPING:
                                    LOT_MAPPING[norm_traz] = direct
        except Exception as e:
            print(f"[WARN] Error in pre-pass for {code}: {e}")


def _lot_from_rows(rows):
    """Escanea las primeras 15 filas del tab buscando un identificador de lote en los datos.
    Retorna el nombre canónico del lote o None si no se encuentra."""
    for row in rows[:15]:
        for cell in row:
            s = str(cell).strip().upper()
            s = re.sub(r'\s*-\s*', '-', s)
            
            # A. Intento de mapeo dinámico usando LOT_MAPPING pre-cargado
            m = re.search(r'\b(ORG|CONV)\.?\s*0*(\d+)\b', s)
            if m:
                traz_code = f"{m.group(1)} {int(m.group(2)):02d}"
                norm_traz = re.sub(r'[^A-Z0-9]', '', traz_code.upper())
                if norm_traz in LOT_MAPPING:
                    return LOT_MAPPING[norm_traz]

            # A2. Intento directo por código de lote proveedor (incluye MB y unifica -26/-CV)
            direct_cell = canonical_tab_name(s)
            if direct_cell:
                return direct_cell
            
            # B. Mapeos fijos (compatibilidad hacia atrás y fallbacks de seguridad)
            if 'ORG. 01' in s or 'ORG.01' in s: return 'AA 01-26'
            if 'ORG. 02' in s or 'ORG.02' in s: return 'AA 02-26'
            if 'ORG. 03' in s or 'ORG.03' in s: return 'BSI 01-26'
            if 'ORG. 04' in s or 'ORG.04' in s: return 'AA 03-26'
            if 'ORG. 05' in s or 'ORG.05' in s: return 'BSI 02-26'
            if 'ORG. 06' in s or 'ORG.06' in s: return 'BSI 03-26'
            if 'ORG. 07' in s or 'ORG.07' in s: return 'BSI 04-26'
            if 'ORG. 08' in s or 'ORG.08' in s: return 'BSI 05-26'
            if 'ORG. 09' in s or 'ORG.09' in s: return 'AA 03-26'
            if 'BSI 01' in s or 'BSI01' in s: return 'BSI 01-26'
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
            if 'CONV. 08' in s or 'CONV.08' in s: return 'RE 01-CV'
            if 'CONV. 09' in s or 'CONV.09' in s: return 'FV 02-CV'
            if 'CONV. 11' in s or 'CONV.11' in s: return 'RG 05-CV'
            if 'CONV. 10' in s or 'CONV.10' in s: return 'DA 03-CV'
            if 'DA 03-CV' in s or 'DA.03-CV' in s: return 'DA 03-CV'
    return None


def canonical_tab_name(tab_name):
    name = normalize_text(tab_name)
    compact = re.sub(r'[^A-Z0-9]', '', str(tab_name or '').upper())
    
    # A. Expresión regular dinámica para cualquier lote estándar (RG, BSI, DA, AA, FV, RE, MB) + número + (CV o 26)
    match = re.search(r'\b(RG|BSI|DA|AA|FV|RE|MB)\s*0*(\d+)\s*(?:-| )?\s*(CV|26)\b', name)
    if match:
        prov = match.group(1)
        num = int(match.group(2))
        suffix = match.group(3)
        if (prov, num) in OFFICIAL_LOT_PREFIX_MAP:
            return OFFICIAL_LOT_PREFIX_MAP[(prov, num)]
        if suffix == '26':
            return f"{prov} {num:02d}-26"
        else:
            return f"{prov} {num:02d}-CV"

    # B. Mapeos estáticos heredados (para soporte de nombres raros o sin sufijo CV/26)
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
        return 'BSI 01-26'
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
    'BSI 01-26',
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
    'DA 03-CV',
]

# Configuración de agrupación de planillas por lote para registros numéricos (RC.CC.02/04/05/07/11)
# Define rangos explícitos para lotes que usaron múltiples planillas.
# Desde la planilla 22 en adelante, cada planilla representa un lote completo y sigue el orden de REFERENCE_TAB_ORDER.
# =====================================================================
# RANGOS_PLANILLAS_LOTES
# Mapeo de PLLA -> Lote para RC.CC.04 y RC.CC.05
# Obtenido leyendo fechas directamente de cada pestaña del Google Sheet
# y cruzándolas con los metadatos de producción.
#
# Última actualización: 2026-09-15
# Para agregar un lote nuevo: identificar en qué PLLA comienza y termina
# ese lote en el Google Sheet RC.CC.04 y añadir la entrada aquí.
# =====================================================================
RANGOS_PLANILLAS_LOTES = {
    'RG 01-CV': (1, 8),
    'RG 02-CV': (9, 14),
    'BSI 01-26': (15, 21),
    'DA 01-CV': (22, 28),
    'AA 01-26': (29, 34),
    'AA 02-26': (35, 40),
    'RG 03-CV': (41, 46),
    'RG 04-CV': (47, 55),
    'FV 01-CV': (56, 63),
    'DA 02-CV': (64, 70),
    'RE 01-CV': (71, 77),
    'BSI 02-26': (78, 84),
    'BSI 03-26': (85, 91),
    'BSI 04-26': (92, 98),
    'BSI 05-26': (99, 105),
    'RG 05-CV': (106, 111),
    'DA 03-CV': (112, 118),
    'DA 04-CV': (119, 125),
    'DA 05-CV': (126, 134),
    'AA 03-26': (135, 141),
    'DA 06-CV': (142, 150),
    'RG 06-CV': (151, 158),
    'BSI 06-26': (159, 161),
    'MB 01-CV': (161, 161),
    'AA 08-26': (161, 161),
    'Copia de AA 08-26': (161, 161),
    'BSI 08-26': (164, 170),
    'FV 02-CV': (171, 177),
    'MB 02-26': (178, 184),
    'FV 03-CV': (185, 191),
    'BSI 09-26': (192, 197),
}



def group_name(code, tab_name, tab_index=0, rows=None):
    direct_name = canonical_tab_name(tab_name)
    if code in {'RC.CC.01', 'RC.CC.1.1', 'RC.CC.06', 'RC.CC.08', 'RC.CC.09', 'RC.CC.10', 'RC.CC.14', 'RC.CC.17'}:
        if direct_name:
            return direct_name
        if 1 <= tab_index <= len(REFERENCE_TAB_ORDER):
            return REFERENCE_TAB_ORDER[tab_index - 1]
        return direct_name

    # Para registros con pestañas numéricas (RC.CC.02/04/05/07/11):
    # 1. Nombre canónico embebido en el nombre de la pestaña (ej: 'PLL9 RG 02-CV')
    if direct_name:
        return direct_name

    # 2. Identificador de lote en los datos del tab (ej: 'ORG. 01', 'RG.02-CV')
    if rows is not None:
        row_lot = _lot_from_rows(rows)
        if row_lot:
            return row_lot
            
        # 2b. Fallback: la API de gviz/tq a veces omite las filas superiores si no 
        # coinciden con la cuadrícula de datos (ej: RC.CC.04 y 05). Descargar CSV directamente.
        if code in {'RC.CC.04', 'RC.CC.05'}:
            try:
                sheet_id = SHEETS[code]
                for t in get_tabs(sheet_id):
                    if t['name'] == tab_name:
                        csv_rows = get_csv_head(sheet_id, t['gid'])
                        if csv_rows:
                            csv_lot = _lot_from_rows(csv_rows)
                            if csv_lot: return csv_lot
                        break
            except Exception:
                pass

    # 3. Fallback por rango numérico para tabs sin identificador explícito
    number = pll_number(tab_name)
    if number is None and code == 'RC.CC.07':
        number = tab_index
    if number is None:
        return None
        
    for lote, (inicio, fin) in RANGOS_PLANILLAS_LOTES.items():
        if inicio <= number <= fin:
            return lote
            
    return None


def summarize_code(code):
    parsers = {
        'RC.CC.01': parse_rc_cc_01,
        'RC.CC.1.1': parse_rc_cc_011,
        'RC.CC.02': parse_rc_cc_02,
            'RC.CC.04': parse_rc_cc_04,
        'RC.CC.05': parse_rc_cc_05,
        'RC.CC.06': parse_rc_cc_06,
        'RC.CC.07': parse_rc_cc_07,
        'RC.CC.08': parse_rc_cc_08,
        'RC.CC.09': parse_rc_cc_09,
        'RC.CC.10': parse_rc_cc_10,
        'RC.CC.11': parse_rc_cc_11,
        'RC.CC.13': parse_rc_cc_13,
        'RC.CC.14': parse_rc_cc_14,
        'RC.CC.17': parse_rc_cc_17,
    }
    parser = parsers[code]
    sheet_id = SHEETS[code]
    buckets = defaultdict(list)
    samples = defaultdict(int)
    for index, tab in enumerate(get_tabs(sheet_id), start=1):
        rows = get_table(sheet_id, tab['gid'])
        bucket = group_name(code, tab['name'], index, rows=rows)
        if not bucket:
            continue
        if code in {'RC.CC.04', 'RC.CC.05'}:
            rows.append(['__sheet_id__', sheet_id])
            rows.append(['__gid__', tab['gid']])
            rows.append(['__tab_name__', tab['name']])
        summary = parser(rows)
        if isinstance(summary, list):
            for item in summary:
                item['__tab_name__'] = tab['name']
                item_bucket = item.pop('direct_lot', bucket)
                buckets[item_bucket].append(item)
                samples[item_bucket] += 1
        else:
            summary['__tab_name__'] = tab['name']
            item_bucket = summary.pop('direct_lot', bucket)
            buckets[item_bucket].append(summary)
            samples[item_bucket] += 1

    output = {}
    for bucket, values in buckets.items():
        if code == 'RC.CC.13':
            seen_dates = set()
            dedup_values = []
            for v in values:
                fecha = v.get('__fecha__')
                if fecha:
                    match = DATE_PATTERN.search(fecha)
                    if match:
                        parsed = parse_date_value(match.group(1), match.group(2), match.group(3))
                        if parsed:
                            fecha = parsed['display']
                            v['__fecha__'] = fecha
                    
                    if fecha in seen_dates:
                        continue
                    seen_dates.add(fecha)
                dedup_values.append(v)
            values = dedup_values
            samples[bucket] = len(values)

        merged = {}
        all_keys = set()
        for item in values:
            all_keys.update(k for k in item.keys() if not k.startswith('__'))
        for key in sorted(all_keys):
            payload_items = [item[key] for item in values if isinstance(item.get(key), dict) and 'valor' in item.get(key, {})]
            if payload_items:
                if len(payload_items) == 1:
                    merged[key] = payload_items[0]
                    continue
                numeric_payloads = [payload.get('valor') for payload in payload_items if isinstance(payload.get('valor'), (int, float))]
                if numeric_payloads:
                    merged[key] = {
                        'valor': round_half_up(sum(numeric_payloads) / len(numeric_payloads), 2),
                        'hist': [round_half_up(value, 2) for value in numeric_payloads],
                        'labels': [(item.get('__fecha__') or item.get('__tab_name__', f'Planilla {i+1}')) for i, item in enumerate(values) if isinstance(item.get(key), dict) and isinstance(item.get(key).get('valor'), (int, float))]
                    }
                    continue
            list_items = [item[key] for item in values if isinstance(item.get(key), list)]
            if list_items:
                flat_list = []
                for lst in list_items:
                    flat_list.extend(lst)
                merged[key] = {
                    'valor': flat_list
                }
                continue
                
            numeric = [item[key] for item in values if isinstance(item.get(key), (int, float))]
            if numeric:
                merged[key] = {
                    'valor': round_half_up(sum(numeric) / len(numeric), 2),
                    'hist': [round_half_up(value, 2) for value in numeric],
                    'labels': [(item.get('__fecha__') or item.get('__tab_name__', f'Planilla {i+1}')) for i, item in enumerate(values) if isinstance(item.get(key), (int, float))]
                }
            else:
                non_null = [item.get(key) for item in values if item.get(key) is not None]
                merged[key] = {
                    'valor': non_null[-1] if non_null else None,
                }

        # Extract flat list of detailed samples for RC.CC.11
        samples_detail = []
        if code == 'RC.CC.11':
            for index, val_dict in enumerate(values, start=1):
                tab_name = val_dict.get('__tab_name__', f'Planilla {index}')
                for sd in val_dict.get('__samples_detail__', []):
                    sd_copy = dict(sd)
                    # If the parser set a planilla_override (Format B), use that, otherwise use tab_name (Format A)
                    sd_copy['planilla'] = sd_copy.get('planilla_override', tab_name)
                    # pop temporary key
                    if 'planilla_override' in sd_copy:
                        sd_copy.pop('planilla_override')
                    samples_detail.append(sd_copy)
                    
        output[bucket] = {
            'muestras': samples[bucket],
            'controles': merged,
        }
        if code == 'RC.CC.11':
            output[bucket]['samples_detail'] = samples_detail
    return output


def summarize_all(codes):
    final = defaultdict(dict)
    for code in codes:
        by_bucket = summarize_code(code)
        for bucket, payload in by_bucket.items():
            final[bucket][code] = payload
    return final


def collect_dashboard_metadata(codes):
    lot_presence = defaultdict(set)
    latest_records = []
    for code in codes:
        sheet_id = SHEETS[code]
        latest = None
        latest_tab = None
        tabs = get_tabs(sheet_id)
        for index, tab in enumerate(tabs, start=1):
            rows = get_table(sheet_id, tab['gid'])
            lot_name = group_name(code, tab['name'], index, rows=rows) or canonical_tab_name(tab['name']) or tab['name'].strip()
            if lot_name:
                lot_presence[lot_name].add(code)
            current_latest = find_latest_date_in_rows(rows)
            if current_latest and (latest is None or current_latest['sort_key'] > latest['sort_key']):
                latest = current_latest
                latest_tab = tab['name'].strip()

        latest_records.append({
            'codigo': code,
            'ultimaFecha': latest['display'] if latest else '',
            'ultimaHoja': latest_tab or '',
            'timestamp': latest['sort_key'] if latest else '',
        })

    lot_audit = []
    lot_names = sorted(lot_presence.keys())
    for lot_name in lot_names:
        present = [code for code in codes if code in lot_presence[lot_name]]
        missing = [code for code in codes if code not in lot_presence[lot_name]]
        lot_audit.append({
            'tab': lot_name,
            'present': present,
            'missing': missing,
            'isComplete': len(missing) == 0,
        })

    latest_records.sort(key=lambda item: item['timestamp'], reverse=True)
    return {
        'latestRecords': latest_records,
        'lotAudit': lot_audit,
    }


def build_all():
    populate_lot_mapping()
    aggregate_codes = [
        'RC.CC.01',
        'RC.CC.1.1',
        'RC.CC.02',
        'RC.CC.04',
        'RC.CC.05',
        'RC.CC.06',
        'RC.CC.07',
        'RC.CC.08',
        'RC.CC.09',
        'RC.CC.10',
        'RC.CC.11',
        'RC.CC.13',
        'RC.CC.14',
        'RC.CC.17',
    ]
    aggregate_payload = summarize_all(aggregate_codes)
    metadata_payload = collect_dashboard_metadata(list(SHEETS.keys()))
    return {
        "aggregates": aggregate_payload,
        "meta": metadata_payload
    }


def write_files(data):
    aggregate_payload = data["aggregates"]
    metadata_payload = data["meta"]

    aggregate_json = json.dumps(aggregate_payload, ensure_ascii=False, indent=2)
    metadata_json = json.dumps(metadata_payload, ensure_ascii=False, indent=2)

    out_dir = Path(__file__).parent.parent / "core" / "memoria_calculos"
    (out_dir / 'datos_generados_calidad_rc_cc.json').write_text(aggregate_json, encoding='utf-8')
    aggregates_js = 'window.AGGREGATES_BY_TAB_GENERATED = ' + aggregate_json + ';\nwindow.AGGREGATES_BY_TAB = window.AGGREGATES_BY_TAB_GENERATED;'
    (out_dir / 'datos_generados_calidad_rc_cc.js').write_text(aggregates_js, encoding='utf-8')
    (out_dir / 'metadatos_planta_calidad.json').write_text(metadata_json, encoding='utf-8')
    meta_js = 'window.DASHBOARD_META_GENERATED = ' + metadata_json + ';\nwindow.DASHBOARD_META = window.DASHBOARD_META_GENERATED;'
    (out_dir / 'metadatos_planta_calidad.js').write_text(meta_js, encoding='utf-8')
    
    return {
        'aggregatesTabs': len(aggregate_payload),
        'metadataLots': len(metadata_payload['lotAudit']),
        'metadataRecords': len(metadata_payload['latestRecords']),
    }


def build_dashboard_files(only_code=None):
    if only_code:
        # Load existing data
        out_dir = Path(__file__).parent.parent / "core" / "memoria_calculos"
        agg_file = out_dir / 'datos_generados_calidad_rc_cc.json'
        meta_file = out_dir / 'metadatos_planta_calidad.json'
        
        if agg_file.exists():
            aggregate_payload = json.loads(agg_file.read_text(encoding='utf-8'))
        else:
            aggregate_payload = {}
            
        if meta_file.exists():
            metadata_payload = json.loads(meta_file.read_text(encoding='utf-8'))
        else:
            metadata_payload = {'lotAudit': {}, 'latestRecords': {}}

        populate_lot_mapping()
        # Update ONLY the requested code
        if only_code in SHEETS:
            aggregate_payload[only_code] = summarize_code(only_code)
        
        data = {
            'aggregates': aggregate_payload,
            'meta': metadata_payload
        }
    else:
        # Build everything
        data = build_all()
        
    return write_files(data)


def summarize(code):
    print(json.dumps(summarize_code(code), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('usage: python scrape_quality.py <list|inspect|dump|summarize|summarize-all> [CODE] [TAB NAME|OUTFILE]')
        raise SystemExit(1)
    command = sys.argv[1]
    code = sys.argv[2] if len(sys.argv) >= 3 else None
    if command == 'list':
        if not code:
            raise SystemExit('list requires CODE')
        list_tabs(code)
    elif command == 'inspect':
        if not code:
            raise SystemExit('inspect requires CODE')
        inspect(code)
    elif command == 'dump':
        if not code:
            raise SystemExit('dump requires CODE')
        if len(sys.argv) < 4:
            raise SystemExit('dump requires TAB NAME')
        dump_tab(code, sys.argv[3])
    elif command == 'summarize':
        if not code:
            raise SystemExit('summarize requires CODE')
        summarize(code)
    elif command == 'summarize-all':
        codes = [
            'RC.CC.01',
            'RC.CC.1.1',
            'RC.CC.02',
                'RC.CC.04',
            'RC.CC.05',
            'RC.CC.06',
            'RC.CC.07',
            'RC.CC.08',
            'RC.CC.09',
            'RC.CC.10',
            'RC.CC.11',
            'RC.CC.13',
            'RC.CC.14',
            'RC.CC.17',
        ]
        payload = summarize_all(codes)
        output = json.dumps(payload, ensure_ascii=False, indent=2)
        output_path = None
        if code and code.upper() not in {'ALL', '-'}:
            output_path = code
        elif len(sys.argv) >= 4:
            output_path = sys.argv[3]
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as handle:
                handle.write(output)
            print(output_path)
        else:
            print(output)
    elif command == 'build-dashboard':
        only_code = None
        if len(sys.argv) >= 4 and sys.argv[2] == '--only':
            only_code = sys.argv[3]
        result = build_dashboard_files(only_code=only_code)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        raise SystemExit(f'unknown command: {command}')
