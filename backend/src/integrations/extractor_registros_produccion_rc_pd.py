# -*- coding: utf-8 -*-
import csv
import io
import json
import re
import sys
import time
import urllib.request
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent))
from configuracion_ids_google_sheets import RC_PD_SHEETS

# RC.PD.01 es la hoja maestra/consolidado — no se scrapea directamente aquí
PRODUCTION_SHEETS = {k: v for k, v in RC_PD_SHEETS.items() if k not in ("RC.PD.01",)}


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
        if tag == "table":
            self._table = []
        elif tag == "tr" and self._table is not None:
            self._in_tr = True
            self._row = []
        elif tag in ("td", "th") and self._in_tr:
            self._in_td = tag == "td"
            self._in_th = tag == "th"
            self._cell = []
        elif tag == "br" and (self._in_td or self._in_th):
            self._cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and (self._in_td or self._in_th):
            value = "".join(self._cell).replace("\xa0", " ")
            value = re.sub(r"\s+", " ", value).strip()
            self._row.append(value)
            self._in_td = False
            self._in_th = False
            self._cell = []
        elif tag == "tr" and self._in_tr:
            if self._row and any(cell for cell in self._row):
                self._table.append(self._row)
            self._row = None
            self._in_tr = False
        elif tag == "table" and self._table is not None:
            self.tables.append(self._table)
            self._table = None

    def handle_data(self, data):
        if self._in_td or self._in_th:
            self._cell.append(data)


def fetch_text(url):
    last_error = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=45) as response:
                return response.read().decode("utf-8", "ignore")
        except Exception as error:
            last_error = error
            time.sleep(1.0 * (attempt + 1))
    raise last_error


def get_tabs(sheet_id):
    text = fetch_text(f"https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview?t={int(time.time())}")
    pattern = re.compile(r'items\.push\(\{name: "([^"]+)", pageUrl: "([^"]+)", gid: "([^"]+)"')
    tabs = []
    for name, page_url, gid in pattern.findall(text):
        tabs.append(
            {
                "name": name.strip(),
                "gid": gid.strip(),
                "pageUrl": page_url.replace("\\/", "/").replace("\\x3d", "="),
            }
        )
    return tabs


def get_table(sheet_id, gid):
    text = fetch_text(f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:html&gid={gid}&t={int(time.time())}")
    parser = TableParser()
    parser.feed(text)
    return parser.tables[0] if parser.tables else []


def parse_number(value):
    text = str(value or "").strip()
    if not text:
        return None
    text = text.replace("%", "").replace(" ", "")
    text = text.replace("−", "-")
    
    if text.endswith(".0") or text.endswith(",0"):
        text = text[:-2]
        
    if text.count(",") > 0 and text.count(".") > 0:
        comma_pos = text.find(",")
        dot_pos = text.find(".")
        if comma_pos < dot_pos:
            text = text.replace(",", "")
        else:
            text = text.replace(".", "").replace(",", ".")
    elif text.count(",") > 0:
        parts = text.split(",")
        if len(parts) == 2 and len(parts[1]) == 3:
            text = text.replace(",", "")
        else:
            text = text.replace(",", ".")
    elif text.count(".") > 0:
        parts = text.split(".")
        if len(parts) == 2 and len(parts[1]) == 3:
            text = text.replace(".", "")
        elif len(parts) > 2:
            text = text.replace(".", "")
            
    text = re.sub(r"[^0-9.\-]", "", text)
    if not text or text in {"-", ".", "-."}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def parse_date(value):
    text = str(value or "").strip()
    if not text:
        return None
    m = re.search(r"(\d{1,4})[/-](\d{1,2})[/-](\d{1,4})", text)
    if not m:
        return None
    a, b, c = m.groups()
    candidates = []
    if len(a) == 4:
        candidates.append((int(a), int(b), int(c)))
    if len(c) == 4:
        candidates.append((int(c), int(b), int(a)))
        candidates.append((int(c), int(a), int(b)))
    valid = []
    for year, month, day in candidates:
        try:
            dt = datetime(year=year, month=month, day=day)
            valid.append(dt)
        except ValueError:
            pass
    if not valid:
        return None
    return max(valid)


def extract_tab_metrics(rows):
    if not rows:
        return {"metrics": {}, "latestDate": "", "latestDateTs": 0, "rows": 0}

    headers = rows[0]
    width = max(len(r) for r in rows)
    norm_rows = [r + [""] * (width - len(r)) for r in rows]
    if len(headers) < width:
        headers = headers + [f"Col {i+1}" for i in range(len(headers), width)]

    data_rows = norm_rows[1:] if len(norm_rows) > 1 else []
    label_col = [r[0] for r in data_rows] if data_rows else []

    latest_date = ""
    latest_ts = 0
    for label in label_col:
        dt = parse_date(label)
        if dt and dt.timestamp() > latest_ts:
            latest_ts = dt.timestamp()
            latest_date = label

    metrics = {}
    for col_idx in range(width):
        raw_values = [r[col_idx] for r in data_rows]
        parsed_values = [parse_number(v) for v in raw_values]
        numeric_points = [(i, v) for i, v in enumerate(parsed_values) if v is not None]
        if len(numeric_points) < 3:
            continue
        metric_name = headers[col_idx].strip() if col_idx < len(headers) else ""
        if not metric_name:
            metric_name = f"Columna {col_idx + 1}"
        hist = [round(v, 4) for _, v in numeric_points]
        labels = []
        for i, _ in numeric_points:
            lbl = label_col[i] if i < len(label_col) and label_col[i] else f"M{i+1}"
            labels.append(lbl)
        metrics[metric_name] = {
            "valor": hist[-1],
            "hist": hist,
            "labels": labels,
            "min": round(min(hist), 4),
            "max": round(max(hist), 4),
            "avg": round(sum(hist) / len(hist), 4),
        }

    return {
        "metrics": metrics,
        "latestDate": latest_date,
        "latestDateTs": latest_ts,
        "rows": len(rows),
    }


def _cell(row, idx):
    """Safe cell access stripped."""
    if idx < len(row):
        return row[idx].strip()
    return ""


def _pn(row, idx):
    """parse_number from cell."""
    return parse_number(_cell(row, idx))


def _find_date_in_rows(rows, col=0):
    """Return latest datetime found in a column."""
    best, best_ts = None, 0
    for row in rows:
        dt = parse_date(_cell(row, col))
        if dt and dt.timestamp() > best_ts:
            best_ts = dt.timestamp()
            best = _cell(row, col)
    return best or ""


def _series_from_col(rows, date_col, val_col, min_pts=2):
    """Extract (date_label, value) pairs from data rows."""
    pts = []
    for row in rows:
        v = _pn(row, val_col)
        if v is None:
            continue
        label = _cell(row, date_col) or f"M{len(pts)+1}"
        pts.append((label, v))
    if len(pts) < min_pts:
        return None
    return pts


def _make_metric(pts):
    labels = [p[0] for p in pts]
    hist = [round(p[1], 4) for p in pts]
    return {
        "valor": hist[-1] if hist else 0,
        "hist": hist,
        "labels": labels,
        "min": round(min(hist), 4) if hist else 0,
        "max": round(max(hist), 4) if hist else 0,
        "avg": round(sum(hist) / len(hist), 4) if hist else 0,
        "sum": round(sum(hist), 4) if hist else 0,
    }


# ── RC.PD.05: Control de Ingreso a Cilindros ──────────────────────────────────
def parse_rc_pd_05(rows):
    """Parsea RC.PD.05: extrae Kg Ingreso, %H Entrada, %H Salida por calibre (tipo) y cilindros."""
    metrics = {}
    data = rows[3:] if len(rows) > 3 else []
    
    # Lists for overall averages and totals
    h_ent_pts, h_sal_pts, total_kg_pts = [], [], []
    
    # Lists for specific calibers/types
    large_ent_pts, large_sal_pts, large_kg_pts = [], [], []
    medium_ent_pts, medium_sal_pts, medium_kg_pts = [], [], []
    mezclada_ent_pts, mezclada_sal_pts, mezclada_kg_pts = [], [], []
    midget_ent_pts, midget_sal_pts, midget_kg_pts = [], [], []
    tiny_ent_pts, tiny_sal_pts, tiny_kg_pts = [], [], []
    
    # Lists for cylinders
    cil_1_pts, cil_2_pts, cil_3_pts, cil_4_pts = [], [], [], []
    
    latest, latest_ts = "", 0
    for r_idx, row in enumerate(data):
        fecha = _cell(row, 5)
        label = fecha if fecha else f"M{r_idx+1}"
        cil_str = _cell(row, 4)
        
        # Parse Cylinder Number (can be "1", "2", "3", "4")
        cil_num = None
        try:
            m = re.search(r'\d+', cil_str)
            if m:
                cil_num = int(m.group(0))
        except:
            pass
            
        dt = parse_date(fecha)
        if dt and dt.timestamp() > latest_ts:
            latest_ts = dt.timestamp()
            latest = fecha
            
        # Parse metrics per type
        # Large: Kg=8, Ent=9, Sal=10
        l_kg = _pn(row, 8)
        l_ent = _pn(row, 9)
        l_sal = _pn(row, 10)
        
        # Medium: Kg=11, Ent=12, Sal=13
        m_kg = _pn(row, 11)
        m_ent = _pn(row, 12)
        m_sal = _pn(row, 13)
        
        # Mezclada: Kg=14, Ent=15, Sal=16
        mez_kg = _pn(row, 14)
        mez_ent = _pn(row, 15)
        mez_sal = _pn(row, 16)
        
        # Midget: Kg=17, Ent=18, Sal=19
        mid_kg = _pn(row, 17)
        mid_ent = _pn(row, 18)
        mid_sal = _pn(row, 19)
        
        # Tiny: Kg=20, Ent=21, Sal=22
        t_kg = _pn(row, 20)
        t_ent = _pn(row, 21)
        t_sal = _pn(row, 22)
        
        # Horizontal sum of Kilos for this session
        row_kg_total = sum(k for k in (l_kg, m_kg, mez_kg, mid_kg, t_kg) if k is not None)
        
        # Distribute horizontal sum to specific cylinders
        if row_kg_total > 0:
            total_kg_pts.append((label, row_kg_total))
            if cil_num == 1:
                cil_1_pts.append((label, row_kg_total))
            elif cil_num == 2:
                cil_2_pts.append((label, row_kg_total))
            elif cil_num == 3:
                cil_3_pts.append((label, row_kg_total))
            elif cil_num == 4:
                cil_4_pts.append((label, row_kg_total))
                
        # Collect active moistures for session average
        row_ent_vals = [v for v in (l_ent, m_ent, mez_ent, mid_ent, t_ent) if v is not None and 5 < v < 60]
        row_sal_vals = [v for v in (l_sal, m_sal, mez_sal, mid_sal, t_sal) if v is not None and 3 < v < 40]
        
        if row_ent_vals:
            h_ent_pts.append((label, sum(row_ent_vals) / len(row_ent_vals)))
        if row_sal_vals:
            h_sal_pts.append((label, sum(row_sal_vals) / len(row_sal_vals)))
            
        # Collect for individual calibers
        if l_kg: large_kg_pts.append((label, l_kg))
        if l_ent and 5 < l_ent < 60: large_ent_pts.append((label, l_ent))
        if l_sal and 3 < l_sal < 40: large_sal_pts.append((label, l_sal))
        
        if m_kg: medium_kg_pts.append((label, m_kg))
        if m_ent and 5 < m_ent < 60: medium_ent_pts.append((label, m_ent))
        if m_sal and 3 < m_sal < 40: medium_sal_pts.append((label, m_sal))
        
        if mez_kg: mezclada_kg_pts.append((label, mez_kg))
        if mez_ent and 5 < mez_ent < 60: mezclada_ent_pts.append((label, mez_ent))
        if mez_sal and 3 < mez_sal < 40: mezclada_sal_pts.append((label, mez_sal))
        
        if mid_kg: midget_kg_pts.append((label, mid_kg))
        if mid_ent and 5 < mid_ent < 60: midget_ent_pts.append((label, mid_ent))
        if mid_sal and 3 < mid_sal < 40: midget_sal_pts.append((label, mid_sal))
        
        if t_kg: tiny_kg_pts.append((label, t_kg))
        if t_ent and 5 < t_ent < 60: tiny_ent_pts.append((label, t_ent))
        if t_sal and 3 < t_sal < 40: tiny_sal_pts.append((label, t_sal))
        
    # Build series
    if h_ent_pts: metrics["% Humedad Entrada"] = _make_metric(h_ent_pts)
    if h_sal_pts: metrics["% Humedad Salida"] = _make_metric(h_sal_pts)
    if total_kg_pts: metrics["Total Kilos Secado"] = _make_metric(total_kg_pts)
    
    # Calibers
    if large_ent_pts: metrics["Large %H Entrada"] = _make_metric(large_ent_pts)
    if large_sal_pts: metrics["Large %H Salida"] = _make_metric(large_sal_pts)
    if large_kg_pts: metrics["Large Kilos"] = _make_metric(large_kg_pts)
    
    if medium_ent_pts: metrics["Medium %H Entrada"] = _make_metric(medium_ent_pts)
    if medium_sal_pts: metrics["Medium %H Salida"] = _make_metric(medium_sal_pts)
    if medium_kg_pts: metrics["Medium Kilos"] = _make_metric(medium_kg_pts)
    
    if mezclada_ent_pts: metrics["Mezclada %H Entrada"] = _make_metric(mezclada_ent_pts)
    if mezclada_sal_pts: metrics["Mezclada %H Salida"] = _make_metric(mezclada_sal_pts)
    if mezclada_kg_pts: metrics["Mezclada Kilos"] = _make_metric(mezclada_kg_pts)
    
    if midget_ent_pts: metrics["Midget %H Entrada"] = _make_metric(midget_ent_pts)
    if midget_sal_pts: metrics["Midget %H Salida"] = _make_metric(midget_sal_pts)
    if midget_kg_pts: metrics["Midget Kilos"] = _make_metric(midget_kg_pts)
    
    if tiny_ent_pts: metrics["Tiny %H Entrada"] = _make_metric(tiny_ent_pts)
    if tiny_sal_pts: metrics["Tiny %H Salida"] = _make_metric(tiny_sal_pts)
    if tiny_kg_pts: metrics["Tiny Kilos"] = _make_metric(tiny_kg_pts)
    
    # Cylinders
    metrics["Cilindro 1 Kilos"] = _make_metric(cil_1_pts)
    metrics["Cilindro 2 Kilos"] = _make_metric(cil_2_pts)
    metrics["Cilindro 3 Kilos"] = _make_metric(cil_3_pts)
    metrics["Cilindro 4 Kilos"] = _make_metric(cil_4_pts)
    
    return {"metrics": metrics, "latestDate": latest, "latestDateTs": latest_ts, "rows": len(rows)}


# ── RC.PD.08: Rendimiento Almendra Pelada Clasificada ────────────────────────
def parse_rc_pd_08(rows):
    """Parsea RC.PD.08: busca filas MEDIUM/MIDGET/TINY/TOTAL y extrae kg y % corte."""
    metrics = {}
    fecha_sanc = _cell(rows[1], 2) if len(rows) > 1 else ""
    fecha_quebr = _cell(rows[2], 2) if len(rows) > 2 else ""
    latest = fecha_quebr or fecha_sanc
    latest_ts = 0
    for f in (fecha_quebr, fecha_sanc):
        dt = parse_date(f)
        if dt and dt.timestamp() > latest_ts:
            latest_ts = dt.timestamp()

    tipo_map = {}
    for row in rows:
        tipo = _cell(row, 1).upper().strip()
        if tipo in ("MEDIUM", "MIDGET", "TINY", "TOTAL", "PODRIDA", "PEDAZOS", "CHÍA", "CHIA"):
            # col 8 = kg, col 9 col 10 = kg total1ª, col 7 = %corte aprox
            kg = _pn(row, 8)
            pct_corte_row = None
            # row 3 tiene "% Corte" label en col 9
            for c in (7, 6):
                v = _pn(row, c)
                if v and 0 < v < 50:
                    pct_corte_row = v
                    break
            tipo_map[tipo] = {"kg": kg, "pct": pct_corte_row}

    # % Corte general: fila 3 col 6 o col 10
    pct_corte = None
    if len(rows) > 3:
        for c in (6, 10):
            v = _pn(rows[3], c)
            if v and 0 < v < 50:
                pct_corte = v
                break

    label = latest or "L1"
    if tipo_map.get("TOTAL") and tipo_map["TOTAL"]["kg"]:
        metrics["Kg Total Clasificada"] = _make_metric([(label, tipo_map["TOTAL"]["kg"])])
    for tipo_k in ("MEDIUM", "MIDGET", "TINY"):
        d = tipo_map.get(tipo_k)
        if d and d["kg"]:
            metrics[f"Kg {tipo_k}"] = _make_metric([(label, d["kg"])])
    if pct_corte:
        metrics["% Corte"] = _make_metric([(label, pct_corte)])
    return {"metrics": metrics, "latestDate": latest, "latestDateTs": latest_ts, "rows": len(rows)}


# ── RC.PD.09: Deshidratación – Temp y Humedad ────────────────────────────────
def parse_rc_pd_09(rows):
    """Parsea RC.PD.09: extrae temperatura y % humedad por hora de todas las planillas del lote."""
    def check_2h_75c_compliance(temps):
        consecutive = 0
        for t in temps:
            if t is not None and t >= 75.0:
                consecutive += 1
                if consecutive >= 2:
                    return True
            else:
                consecutive = 0
        return False

    def get_max_consecutive_75c(temps):
        max_consec = 0
        consec = 0
        for t in temps:
            if t is not None and t >= 75.0:
                consec += 1
                if consec > max_consec:
                    max_consec = consec
            else:
                consec = 0
        return max_consec

    templates_data = []
    in_data = False
    current_run = None
    
    for r_idx, row in enumerate(rows):
        row_str_1 = re.sub(r'\s+', ' ', _cell(row, 1).upper())
        row_str_9 = re.sub(r'\s+', ' ', _cell(row, 9).upper()) if len(row) > 9 else ""
        row_str_2 = re.sub(r'\s+', ' ', _cell(row, 2).upper()) if len(row) > 2 else ""
        
        # Check if we hit a header row
        if "TEMP DE H" in row_str_1 or "TEMP." in row_str_1 or "TEMP DE H" in row_str_9 or "TEMP." in row_str_9 or "TEMP" in row_str_1 or "TEMP" in row_str_9:
            in_data = True
            current_run = {
                'plla1_temps': [],
                'plla1_hums': [],
                'plla2_temps': [],
                'plla2_hums': []
            }
            templates_data.append(current_run)
            continue
            
        # Check if we hit the end of a template data block
        if "KILOGRAMOS" in row_str_2 or "TOTAL" in row_str_2 or "REGISTRO" in row_str_2 or "CONTROL DE" in row_str_2:
            in_data = False
            current_run = None
            continue
            
        if in_data and current_run is not None:
            # 1. PLLA 1
            hora_1 = _cell(row, 0)
            if hora_1 and ":" in hora_1:
                t_raw_1 = _cell(row, 1).replace("°", "").replace("º", "").replace("C", "").strip()
                t_val_1 = parse_number(t_raw_1)
                if t_val_1 is not None and 20 < t_val_1 < 120:
                    current_run['plla1_temps'].append(t_val_1)
                h_val_1 = _pn(row, 4)
                if h_val_1 is not None and 0 < h_val_1 < 100:
                    current_run['plla1_hums'].append(h_val_1)
                    
            # 2. PLLA 2
            hora_2 = _cell(row, 7) if len(row) > 7 else ""
            if hora_2 and ":" in hora_2:
                t_raw_2 = _cell(row, 9) if len(row) > 9 else ""
                t_raw_2 = t_raw_2.replace("°", "").replace("º", "").replace("C", "").strip()
                t_val_2 = parse_number(t_raw_2)
                if t_val_2 is not None and 20 < t_val_2 < 120:
                    current_run['plla2_temps'].append(t_val_2)
                h_val_2 = _pn(row, 11) if len(row) > 11 else None
                if h_val_2 is not None and 0 < h_val_2 < 100:
                    current_run['plla2_hums'].append(h_val_2)

    all_temps = []
    final_hums = []
    runs_detail = []
    runs_checked = 0
    runs_compliant = 0
    
    for idx, run in enumerate(templates_data):
        # PLLA 1
        if len(run['plla1_temps']) >= 2:
            all_temps.extend(run['plla1_temps'])
            f_hum_1 = run['plla1_hums'][-1] if run['plla1_hums'] else None
            # Filter out initial raw moisture or uncompleted/empty run default values (>= 8.0%)
            if f_hum_1 is not None and f_hum_1 >= 8.0:
                f_hum_1 = None
                
            is_comp = check_2h_75c_compliance(run['plla1_temps'])
            
            # A run is only checked for compliance if it actually operated (meaning it has a valid final moisture)
            if f_hum_1 is not None:
                final_hums.append(f_hum_1)
                runs_checked += 1
                if is_comp:
                    runs_compliant += 1
                    
            runs_detail.append({
                'nombre': f"Planilla {idx+1} - PLLA 1 (Día)",
                'temp_max': max(run['plla1_temps']) if run['plla1_temps'] else None,
                'temp_avg': round(sum(run['plla1_temps'])/len(run['plla1_temps']), 2) if run['plla1_temps'] else None,
                'hum_final': f_hum_1,
                'consec_75c': get_max_consecutive_75c(run['plla1_temps']) if run['plla1_temps'] else 0,
                'cumple_2h_75c': is_comp
            })
            
        # PLLA 2
        if len(run['plla2_temps']) >= 2:
            all_temps.extend(run['plla2_temps'])
            f_hum_2 = run['plla2_hums'][-1] if run['plla2_hums'] else None
            # Filter out initial raw moisture or uncompleted/empty run default values (>= 8.0%)
            if f_hum_2 is not None and f_hum_2 >= 8.0:
                f_hum_2 = None
                
            is_comp = check_2h_75c_compliance(run['plla2_temps'])
            
            # A run is only checked for compliance if it actually operated (meaning it has a valid final moisture)
            if f_hum_2 is not None:
                final_hums.append(f_hum_2)
                runs_checked += 1
                if is_comp:
                    runs_compliant += 1
                    
            runs_detail.append({
                'nombre': f"Planilla {idx+1} - PLLA 2 (Noche)",
                'temp_max': max(run['plla2_temps']) if run['plla2_temps'] else None,
                'temp_avg': round(sum(run['plla2_temps'])/len(run['plla2_temps']), 2) if run['plla2_temps'] else None,
                'hum_final': f_hum_2,
                'consec_75c': get_max_consecutive_75c(run['plla2_temps']) if run['plla2_temps'] else 0,
                'cumple_2h_75c': is_comp
            })
            
    avg_temp = sum(all_temps)/len(all_temps) if all_temps else None
    avg_hum = sum(final_hums)/len(final_hums) if final_hums else None
    compliance_pct = (runs_compliant / runs_checked * 100) if runs_checked > 0 else None
    
    # Latest date
    latest, latest_ts = "", 0
    for r_idx in (2, 3):
        if r_idx < len(rows):
            dt = parse_date(_cell(rows[r_idx], 2))
            if dt and dt.timestamp() > latest_ts:
                latest_ts = dt.timestamp()
                latest = _cell(rows[r_idx], 2)
                
    metrics = {}
    if avg_temp is not None:
        metrics["Temp Deshidratacion C"] = _make_metric([("Proceso", avg_temp)])
    if avg_hum is not None:
        metrics["% Humedad Final"] = _make_metric([("Proceso", avg_hum)])
    if compliance_pct is not None:
        metrics["% Cumplimiento PCC-01"] = _make_metric([("Proceso", compliance_pct)])
        
    return {
        "metrics": metrics,
        "runs_detail": runs_detail,
        "latestDate": latest,
        "latestDateTs": latest_ts,
        "rows": len(rows)
    }


# ── RC.PD.11: Control de Sellado ─────────────────────────────────────────────
def parse_rc_pd_11(rows):
    """Parsea RC.PD.11 - Control de Sellado.
    col1 = día (ej. '16-1'), col3 = lote_trazabilidad, col6=cajas MEDIUM,
    col9=cajas MIDGET, col12=cajas TINY, col13=total cajas, col15=kg total.
    Fila 14 = TOTAL (acumulado del lote).
    """
    metrics = {}
    cajas_med, cajas_mid, cajas_tin, total_caj, kg_tots = [], [], [], [], []
    labels = []
    latest, latest_ts = "", 0
    # Detectar fecha de cabecera (fila 2 o 3 puede tener fecha en col ~2)
    for r_idx in (1, 2, 3):
        if r_idx < len(rows):
            for ci in range(min(5, len(rows[r_idx]))):
                dt = parse_date(_cell(rows[r_idx], ci))
                if dt and dt.timestamp() > latest_ts:
                    latest_ts = dt.timestamp()
                    latest = _cell(rows[r_idx], ci)
    # Iterar filas de datos (5 en adelante, hasta donde haya contenido)
    for row in rows[5:]:
        dia = _cell(row, 1)  # ej. "16-1"
        if not dia or dia == "':":
            continue
        c_med = _pn(row, 6)
        c_mid = _pn(row, 9)
        c_tin = _pn(row, 12)
        t_caj = _pn(row, 13)
        kg_raw = _cell(row, 15).replace(",", "")
        kg = parse_number(kg_raw) if kg_raw else None
        tot = t_caj or (c_med or 0) + (c_mid or 0) + (c_tin or 0)
        if tot and tot > 0:
            labels.append(dia)
            cajas_med.append(c_med or 0)
            cajas_mid.append(c_mid or 0)
            cajas_tin.append(c_tin or 0)
            total_caj.append(tot)
            if kg and kg > 0:
                kg_tots.append(round(kg, 0))
    def make_m(hist):
        if not hist:
            return None
        return {"valor": hist[-1], "hist": hist, "labels": labels[: len(hist)], "min": min(hist), "max": max(hist), "avg": round(sum(hist) / len(hist), 2)}
    if total_caj:
        metrics["Total Cajas Selladas"] = make_m(total_caj)
    if cajas_med:
        metrics["Cajas MEDIUM"] = make_m(cajas_med)
    if cajas_mid:
        metrics["Cajas MIDGET"] = make_m(cajas_mid)
    if cajas_tin:
        metrics["Cajas TINY"] = make_m(cajas_tin)
    if kg_tots:
        metrics["Kg Sellados"] = make_m(kg_tots)
    return {"metrics": metrics, "latestDate": latest, "latestDateTs": latest_ts, "rows": len(rows)}


def parse_rc_pd_10(rows):
    metrics = {}
    latest_date = ""
    latest_ts = 0
    data_rows = []
    for r in rows:
        if len(r) > 1 and r[1].strip():
            date_val = r[1].strip()
            if re.match(r"^\d{1,2}[/-]\d{1,2}", date_val) and "TOTAL" not in date_val.upper():
                data_rows.append(r)
                
    col_mappings = {
        7: "Columna 8",
        10: "Columna 11",
        13: "Columna 14",
        16: "Columna 17",
        19: "Columna 20",
        22: "Columna 23",
        25: "Columna 26",
        30: "Columna 31"
    }
    
    name_map = {
        "Columna 8": "Medium",
        "Columna 11": "Midget",
        "Columna 14": "Tiny",
        "Columna 17": "Chipped",
        "Columna 20": "Broken_AB",
        "Columna 23": "Broken_N",
        "Columna 26": "Broken_E",
        "Columna 31": "Total"
    }
    
    for col_idx, col_name in col_mappings.items():
        pts = []
        for row in data_rows:
            if len(row) > col_idx:
                v = parse_number(row[col_idx])
                if v is not None:
                    label = row[1].strip() or f"M{len(pts)+1}"
                    pts.append((label, v))
                    
                    dt = parse_date(row[1])
                    if dt and dt.timestamp() > latest_ts:
                        latest_ts = dt.timestamp()
                        latest_date = row[1].strip()
                        
        if len(pts) >= 1:
            metrics[col_name] = _make_metric(pts)
            metrics[name_map[col_name]] = _make_metric(pts)
            
    return {
        "metrics": metrics,
        "latestDate": latest_date,
        "latestDateTs": latest_ts,
        "rows": len(rows)
    }


def parse_rc_pd_12(rows, tab_idx=0):
    base = {"metrics": {}, "latestDate": "", "latestDateTs": 0, "rows": len(rows)}
    tabla_rows = []
    tot_ing = 0
    tot_sal = 0
    tot_saldo = 0
    
    # En HTML (get_table) las columnas vacías a la izquierda pueden ser eliminadas
    # y las filas vacías pueden no existir. Busquemos dinámicamente o toleremos shift.
    # Pero las funciones _cell y _pn son seguras.
    ing_cols = [3, 6, 9, 12, 15, 18, 21]
    salida_cols = [4, 7, 10, 13, 16, 19, 22]
    
    for r in rows:
        col_b = _cell(r, 1) # FECHA
        col_c = _cell(r, 2) # PLLA
        
        if col_c and col_c.isdigit():
            caja_ing = sum(_pn(r, i) or 0 for i in ing_cols)
            caja_sal = sum(_pn(r, i) or 0 for i in salida_cols)
            saldo = _pn(r, 24) or 0
            
            if caja_ing == 0 and saldo > 0 and caja_sal == 0:
                caja_ing = saldo
            
            medium_caja_ing = _pn(r, 3) or 0
            medium_caja_sal = _pn(r, 4) or 0
            medium_saldo = _pn(r, 5) or 0
            
            midget_caja_ing = _pn(r, 6) or 0
            midget_caja_sal = _pn(r, 7) or 0
            midget_saldo = _pn(r, 8) or 0
                
            tabla_rows.append({
                "fecha": col_b,
                "plla": col_c,
                "caja_ing": caja_ing,
                "caja_sal": caja_sal,
                "saldo": saldo,
                "lotes": _cell(r, 25),
                "medium_caja_ing": medium_caja_ing,
                "medium_caja_sal": medium_caja_sal,
                "medium_saldo": medium_saldo,
                "midget_caja_ing": midget_caja_ing,
                "midget_caja_sal": midget_caja_sal,
                "midget_saldo": midget_saldo
            })
            tot_ing += caja_ing
            tot_sal += caja_sal

    tot_ing = sum(r["caja_ing"] for r in tabla_rows)
    tot_sal = sum(r["caja_sal"] for r in tabla_rows)
    tot_saldo = tot_ing - tot_sal
        
    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {
        "fecha": "TOTAL",
        "plla": "",
        "caja_ing": tot_ing,
        "caja_sal": tot_sal,
        "saldo": tot_saldo,
        "lotes": ""
    }
    return base

def parse_rc_pd_13(rows, tab_idx=0):
    base = {"metrics": {}, "latestDate": "", "latestDateTs": 0, "rows": len(rows)}
    tabla_rows = []
    
    # Extraer meta de arriba
    fecha_insp = ""
    num_cc = ""
    num_insp = ""
    
    for idx, r in enumerate(rows[:13]):
        # Fecha Inspeccion
        if "FECHA DE INSPECC" in _cell(r, 1).upper() or "FECHA DE INSPECC" in _cell(r, 0).upper():
            fecha_insp = _cell(r, 3) or _cell(r, 2)
            raw_insp = _cell(r, 7) or _cell(r, 6)
            m_insp = re.search(r'\d+', raw_insp)
            if m_insp:
                num_insp = m_insp.group(0)
                if len(num_insp) == 1:
                    num_insp = "0" + num_insp
        # Num CC
        # Buscar el formato XXX/XXXX (ej: 002/2026) en las columnas superiores derecha
        # Evitar sobreescribir si ya encontramos un match en filas anteriores y estamos en filas de abajo
        for col in [8, 9, 10, 7]:
            val = _cell(r, col)
            if "vigente" in val.lower() or "partir de" in val.lower():
                continue
            m = re.search(r'(\d{1,3}/\d{2,4})', val)
            if m:
                num_cc = m.group(1)
                break
            
    header_idx = -1
    for idx, r in enumerate(rows):
        if len(r) > 3 and "TIPO" in r[1].upper() and "CANTIDAD" in r[3].upper():
            header_idx = idx
            break
            
    if header_idx != -1:
        for r_idx in range(header_idx + 1, min(header_idx + 20, len(rows))):
            r = rows[r_idx]
            tipo = _cell(r, 1)
            cantidad = _pn(r, 3) or 0
            lote_exp = _cell(r, 4)
            
            # Solo incluir si hay cantidad > 0 y el tipo no está vacío
            if tipo and cantidad > 0:
                tabla_rows.append({
                    "fecha": fecha_insp,
                    "num_cc": num_cc,
                    "num_insp": num_insp,
                    "tipo": tipo,
                    "cantidad": cantidad,
                    "lote_exp": lote_exp
                })

    base["tabla_rows"] = tabla_rows
    return base



# ── Dispatcher de parsers especializados ─────────────────────────────────────


# ═══════════════════════════════════════════════════════════════════════════════
# PARSERS DE TABLA_ROWS — Columnas específicas para RC.TR.02 (informe trazabilidad)
# Cada función devuelve tabla_rows además de las métricas originales
# ═══════════════════════════════════════════════════════════════════════════════

def _fmt_num(v):
    """Formatea número con separadores para display."""
    if v is None:
        return "—"
    try:
        f = float(v)
        if f == int(f):
            return f"{int(f):,}".replace(",", ".")
        return f"{f:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return str(v)


def _safe_sum(vals):
    """Suma segura ignorando None."""
    nums = [v for v in vals if v is not None]
    return round(sum(nums), 4) if nums else None


# ── RC.PD.02: Registro completo — Columnas A a M (omitida Col L) ───────────────
def parse_rc_pd_02_tabla(rows):
    """
    RC.PD.02 — Resumen Recepción Materia Prima.
    Mapea columnas A a M (indices 0..12), omitiendo Col L (idx 11).
    Columns:
      0: Fecha
      1: N° Guia
      2: Proveedor
      3: Lote Proveedor
      4: Lote Trazabilidad
      5: Procedencia
      6: N° CP.
      7: N° Sacos
      8: Kilos
      9: Peso Caja
      10: Total Cajas
      12: CFO
    """
    base = extract_tab_metrics(rows)

    tabla_rows = []
    sacos_vals = []
    kilos_vals = []
    cajas_vals = []

    headers = [
        "FECHA", "Nº GUIA", "PROVEEDOR",
        "PROCEDENCIA", "Nº CP.", "Nº SACOS", "KILOS", "PESO CAJA", "TOTAL CAJAS"
    ]

    for row in rows:
        fecha = _cell(row, 0)
        if not fecha or any(kw in fecha.upper() for kw in ("FECHA", "BENEFICIADORA", "TOTAL", "REGISTRO")):
            continue
        if not re.search(r"\d{1,2}[/-]\d{1,2}", fecha):
            continue

        sacos = _pn(row, 7)
        kilos = _pn(row, 8)
        peso_caja = _pn(row, 9)
        cajas = _pn(row, 10)

        r_dict = {
            "FECHA": fecha,
            "Nº GUIA": _cell(row, 1),
            "PROVEEDOR": _cell(row, 2),
            "PROCEDENCIA": _cell(row, 5),
            "Nº CP.": _cell(row, 6),
            "Nº SACOS": _fmt_num(sacos) if sacos is not None else "—",
            "KILOS": f"{kilos:.1f}" if kilos is not None else "—",
            "PESO CAJA": _fmt_num(peso_caja) if peso_caja is not None else "—",
            "TOTAL CAJAS": f"{cajas:.1f}" if cajas is not None else "—",
            "_sacos_raw": sacos,
            "_kilos_raw": kilos,
            "_cajas_raw": cajas
        }
        tabla_rows.append(r_dict)
        if sacos is not None: sacos_vals.append(sacos)
        if kilos is not None: kilos_vals.append(kilos)
        if cajas is not None: cajas_vals.append(cajas)

    tot_sacos = _safe_sum(sacos_vals)
    tot_kilos = _safe_sum(kilos_vals)
    tot_cajas = _safe_sum(cajas_vals)

    base["tabla_rows"] = tabla_rows
    base["tabla_headers"] = headers
    base["tabla_total"] = {
        "FECHA": "TOTAL",
        "Nº GUIA": "",
        "PROVEEDOR": "",
        "PROCEDENCIA": "",
        "Nº CP.": "",
        "Nº SACOS": _fmt_num(tot_sacos),
        "KILOS": f"{tot_kilos:.1f}" if tot_kilos is not None else "—",
        "PESO CAJA": "",
        "TOTAL CAJAS": f"{tot_cajas:.1f}" if tot_cajas is not None else "—"
    }
    return base


# ── RC.PD.03: Fecha (col B=1) + Producción Acumulada MPHC Kg ─────────────────
def parse_rc_pd_03_tabla(rows):
    """Genera tabla_rows para RC.PD.03: Fecha + Producción Acumulada MPHC Kg.
    Extrae Kilos del día (col 16) o Kilos Acumulados (col 18) para mostrar Kg reales.
    """
    base = extract_tab_metrics(rows)

    SKIP = {"TOTAL", "FECHA", "REGISTRO", "BENEFICIADORA", "PRECLASIFICADO", "SELECCION", "CONDICIONES"}

    tabla_rows = []
    kg_vals = []
    latest, latest_ts = "", 0

    for row in rows:
        # Buscar fecha en col A(0), B(1), C(2)
        fecha = ""
        for ci in (1, 0, 2):
            v = _cell(row, ci)
            if v and re.search(r"\d{1,2}[/-]\d{1,2}", v):
                if not any(kw in v.upper() for kw in SKIP):
                    fecha = v
                    break
        if not fecha:
            continue

        # Col 16 (idx 16) = Kilos del día, Col 18 (idx 18) = Kilos acumulados
        kg = _pn(row, 16)
        if kg is None or kg <= 0:
            kg = _pn(row, 18)
        if kg is None or kg <= 0:
            for alt in (17, 15, 14, 12, 10):
                v = _pn(row, alt)
                if v is not None and v > 50:
                    kg = v
                    break

        if kg is None:
            continue

        kg_str = _fmt_num(kg)
        # Extract Medium (Bolsas col 6) and Midget (Bolsas col 10) for type filtering
        medium_kg = _pn(row, 6) or 0
        midget_kg = _pn(row, 10) or 0
        tabla_rows.append({"fecha": fecha, "prod_acum_kg": kg_str, "_kg_raw": kg, "medium_kg": medium_kg, "midget_kg": midget_kg})
        kg_vals.append(kg)

        dt = parse_date(fecha)
        if dt and dt.timestamp() > latest_ts:
            latest_ts = dt.timestamp()
            latest = fecha

    total_kg = _safe_sum(kg_vals)
    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {"fecha": "TOTAL", "prod_acum_kg": _fmt_num(total_kg)}
    if latest:
        base["latestDate"] = latest
        base["latestDateTs"] = latest_ts
    return base


# ── RC.PD.05: Fecha (col F=5) + Total kg secado (col AC=28) ──────────────────
def parse_rc_pd_05_tabla(rows):
    """Genera tabla_rows para RC.PD.05: Fecha + Total kg secado (col AC = idx 28).
    Filtra exactamente la celda de Total Kg Secado (col 28 > 100) para evitar celdas vacías o parciales.
    """
    base = parse_rc_pd_05(rows)  # mantener métricas originales

    SKIP = {"TOTAL", "FECHA", "REGISTRO", "BENEFICIADORA", "CILINDRO", "CALIBRE"}

    tabla_rows = []
    kg_vals = []

    for row in rows:
        # Fecha en col F(5) para RC.PD.05
        fecha = ""
        for ci in (5, 1, 0, 2):
            v = _cell(row, ci)
            if v and re.search(r"\d{1,2}[/-]\d{1,2}", v):
                if not any(kw in v.upper() for kw in SKIP):
                    fecha = v
                    break
        if not fecha:
            continue

        # Col 28 (idx 28) = Total Kg Secado acumulado por grupo
        total_kg = _pn(row, 28)
        
        # Eliminado el fallback a otras columnas
        if total_kg is None or total_kg < 100:
            continue

        # Para la misma fecha, nos quedamos con el último valor (que es el Total general del día)
        existing = next((r for r in tabla_rows if r["fecha"] == fecha), None)
        if existing:
            # Reemplazar el valor anterior con el nuevo (que es el acumulado final)
            # Primero restamos el valor anterior de kg_vals
            if existing["_kg_raw"] in kg_vals:
                kg_vals.remove(existing["_kg_raw"])
            
            existing["total_kg"] = _fmt_num(total_kg)
            existing["_kg_raw"] = total_kg
            kg_vals.append(total_kg)
        else:
            tabla_rows.append({"fecha": fecha, "total_kg": _fmt_num(total_kg), "_kg_raw": total_kg})
            kg_vals.append(total_kg)

    # Enriquecer con medium_kg y midget_kg por fecha (Medium col 11, Midget col 17)
    medium_by_fecha = {}
    midget_by_fecha = {}
    for row in rows:
        fecha_tmp = ""
        for ci in (5, 1, 0, 2):
            v = _cell(row, ci)
            if v and re.search(r"\d{1,2}[/-]\d{1,2}", v):
                fecha_tmp = v
                break
        if not fecha_tmp:
            continue
        m_kg = _pn(row, 11) or 0
        mid_kg = _pn(row, 17) or 0
        medium_by_fecha[fecha_tmp] = medium_by_fecha.get(fecha_tmp, 0) + m_kg
        midget_by_fecha[fecha_tmp] = midget_by_fecha.get(fecha_tmp, 0) + mid_kg
    for r in tabla_rows:
        r["medium_kg"] = medium_by_fecha.get(r["fecha"], 0)
        r["midget_kg"] = midget_by_fecha.get(r["fecha"], 0)

    total = _safe_sum(kg_vals)
    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {"fecha": "TOTAL", "total_kg": _fmt_num(total)}
    return base


# ── RC.PD.06: Fecha Salida + Total Kg por planilla ───────────────────────────
def parse_rc_pd_06_from_07_tabla(rows):
    base = extract_tab_metrics(rows)
    tabla_rows = []
    kg_vals = []
    import re
    for row in rows:
        fecha = _cell(row, 1)
        if not fecha or not re.search(r'\d{1,2}[/-]\d{1,2}', fecha): continue
        kg = _pn(row, 6)
        if kg is None or kg < 100: continue
        existing = next((r for r in tabla_rows if r['fecha'] == fecha), None)
        if existing:
            if existing['_kg_raw'] in kg_vals: kg_vals.remove(existing['_kg_raw'])
            existing['total_kg_despacho'] = _fmt_num(kg)
            existing['_kg_raw'] = kg
            kg_vals.append(kg)
        else:
            tabla_rows.append({'fecha': fecha, 'total_kg_despacho': _fmt_num(kg), '_kg_raw': kg})
            kg_vals.append(kg)
    total = sum(kg_vals)
    base['tabla_rows'] = tabla_rows
    base['tabla_total'] = {'fecha': 'TOTAL', 'total_kg_despacho': _fmt_num(total)}
    return base


# ── RC.PD.07: 2 secciones — Salida Cilindros (col B/G) + PLLA (col H/I/Z) ───
def parse_rc_pd_07_tabla(rows, **kwargs):
    """
    RC.PD.07 tiene DOS secciones:
    Sección 1 — Salida de Cilindros a MPS (filas con fecha en col B idx=1):
      Col B(1)=Fecha, Col C-F(2-5)=Kg por calibre, Col G(6)=Total Kg diario
    Sección 2 — Control PLLA sancochado (filas con fecha en col I idx=8):
      Col H(7)=N°PLLA, Col I(8)=Fecha, Col Z(25)=Kg total procesado
    Para el informe RC.TR.02, la tabla de RC.PD.07 muestra la Sección 2 (PLLAs).
    """
    base = extract_tab_metrics(rows)

    tabla_rows = []
    kg_vals = []
    latest, latest_ts = "", 0

    for row in rows:
        fecha_i = _cell(row, 8)   # Col I = fecha PLLA
        plla_h  = _cell(row, 7)   # Col H = N° PLLA

        # Filtrar filas sin PLLA número (col H debe ser dígito 1-20)
        if not plla_h or not re.match(r'^\d+$', plla_h.strip()):
            continue
        # Fecha en col I debe tener patrón de fecha
        if not fecha_i or not re.search(r'\d{1,2}[/-]\d{1,2}', fecha_i):
            continue

        kg_z  = _pn(row, 25)  # Col Z
        kg_aa = _pn(row, 26)  # Col AA
        if kg_z and 0 < kg_z < 100 and kg_aa and kg_aa > 100:
            kg = kg_aa
        else:
            kg = kg_z if (kg_z and 0 < kg_z < 500000) else (kg_aa if (kg_aa and 0 < kg_aa < 500000) else None)

        if kg is None:
            continue
            
        if kwargs.get("tab_name") == "DA 04-CV":
            medium_kg = 0
            midget_kg = 0
        else:
            medium_kg = _pn(row, 13) or 0
            midget_kg = _pn(row, 17) or 0

        tabla_rows.append({
            "fecha": fecha_i,
            "plla": plla_h,
            "kg": _fmt_num(kg),
            "_kg_raw": kg,
            "medium_kg": medium_kg,
            "midget_kg": midget_kg
        })
        kg_vals.append(kg)

        dt = parse_date(fecha_i)
        if dt and dt.timestamp() > latest_ts:
            latest_ts = dt.timestamp()
            latest = fecha_i

    total = _safe_sum(kg_vals)
    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {"fecha": "TOTAL", "plla": "", "kg": _fmt_num(total)}
    if latest:
        base["latestDate"] = latest
        base["latestDateTs"] = latest_ts
    return base


# ── RC.PD.08 (enriquecido): 2 tablas por planilla ───────────────────────────
def parse_rc_pd_08_tabla(rows):
    """
    RC.PD.08 tiene estructura por bloques de planilla:
      - Fila 'Fecha Sancochado': col C(2)=fecha sancochado, col M(12)=N°PLLA
      - Fila 'Fecha Quebrado': col C(2)=fecha quebrado (usamos esta para Tabla A)
      - Fila 'Almendra sancochada Kg:': col E(4)=kg sancochada total
      - Fila 'TOTAL': col K(10)=kg almendra de 1ª + broken (para Tabla B)
    Tabla A (quebrado): Fecha Quebrado + PLLA + Almendra Sancochada Kg
    Tabla B (clasificada): Fecha Quebrado + PLLA + Kg 1ª+Broken (col K TOTAL)
    """
    base = parse_rc_pd_08(rows)  # conservar métricas originales

    tabla_quebrado = []
    tabla_clasificada = []
    kg_sanc_vals = []
    kg_clas_vals = []
    latest, latest_ts = "", 0

    # Variables de estado del bloque actual
    cur_fecha_quebrado = ""
    cur_plla = ""
    cur_kg_sanc = None
    cur_kg_clas = 0
    cur_medium_clas = 0
    cur_midget_clas = 0

    for row in rows:
        if row and isinstance(row, list) and len(row) > 0 and isinstance(row[0], str):
            if any(x in row[0].upper() for x in ("FECHA SANCOCHADO", "FECHA QUEBRADO", "ALMENDRA SANCOCHADA", "MEDIUM", "MIDGET", "TINY", "PEDAZOS", "CHÍA", "CHIA", "TOTAL")):
                row = [""] + row
        col1 = _cell(row, 1)  # Col B (descripción)
        col2 = _cell(row, 2)  # Col C (fecha)
        col4 = _cell(row, 4)  # Col E (kg sancochada)
        col12 = _cell(row, 12)  # Col M (N°PLLA)

        col1_up = col1.upper().strip()

        # Inicio de planilla: fila 'Fecha Sancochado'
        if "FECHA SANCOCHADO" in col1_up:
            # Guardar datos del bloque anterior si hay
            # (reset para nuevo bloque)
            cur_fecha_quebrado = ""
            cur_plla = col12 if col12 and col12.isdigit() else ""
            cur_kg_sanc = None
            cur_kg_clas = 0
            cur_medium_clas = 0
            cur_midget_clas = 0
            continue

        # Fila 'Fecha Quebrado' — esta es la fecha del proceso
        if "FECHA QUEBRADO" in col1_up and col2:
            cur_fecha_quebrado = col2
            dt = parse_date(col2)
            if dt and dt.timestamp() > latest_ts:
                latest_ts = dt.timestamp()
                latest = col2
            continue

        # Fila 'Almendra sancochada Kg:'
        if "ALMENDRA SANCOCHADA KG" in col1_up or ("SANCOCHADA" in col1_up and "KG" in col1_up):
            cur_kg_sanc = _pn(row, 4)  # Col E
            continue
            
        if col1_up == "MEDIUM":
            val = _pn(row, 10)
            if val is not None: cur_medium_clas += val
            
        if col1_up == "MIDGET":
            val = _pn(row, 10)
            if val is not None: cur_midget_clas += val

        # Sumar a clasificada solo Primeras (MEDIUM, MIDGET, TINY), PEDAZOS y CHIA
        if col1_up in ("MEDIUM", "MIDGET", "TINY", "PEDAZOS", "CHÍA", "CHIA"):
            val = _pn(row, 10)  # col K = kg clasificada
            if val is not None:
                cur_kg_clas += val

        # Fila TOTAL de la planilla
        if col1_up == "TOTAL" and cur_fecha_quebrado:
            kg_1ra = cur_kg_clas if cur_kg_clas > 0 else None

            # Tabla A: quebrado
            if cur_kg_sanc is not None and 0 < cur_kg_sanc < 100000:
                tabla_quebrado.append({
                    "fecha": cur_fecha_quebrado,
                    "plla": cur_plla or "—",
                    "kg_sancochada": _fmt_num(cur_kg_sanc),
                    "_kg_raw": cur_kg_sanc,
                    "medium_kg": cur_medium_clas,
                    "midget_kg": cur_midget_clas
                })
                kg_sanc_vals.append(cur_kg_sanc)

            # Tabla B: clasificada
            if kg_1ra is not None and 0 < kg_1ra < 100000:
                tabla_clasificada.append({
                    "fecha": cur_fecha_quebrado,
                    "plla": cur_plla or "—",
                    "kg_clasificada": _fmt_num(kg_1ra),
                    "_kg_raw": kg_1ra,
                    "medium_kg": cur_medium_clas,
                    "midget_kg": cur_midget_clas
                })
                kg_clas_vals.append(kg_1ra)

            # Reset para siguiente planilla
            cur_fecha_quebrado = ""
            cur_plla = ""
            cur_kg_sanc = None
            cur_kg_clas = 0
            cur_medium_clas = 0
            cur_midget_clas = 0

    total_sanc = _safe_sum(kg_sanc_vals)
    total_clas = _safe_sum(kg_clas_vals)

    # Merma = sancochada - clasificada al horno
    merma = None
    merma_pct = None
    if total_sanc and total_clas:
        merma = round(total_sanc - total_clas, 4)
        if total_sanc > 0:
            merma_pct = round(merma / total_sanc * 100, 2)

    base["tabla_quebrado"] = tabla_quebrado
    base["tabla_quebrado_total"] = {
        "fecha": "TOTAL", "plla": "", "kg_sancochada": _fmt_num(total_sanc)
    }
    base["tabla_clasificada"] = tabla_clasificada
    base["tabla_clasificada_total"] = {
        "fecha": "TOTAL", "plla": "", "kg_clasificada": _fmt_num(total_clas)
    }
    base["merma_kg"] = _fmt_num(merma)
    base["merma_pct"] = f"{merma_pct}%" if merma_pct is not None else "—"
    if latest:
        base["latestDate"] = latest
        base["latestDateTs"] = latest_ts
    return base


# ── RC.PD.09: Tabla por bloques de PLLA (impares col G, pares col N) ──────────
def parse_rc_pd_09_tabla(rows):
    base = parse_rc_pd_09(rows)  # conservar métricas originales

    blocks = []
    cur_block = None
    kg_row_state = 0
    
    i = 0
    while i < len(rows):
        row = rows[i]
        c2  = _cell(row, 2)
        g6  = _cell(row, 6)
        k10 = _cell(row, 10)
        n13 = _cell(row, 13)

        if kg_row_state > 0:
            if kg_row_state == 1:
                val_impar = _pn(row, 6)
                val_par = _pn(row, 12)
                ingreso_impar = val_impar if val_impar is not None and val_impar > 0 else _pn(row, 2)
                ingreso_par = val_par if val_par is not None and val_par > 0 else _pn(row, 8)
                if cur_block is not None:
                    cur_block["ingreso_impar"] = ingreso_impar
                    cur_block["ingreso_par"] = ingreso_par
                kg_row_state = 2
                i += 1
                continue
            elif kg_row_state == 2:
                val_impar = _pn(row, 6)
                val_par = _pn(row, 12)
                kg_impar = val_impar if val_impar is not None and val_impar > 0 else _pn(row, 2)
                kg_par = val_par if val_par is not None and val_par > 0 else _pn(row, 8)
                if cur_block is not None:
                    cur_block["kg_impar"] = kg_impar
                    cur_block["kg_par"]   = kg_par
                    blocks.append(cur_block)
                    cur_block = None
                kg_row_state = 0
                i += 1
                continue

        if "KILOGRAMOS" in c2.upper() or "TOTAL" in g6.upper():
            kg_row_state = 1
            i += 1
            continue

        g6_num = None
        if g6 and re.match(r'^\d+$', g6.strip()):
            g6_num = int(g6.strip())

        n13_num = None
        if n13 and re.match(r'^\d+$', n13.strip()):
            n13_num = int(n13.strip())
        elif g6_num is not None and n13 and "Plla" in n13:
            n13_num = g6_num + 1


        if g6_num is not None or n13_num is not None:
            fecha_impar = c2 if (c2 and re.search(r'\d{1,2}[/-]\d{1,2}', c2)) else ""
            fecha_par   = k10 if (k10 and re.search(r'\d{1,2}[/-]\d{1,2}', k10)) else ""
            
            f_sal_impar = ""
            f_sal_par = ""
            if i + 1 < len(rows):
                next_row = rows[i+1]
                nc2 = _cell(next_row, 2)
                nk10 = _cell(next_row, 10)
                f_sal_impar = nc2 if (nc2 and re.search(r'\d{1,2}[/-]\d{1,2}', nc2)) else ""
                f_sal_par = nk10 if (nk10 and re.search(r'\d{1,2}[/-]\d{1,2}', nk10)) else ""
            
            hum_ingreso_impar = None
            hum_salida_impar = None
            hum_ingreso_par = None
            hum_salida_par = None
            
            j = i + 1
            while j < len(rows):
                look_row = rows[j]
                lc2 = _cell(look_row, 2).upper()
                lg6 = _cell(look_row, 6).upper()
                if "KILOGRAMOS" in lc2 or "TOTAL" in lg6:
                    break
                
                h1 = _pn(look_row, 4)
                if h1 is not None and 0 < h1 < 100:
                    if hum_ingreso_impar is None: hum_ingreso_impar = h1
                    hum_salida_impar = h1
                
                h2 = _pn(look_row, 11)
                if h2 is not None and 0 < h2 < 100:
                    if hum_ingreso_par is None: hum_ingreso_par = h2
                    hum_salida_par = h2
                    
                j += 1

            cur_block = {
                "plla_impar": str(g6_num) if g6_num else "",
                "fecha_impar": fecha_impar,
                "f_salida_impar": f_sal_impar,
                "hum_ingreso_impar": hum_ingreso_impar,
                "hum_salida_impar": hum_salida_impar,
                
                "plla_par": str(n13_num) if n13_num else "",
                "fecha_par": fecha_par,
                "f_salida_par": f_sal_par,
                "hum_ingreso_par": hum_ingreso_par,
                "hum_salida_par": hum_salida_par,
                
                "ingreso_impar": None,
                "ingreso_par": None,
                "kg_impar": None,
                "kg_par": None,
            }
            
            i += 1
            continue
            
        i += 1

    flat_rows = []
    latest, latest_ts = "", 0
    kg_vals = []
    ingreso_vals = []
    
    # Collect these for Quality metrics
    f_ing = []
    f_sal = []
    h_ing = []
    h_sal = []

    for b in blocks:
        if b["plla_impar"] and b["kg_impar"] is not None:
            # For Production report
            flat_rows.append({
                "plla": b["plla_impar"],
                "fecha": b["f_salida_impar"] or "—",
                "kg_salida": _fmt_num(b["kg_impar"]),
                "_kg_raw": b["kg_impar"],
                "_plla_num": int(b["plla_impar"]) if b["plla_impar"].isdigit() else 999
            })
            kg_vals.append(b["kg_impar"])
            if b.get("ingreso_impar") is not None:
                ingreso_vals.append(b["ingreso_impar"])
            
            # For Quality report
            f_ing.append(b["fecha_impar"] or "—")
            f_sal.append(b["f_salida_impar"] or "—")
            h_ing.append(f"{b['hum_ingreso_impar']}%" if b['hum_ingreso_impar'] is not None else "—")
            h_sal.append(f"{b['hum_salida_impar']}%" if b['hum_salida_impar'] is not None else "—")
            
            dt = parse_date(b["f_salida_impar"])
            if dt and dt.timestamp() > latest_ts:
                latest_ts = dt.timestamp()
                latest = b["f_salida_impar"]

        if b["plla_par"] and b["kg_par"] is not None:
            # For Production report
            flat_rows.append({
                "plla": b["plla_par"],
                "fecha": b["f_salida_par"] or "—",
                "kg_salida": _fmt_num(b["kg_par"]),
                "_kg_raw": b["kg_par"],
                "_plla_num": int(b["plla_par"]) if b["plla_par"].isdigit() else 999
            })
            kg_vals.append(b["kg_par"])
            if b.get("ingreso_par") is not None:
                ingreso_vals.append(b["ingreso_par"])
            
            # For Quality report
            f_ing.append(b["fecha_par"] or "—")
            f_sal.append(b["f_salida_par"] or "—")
            h_ing.append(f"{b['hum_ingreso_par']}%" if b['hum_ingreso_par'] is not None else "—")
            h_sal.append(f"{b['hum_salida_par']}%" if b['hum_salida_par'] is not None else "—")
            
            dt = parse_date(b["fecha_par"])
            if dt and dt.timestamp() > latest_ts:
                latest_ts = dt.timestamp()
                latest = b["fecha_par"]

    flat_rows.sort(key=lambda x: x["_plla_num"])
    for r in flat_rows:
        del r["_plla_num"]

    total_kg = _safe_sum(kg_vals)
    total_ingreso = _safe_sum(ingreso_vals)
    
    merma = None
    merma_pct = None
    if total_ingreso and total_kg:
        merma = round(total_ingreso - total_kg, 4)
        if total_ingreso > 0:
            merma_pct = round(merma / total_ingreso * 100, 2)

    base["tabla_rows"] = flat_rows
    base["tabla_total"] = {
        "plla": "TOTAL",
        "fecha": "",
        "kg_salida": _fmt_num(total_kg),
        "_kg_raw": total_kg,
    }
    base["tabla_total_general"] = _fmt_num(total_kg)
    base["merma_kg"] = _fmt_num(merma)
    base["merma_pct"] = f"{merma_pct}%" if merma_pct is not None else "—"
    
    # Store Quality fields into metrics
    if "metrics" not in base: base["metrics"] = {}
    
    base["metrics"]["Fecha Ingreso"] = {"valor": "-", "hist": f_ing, "labels": f_ing}
    base["metrics"]["Fecha Salida"] = {"valor": "-", "hist": f_sal, "labels": f_ing}
    base["metrics"]["Humedad Ingreso"] = {"valor": "-", "hist": h_ing, "labels": f_ing}
    base["metrics"]["Humedad Salida"] = {"valor": "-", "hist": h_sal, "labels": f_ing}

    if latest:
        base["latestDate"] = latest
        base["latestDateTs"] = latest_ts
    return base
# ──
def parse_rc_pd_11_tabla(rows, tab_idx=0):
    base = parse_rc_pd_11(rows)

    is_first_5 = (tab_idx < 5)
    cajas_top_col = 13   # Col N
    cajas_bot_col = 14 if is_first_5 else 15  # Col O si 1-5, Col P si 6+
    kilos_top_col = 15 if is_first_5 else 16  # Col P si 1-5, Col Q si 6+
    kilos_bot_col = 15 if is_first_5 else 16  # Col P si 1-5, Col Q si 6+

    tabla_rows = []
    cajas_vals = []
    kilos_vals = []
    latest, latest_ts = "", 0
    
    plla_dict = {}
    plla_order = []
    
    for r in rows[5:]:
        col_b = _cell(r, 1) # Fecha
        col_c = _cell(r, 2) # PLLA
        col_d = _cell(r, 3) # Lote
        
        if col_c and col_c.isdigit():
            plla = col_c
            if plla not in plla_dict:
                plla_dict[plla] = {"top": r, "bot": None, "fecha": col_b, "lote": col_d}
                plla_order.append(plla)
                
                if re.search(r"\d{1,2}[/-]\d{1,2}", col_b):
                    dt = parse_date(col_b)
                    if dt and dt.timestamp() > latest_ts:
                        latest_ts = dt.timestamp()
                        latest = col_b
            else:
                plla_dict[plla]["bot"] = r
                
    for plla in plla_order:
        item = plla_dict[plla]
        r_top = item["top"]
        r_bot = item["bot"]
        
        cajas_top = _pn(r_top, cajas_top_col) or 0
        cajas_bot = _pn(r_bot, cajas_bot_col) if r_bot else 0
        cajas_sum = cajas_top + cajas_bot

        kilos_top = _pn(r_top, kilos_top_col) or 0
        kilos_bot = _pn(r_bot, kilos_bot_col) if r_bot else 0
        kilos_sum = kilos_top + kilos_bot

        medium_cajas = _pn(r_top, 6) or 0
        midget_cajas = _pn(r_top, 9) or 0

        tabla_rows.append({
            "fecha": item["fecha"],
            "plla": plla,
            "lote": item["lote"],
            "cajas": _fmt_num(cajas_sum),
            "kilos": _fmt_num(kilos_sum),
            "_cajas_raw": cajas_sum,
            "_kilos_raw": kilos_sum,
            "medium_cajas": medium_cajas,
            "medium_kg": medium_cajas * 20 if medium_cajas else 0,
            "midget_cajas": midget_cajas,
            "midget_kg": midget_cajas * 20 if midget_cajas else 0
        })
        cajas_vals.append(cajas_sum)
        kilos_vals.append(kilos_sum)

    tot_cajas = _safe_sum(cajas_vals)
    tot_kilos = _safe_sum(kilos_vals)

    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {
        "fecha": "TOTAL",
        "plla": "",
        "lote": "",
        "cajas": _fmt_num(tot_cajas),
        "kilos": _fmt_num(tot_kilos),
        "_cajas_raw": tot_cajas,
        "_kilos_raw": tot_kilos
    }
    if latest:
        base["latestDate"] = latest
        base["latestDateTs"] = latest_ts
    return base

def parse_rc_pd_10_tabla(rows, tab_idx=0, tab_name=""):
    """
    RC.PD.10:
      Col B(1)=Fecha, Col C(2)=N°PLLA, Col AE(30)=Total Cajas
      Kilos=20 (fijo), TotalKg=Cajas×20
      Mini tabla: Chía=último col AB(27), Chala=último col AD(29), Sobrón=penúlt. col AC(28)
    """
    base = parse_rc_pd_10(rows)  # conservar métricas originales

    tabla_rows = []
    cajas_vals = []
    kg_vals = []
    ac_vals = []  # Sobrón: acumula valores de col AC en filas de datos

    # Chía (AB) y Chala (AD) vienen de la fila TOTAL
    # Sobrón (AC) es el penúltimo dato = último valor de AC en filas de datos
    mini_chia = None
    mini_chala = None
    total_salida_horno = None

    for row in rows:
        # Soporte para el nuevo formato compacto
        fecha = _cell(row, 1)   # Col B (nuevo) o Col B (viejo)
        plla_idx = 2
        cajas_idx = 30

        fecha_en_col0 = False
        if not re.match(r"^\d{1,2}[/-]\d{1,2}", fecha):
            fecha = _cell(row, 0)  # Si la fecha está en Col A
            plla_idx = 1
            cajas_idx = 3
            fecha_en_col0 = True

        is_data_row = bool(fecha) and re.match(r"^\d{1,2}[/-]\d{1,2}", fecha) and "TOTAL" not in fecha.upper()

        # Detectar fila TOTAL (sin fecha): Chía=AB total, Chala=AD total, Salida Horno=D total
        if not is_data_row:
            v_ab = _pn(row, 27)
            v_ad = _pn(row, 29)
            v_salida = _pn(row, 3)
            
            if v_ab is not None or v_ad is not None or v_salida is not None:
                if mini_chia is None and v_ab is not None:
                    mini_chia = v_ab
                if mini_chala is None and v_ad is not None:
                    mini_chala = v_ad
                if total_salida_horno is None and v_salida is not None:
                    total_salida_horno = v_salida
            continue

        plla = _cell(row, plla_idx)
        if tab_name == "RG 02-CV" and fecha == "13-2" and (not plla or str(plla).strip() == "-" or str(plla).strip() == "—"):
            plla = "14"
        plla_str = str(plla).strip().split('.')[0].lstrip('0')
        if plla_str == '9' and tab_name == 'RG 01-CV':
            continue

        cajas = _pn(row, cajas_idx)
        if cajas is None and cajas_idx == 30:
            cajas = _pn(row, 4)  # Puede estar en Col E (nuevo)
            if cajas is None:
                cajas = _pn(row, 3)  # O en Col D (nuevo)

        if cajas is None:
            continue

        kilos_fijo = 20
        total_kg = round(cajas * kilos_fijo, 4) if cajas else None

        medium_cajas = _pn(row, 7) or 0
        midget_cajas = _pn(row, 10) or 0
        tabla_rows.append({
            "fecha": fecha,
            "plla": plla or "—",
            "cajas": _fmt_num(cajas),
            "kilos": str(kilos_fijo),
            "total_kg": _fmt_num(total_kg),
            "_cajas_raw": cajas,
            "_totalkg_raw": total_kg
        ,
            "medium_cajas": medium_cajas,
            "medium_kg": medium_cajas * 20 if medium_cajas else 0,
            "midget_cajas": midget_cajas,
            "midget_kg": midget_cajas * 20 if midget_cajas else 0
        })
        if cajas:
            cajas_vals.append(cajas)
        if total_kg:
            kg_vals.append(total_kg)

        # Sobrón: acumular valor de col AC (28) de cada fila de datos
        v_ac = _pn(row, 28)
        if v_ac is not None:
            ac_vals.append(v_ac)

    total_cajas = _safe_sum(cajas_vals)
    total_kg_all = _safe_sum(kg_vals)

    # Sobrón = último valor de AC de las filas de datos
    # (el dato que está justo antes de la fila de totales)
    mini_sobron = ac_vals[-1] if ac_vals else None

    # Calcular merma: total salida horno vs total cajas*20
    # Se calcula como "total_salida_horno (del 09) - total_kg_all"
    merma = None
    merma_pct = None
    if total_salida_horno is not None and total_kg_all is not None:
        merma = round(total_salida_horno - total_kg_all, 4)
        merma_pct = round(merma / total_salida_horno * 100, 2) if total_salida_horno else None

    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {
        "fecha": "TOTAL",
        "plla": "",
        "cajas": _fmt_num(total_cajas),
        "kilos": "20",
        "total_kg": _fmt_num(total_kg_all),
        "_cajas_raw": total_cajas,
        "_total_kg_raw": total_kg_all
    }
    base["mini_tabla"] = [
        {"tipo": "Chía", "kg": _fmt_num(mini_chia)},
        {"tipo": "Chala", "kg": _fmt_num(mini_chala)},
        {"tipo": "Sobrón", "kg": _fmt_num(mini_sobron)},
    ]
    if merma is not None:
        if merma == int(merma):
            merma_str = str(int(merma))
        else:
            merma_str = f"{merma:.1f}".replace(".", ",")
    else:
        merma_str = "—"
    base["merma_kg"] = merma_str
    base["merma_pct"] = f"{merma_pct}%" if merma_pct is not None else "—"
    return base


_CUSTOM_PARSERS = {
    "RC.PD.02": parse_rc_pd_02_tabla,
    "RC.PD.03": parse_rc_pd_03_tabla,
    "RC.PD.05": parse_rc_pd_05_tabla,
    "RC.PD.06": parse_rc_pd_06_from_07_tabla,
    "RC.PD.07": parse_rc_pd_07_tabla,
    "RC.PD.08": parse_rc_pd_08_tabla,
    "RC.PD.09": parse_rc_pd_09_tabla,
    "RC.PD.10": parse_rc_pd_10_tabla,
    "RC.PD.11": parse_rc_pd_11_tabla,
    "RC.PD.12": parse_rc_pd_12,
    "RC.PD.13": parse_rc_pd_13,
}


def parse_tab(code, rows, tab_idx=0, tab_name=""):
    """Usa parser especializado si existe, sino el genérico."""
    fn = _CUSTOM_PARSERS.get(code)
    if fn:
        try:
            return fn(rows, tab_idx=tab_idx, tab_name=tab_name)
        except TypeError:
            try:
                return fn(rows, tab_idx=tab_idx)
            except TypeError:
                return fn(rows)
    return extract_tab_metrics(rows)


def summarize_record(code, sheet_id):
    time.sleep(2.0)
    record = {
        "codigo": code,
        "sheetId": sheet_id,
        "link": f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit",
        "status": "ok",
        "error": "",
        "tabs": [],
        "tabsCount": 0,
        "latestTab": "",
        "latestDate": "",
        "byTab": {},
        "metrics": {},
    }

    try:
        tabs = get_tabs(sheet_id)
        # Filtrar pestañas archivadas con fecha
        tabs = [t for t in tabs if not re.search(r'\d{8}', t["name"])]
        record["tabs"] = [t["name"] for t in tabs]
        record["tabsCount"] = len(tabs)
        record["latestTab"] = tabs[-1]["name"] if tabs else ""

        metric_pool = {}
        best_date_ts = 0

        for tab_idx, tab in enumerate(tabs):
            try:
                if code in ("RC.PD.09", "RC.PD.13"):
                    rows = get_sheet_rows_csv(sheet_id, tab["gid"])
                else:
                    rows = get_table(sheet_id, tab["gid"])
                info = parse_tab(code, rows, tab_idx=tab_idx, tab_name=tab["name"])
                record["byTab"][tab["name"]] = {
                    "rows": info["rows"],
                    "metrics": info["metrics"],
                    "latestDate": info["latestDate"],
                    "runs_detail": info.get("runs_detail", []),
                    # Campos de tabla_rows para RC.TR.02
                    "tabla_rows": info.get("tabla_rows", []),
                    "tabla_headers": info.get("tabla_headers", []),
                    "tabla_total": info.get("tabla_total", {}),
                    "tabla_quebrado": info.get("tabla_quebrado", []),
                    "tabla_quebrado_total": info.get("tabla_quebrado_total", {}),
                    "tabla_clasificada": info.get("tabla_clasificada", []),
                    "tabla_clasificada_total": info.get("tabla_clasificada_total", {}),
                    "mini_tabla": info.get("mini_tabla", []),
                    "merma_kg": info.get("merma_kg", "—"),
                    "merma_pct": info.get("merma_pct", "—"),
                    "tabla_total_general": info.get("tabla_total_general", "—"),
                }
                if info["latestDateTs"] > best_date_ts:
                    best_date_ts = info["latestDateTs"]
                    record["latestDate"] = info["latestDate"]

                for metric_name, metric in info["metrics"].items():
                    if "avg" not in metric:
                        continue
                    if metric_name not in metric_pool:
                        metric_pool[metric_name] = []
                    metric_pool[metric_name].append((tab["name"], metric["avg"]))
            except Exception:
                record["byTab"][tab["name"]] = {
                    "rows": 0,
                    "metrics": {},
                    "latestDate": "",
                }

        for metric_name, values in metric_pool.items():
            labels = [tab_name for tab_name, _ in values]
            hist = [round(val, 4) for _, val in values]
            record["metrics"][metric_name] = {
                "valor": hist[-1],
                "hist": hist,
                "labels": labels,
                "min": round(min(hist), 4),
                "max": round(max(hist), 4),
                "avg": round(sum(hist) / len(hist), 4),
            }

    except Exception as ex:
        record["status"] = "error"
        record["error"] = str(ex)

    return record


def build_all():
    return {code: summarize_record(code, sheet_id) for code, sheet_id in PRODUCTION_SHEETS.items()}


def write_files(payload):
    json_text = json.dumps(payload, ensure_ascii=False, indent=2)
    out_dir = Path(__file__).parent.parent / "core" / "memoria_calculos"
    (out_dir / "datos_generados_produccion_rc_pd.json").write_text(json_text, encoding="utf-8")
    js_content = "window.PRODUCCION_AGGREGATES_GENERATED = " + json_text + ";\nwindow.PRODUCCION_AGGREGATES = window.PRODUCCION_AGGREGATES_GENERATED;"
    (out_dir / "datos_generados_produccion_rc_pd.js").write_text(js_content, encoding="utf-8")


def fetch_csv_text(url):
    last_error = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=45) as response:
                return response.read().decode("utf-8", "ignore")
        except Exception as error:
            last_error = error
            time.sleep(1.0 * (attempt + 1))
    raise last_error


def get_sheet_rows_csv(sheet_id, gid):
    """Devuelve lista de filas (listas de strings) preservando posicion de filas vacias."""
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}&t={int(time.time())}"
    text = fetch_csv_text(url)
    reader = csv.reader(io.StringIO(text))
    return list(reader)


def extract_lote_info_from_csv(rows):
    """Extrae D6, E6, rango de CPs y ultimo valor no-vacio de columna I del RC.PD.02."""
    def safe_cell(r_idx, c_idx):
        if r_idx < len(rows):
            row = rows[r_idx]
            if c_idx < len(row):
                return rows[r_idx][c_idx].strip()
        return ""

    # Fila 6 = indice 5 (0-based); D=3, E=4
    lote_proveedor = safe_cell(5, 3)
    lote_trazabilidad = safe_cell(5, 4)

    # Identificar columna CP- dinamicamente (normalmente indice 6, columna G)
    cp_idx = 6
    if len(rows) > 3:
        headers = [h.strip().upper() for h in rows[3]]
        for idx, h in enumerate(headers):
            if "CP" in h:
                cp_idx = idx
                break

    # Recolectar todos los CPs del lote (desde fila 6 = indice 5)
    cps = []
    if cp_idx != -1:
        for r_idx in range(5, len(rows)):
            row = rows[r_idx]
            if len(row) > cp_idx:
                val = row[cp_idx].strip()
                if val:
                    cps.append(val)

    cp_min = cps[0] if cps else ""
    cp_max = cps[-1] if len(cps) > 1 else (cps[0] if cps else "")

    # Identificar columna CAJAS dinamicamente (normalmente indice 10)
    cajas_idx = 10
    if len(rows) > 3:
        headers = [h.strip().upper() for h in rows[3]]
        for idx, h in enumerate(headers):
            if "CAJAS" in h:
                cajas_idx = idx
                break

    # Sum kilos of all valid data rows and count receptions
    total_kilos = 0
    recepciones_count = 0
    total_cajas = 0
    proveedor = ""
    for r_idx in range(5, len(rows)):
        row = rows[r_idx]
        if len(row) > 8:
            date_val = row[0].strip()
            kilos_val = row[8].strip()
            prov_val = row[2].strip() if len(row) > 2 else ""
            if date_val and kilos_val:
                if "TOTAL" not in date_val.upper() and "TOTAL" not in prov_val.upper():
                    kilos = parse_number(kilos_val)
                    if kilos is not None and kilos > 0:
                        total_kilos += kilos
                        recepciones_count += 1
                    
                    if not proveedor and prov_val:
                        proveedor = prov_val
                    
                    if len(row) > cajas_idx and cajas_idx != -1:
                        cajas_val = row[cajas_idx].strip()
                        cajas = parse_number(cajas_val)
                        if cajas is not None and cajas > 0:
                            total_cajas += cajas

    return {
        "lote_proveedor": lote_proveedor,
        "lote_trazabilidad": lote_trazabilidad,
        "proveedor": proveedor,
        "recepcion_mp": total_kilos if total_kilos > 0 else None,
        "recepciones_count": recepciones_count,
        "cajas_recepcion": int(total_cajas) if total_cajas > 0 else None,
        "cp_min": cp_min,
        "cp_max": cp_max,
    }


def extract_exportado_pd11_from_csv(rows):
    """Extrae dinámicamente el detalle de exportación del RC.PD.11 (ej. '200 MED - 600 MID')."""
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            val_str = (val or "").strip()
            if "MED" in val_str.upper() and "MID" in val_str.upper():
                return val_str
    # Fallback si no se encuentra
    if len(rows) > 22 and len(rows[22]) > 3:
        raw = (rows[22][3] or "").strip()
        if raw:
            val = parse_number(raw)
            return val if val is not None else raw
    return None


def parse_rc_pd_15_almacen(rows):
    records = {}
    for row in rows:
        if len(row) > 32:
            ia_val = str(row[21] or "").strip() if len(row) > 21 else ""
            if not ia_val and len(row) > 23:
                ia_val = str(row[23] or "").strip()
            
            if ia_val:
                val_cajas = parse_number(row[32])
                if val_cajas is not None:
                    records[ia_val] = val_cajas
    return records


def parse_rc_pd_15_oferta(rows):
    import re
    records = []
    for row in rows:
        if len(row) < 6: continue
        
        raw_contrato_mp = str(row[0] or "").strip()
        contrato_mp = ""
        if raw_contrato_mp.isdigit():
            contrato_mp = raw_contrato_mp.zfill(2)
            
        contrato = str(row[2] or "").strip()
        
        raw_factura = str(row[3] or "").strip()
        factura = re.sub(r'^[A-Za-z]+[- ]*', '', raw_factura)
        
        cliente = str(row[5] or "").strip()
        
        if not cliente and not factura and not contrato:
            continue
            
        if "saldos 2024" in cliente.lower() or "ingresos almacenes" in cliente.lower():
            continue
            
        if cliente == 'Transportista /CLIENTE':
            continue
            
        lotes = []
        for cell in row[4:]:
            text = str(cell or "").strip()
            if text.startswith('IA-') or 'Conv' in text or 'Org' in text or 'FT' in text:
                lotes.append(text)
                
        lote_proveedor_oficial = str(row[25]).strip() if len(row) > 25 else ""
        
        if lotes or factura or cliente or lote_proveedor_oficial:
            records.append({
                'factura': factura,
                'cliente': cliente,
                'contrato': contrato,
                'contrato_mp': contrato_mp,
                'lotes_encontrados': lotes,
                'lote_proveedor_oficial': lote_proveedor_oficial
            })
    return records


def build_lote_info_pd02():
    """Para cada pestaña combina RC.PD.02(D6,E6,last I) + RC.PD.11(D23 exportado) + RC.PD.13(num_cc, num_insp)."""
    sheet_id = PRODUCTION_SHEETS["RC.PD.02"]
    sheet11_id = PRODUCTION_SHEETS["RC.PD.11"]
    sheet13_id = PRODUCTION_SHEETS.get("RC.PD.13", "")
    sheet15_id = PRODUCTION_SHEETS.get("RC.PD.15", "")
    result = {}
    try:
        tabs = get_tabs(sheet_id)
        # Filtrar pestañas archivadas con fecha
        tabs = [t for t in tabs if not re.search(r'\d{8}', t["name"])]
        tabs11 = get_tabs(sheet11_id)
        tabs11_by_name = {t["name"]: t for t in tabs11}
        
        tabs13 = get_tabs(sheet13_id) if sheet13_id else []
        tabs13_by_name = {t["name"]: t for t in tabs13}
        
        records15 = []
        almacen15 = {}
        if sheet15_id:
            try:
                tabs15 = get_tabs(sheet15_id)
                oferta_tab = next((t for t in tabs15 if "OFERTA" in t["name"].upper()), None)
                if oferta_tab:
                    rows15 = get_sheet_rows_csv(sheet15_id, oferta_tab["gid"])
                    records15 = parse_rc_pd_15_oferta(rows15)
                
                almacen_tab = next((t for t in tabs15 if "ALMACEN DE PT EL ALTO-2026" in t["name"].upper()), None)
                if almacen_tab:
                    rows15_alm = get_sheet_rows_csv(sheet15_id, almacen_tab["gid"])
                    almacen15 = parse_rc_pd_15_almacen(rows15_alm)
            except Exception as exc:
                print(f"Error fetching RC.PD.15: {exc}")

        for tab in tabs:
            import time
            time.sleep(1.0)
            try:
                rows = get_sheet_rows_csv(sheet_id, tab["gid"])
                info = extract_lote_info_from_csv(rows)
                
                # Integrar RC.PD.11
                tab11 = tabs11_by_name.get(tab["name"])
                if tab11:
                    rows11 = get_sheet_rows_csv(sheet11_id, tab11["gid"])
                    info["exportado"] = extract_exportado_pd11_from_csv(rows11)
                else:
                    info["exportado"] = None
                    
                # Integrar RC.PD.13 (Conocimiento de Carga e Inspeccion)
                tab13 = tabs13_by_name.get(tab["name"])
                if tab13:
                    rows13 = get_sheet_rows_csv(sheet13_id, tab13["gid"])
                    info13 = parse_rc_pd_13(rows13)
                    if info13.get("tabla_rows"):
                        info["conocimiento_carga"] = info13["tabla_rows"][0].get("num_cc", "")
                        info["inspeccion_num"] = info13["tabla_rows"][0].get("num_insp", "")
                    else:
                        info["conocimiento_carga"] = ""
                        info["inspeccion_num"] = ""
                else:
                    info["conocimiento_carga"] = ""
                    info["inspeccion_num"] = ""

                result[tab["name"]] = info
            except Exception as exc:
                result[tab["name"]] = {
                    "lote_proveedor": "",
                    "lote_trazabilidad": "",
                    "proveedor": "",
                    "recepcion_mp": None,
                    "exportado": None,
                    "conocimiento_carga": "",
                    "inspeccion_num": "",
                    "cp_min": "",
                    "cp_max": "",
                    "error": str(exc),
                }

        # Mapear RC.PD.15 a los lotes en result
        def norm_lote(text):
            text = text.upper().replace(' ', '').replace('.', '')
            if 'CONV' in text:
                nums = re.findall(r'\d+', text)
                if nums: return f'CONV{int(nums[0])}'
            if 'ORG' in text:
                nums = re.findall(r'\d+', text)
                if nums: return f'ORG{int(nums[0])}'
            return text
            
        lote_to_prov = {}
        for prov_lote, info in result.items():
            traz = str(info.get('lote_trazabilidad', ''))
            lote_to_prov[norm_lote(traz)] = prov_lote
            
        def normalize_prov(p):
            s = p.upper().replace(' ', '').replace('/', '-').replace('_', '-')
            s = s.replace('-CV', '').replace('-26', '')
            return s
            
        norm_result_keys = {normalize_prov(k): k for k in result.keys()}
            
        for rec in records15:
            oficial_prov = rec.get('lote_proveedor_oficial', '')
            norm_oficial = normalize_prov(oficial_prov)
            
            if norm_oficial and norm_oficial in norm_result_keys:
                real_prov = norm_result_keys[norm_oficial]
                result[real_prov]["comercializacion"] = {
                    "factura": rec.get('factura', ''),
                    "cliente": rec.get('cliente', ''),
                    "contrato": rec.get('contrato', ''),
                    "contrato_mp": rec.get('contrato_mp', '')
                }
                continue

            lotes_str = " ".join(rec.get('lotes_encontrados', [])).upper().replace('.', '')
            is_conv = 'CONV' in lotes_str
            is_org = 'ORG' in lotes_str
            
            nums = re.findall(r'\d+', lotes_str)
            nums = list(dict.fromkeys(nums))
            
            normalized_lotes = []
            for num in nums:
                if len(num) <= 3 and int(num) > 0:
                    if is_conv: normalized_lotes.append(f'CONV{int(num)}')
                    if is_org: normalized_lotes.append(f'ORG{int(num)}')
                    
            for nl in normalized_lotes:
                if nl in lote_to_prov:
                    prov_lote = lote_to_prov[nl]
                    result[prov_lote]["comercializacion"] = {
                        "factura": rec.get("factura", ""),
                        "cliente": rec.get("cliente", ""),
                        "contrato": rec.get("contrato", ""),
                        "contrato_mp": rec.get("contrato_mp", "")
                    }
                    
        result["_almacen_pt_el_alto"] = almacen15
                    
    except Exception as exc:
        result["_error"] = str(exc)
    return result


def write_lote_info(payload):
    json_text = json.dumps(payload, ensure_ascii=False, indent=2)
    out_dir = Path(__file__).parent.parent / "core" / "memoria_calculos"
    (out_dir / "metadatos_lotes_produccion.json").write_text(json_text, encoding="utf-8")
    (out_dir / "metadatos_lotes_produccion.js").write_text(
        "window.METADATOS_LOTES_PRODUCCION = " + json_text + ";",
        encoding="utf-8",
    )
    # Asegurar copia en Produccion si estamos en la raíz, o viceversa
    try:
        for p_dir in [Path("Produccion"), Path("..")]:
            if p_dir.exists():
                (p_dir / "metadatos_lotes_produccion.json").write_text(json_text, encoding="utf-8")
                (p_dir / "metadatos_lotes_produccion.js").write_text(
                    "window.METADATOS_LOTES_PRODUCCION = " + json_text + ";",
                    encoding="utf-8",
                )
    except Exception as e:
        print(f"[WARN] Error writing duplicate lote_info: {e}")


if __name__ == "__main__":
    only_code = None
    if len(sys.argv) >= 3 and sys.argv[1] == '--only':
        only_code = sys.argv[2]
        
    if only_code and only_code in PRODUCTION_SHEETS:
        out_dir = Path(__file__).parent.parent / "core" / "memoria_calculos"
        agg_file = out_dir / "datos_generados_produccion_rc_pd.json"
        if agg_file.exists():
            data = json.loads(agg_file.read_text(encoding="utf-8"))
        else:
            data = {}
        
        data[only_code] = summarize_record(only_code, PRODUCTION_SHEETS[only_code])
        write_files(data)
        
        if only_code == "RC.PD.02":
            lote_data = build_lote_info_pd02()
            write_lote_info(lote_data)
            
        print(json.dumps({"updated_code": only_code, "status": "ok"}, ensure_ascii=False))
    else:
        data = build_all()
        write_files(data)
        lote_data = build_lote_info_pd02()
        write_lote_info(lote_data)
        ok_count = sum(1 for item in data.values() if item.get("status") == "ok")
        print(json.dumps({"registros": len(data), "ok": ok_count, "lotes_info": len(lote_data)}, ensure_ascii=False))
