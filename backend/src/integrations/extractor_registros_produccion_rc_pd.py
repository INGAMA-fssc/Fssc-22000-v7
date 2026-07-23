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
        row_str_1 = _cell(row, 1).upper()
        row_str_9 = _cell(row, 9).upper() if len(row) > 9 else ""
        row_str_2 = _cell(row, 2).upper() if len(row) > 2 else ""
        
        # Check if we hit a header row
        if "TEMP DE H" in row_str_1 or "TEMP." in row_str_1 or "TEMP DE H" in row_str_9 or "TEMP." in row_str_9:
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


def parse_rc_pd_12(rows):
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
        5: "Columna 6",
        8: "Columna 9",
        11: "Columna 12",
        14: "Columna 15",
        17: "Columna 18",
        20: "Columna 21",
        23: "Columna 24",
        24: "Columna 25"
    }
    
    name_map = {
        "Columna 6": "Medium",
        "Columna 9": "Midget",
        "Columna 12": "Tiny",
        "Columna 15": "Chipped",
        "Columna 18": "Broken_AB",
        "Columna 21": "Broken_N",
        "Columna 24": "Broken_E",
        "Columna 25": "Total"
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


def parse_rc_pd_13(rows):
    metrics = {}
    box_counts = {
        "Medium": 0,
        "Midget": 0,
        "Tiny": 0,
        "Large": 0,
        "Broken": 0,
        "Chipped": 0,
        "Total": 0
    }
    
    header_idx = -1
    for idx, r in enumerate(rows):
        if len(r) > 3 and "TIPO" in r[1] and "Cantidad Cajas" in r[3]:
            header_idx = idx
            break
    if header_idx == -1:
        if len(rows) > 13:
            header_idx = 13
            
    if header_idx != -1:
        for r_idx in range(header_idx + 1, len(rows)):
            r = rows[r_idx]
            if len(r) > 3:
                tipo = r[1].strip().lower()
                cajas_str = r[3].strip()
                if tipo and cajas_str:
                    cajas = parse_number(cajas_str)
                    if cajas is not None and cajas > 0:
                        cajas = int(cajas)
                        if "medium" in tipo:
                            box_counts["Medium"] += cajas
                        elif "midget" in tipo:
                            box_counts["Midget"] += cajas
                        elif "tiny" in tipo or "tinny" in tipo:
                            box_counts["Tiny"] += cajas
                        elif "large" in tipo:
                            box_counts["Large"] += cajas
                        elif "broken" in tipo or "pedazos" in tipo or "chia" in tipo:
                            box_counts["Broken"] += cajas
                        elif "chipped" in tipo or "chipp" in tipo:
                            box_counts["Chipped"] += cajas
        box_counts["Total"] = (
            box_counts["Medium"] +
            box_counts["Midget"] +
            box_counts["Tiny"] +
            box_counts["Large"] +
            box_counts["Broken"] +
            box_counts["Chipped"]
        )
                        
    for k, v in box_counts.items():
        metrics[k] = {
            "valor": v,
            "hist": [v],
            "labels": ["Total"],
            "min": v,
            "max": v,
            "avg": v
        }
        
    return {
        "metrics": metrics,
        "latestDate": "",
        "latestDateTs": 0,
        "rows": len(rows)
    }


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
        "FECHA", "Nº GUIA", "PROVEEDOR", "LOTE PROVEEDOR", "LOTE TRAZABILIDAD",
        "PROCEDENCIA", "Nº CP.", "Nº SACOS", "KILOS", "PESO CAJA", "TOTAL CAJAS", "CFO"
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
            "LOTE PROVEEDOR": _cell(row, 3),
            "LOTE TRAZABILIDAD": _cell(row, 4),
            "PROCEDENCIA": _cell(row, 5),
            "Nº CP.": _cell(row, 6),
            "Nº SACOS": _fmt_num(sacos) if sacos is not None else "—",
            "KILOS": _fmt_num(kilos) if kilos is not None else "—",
            "PESO CAJA": _fmt_num(peso_caja) if peso_caja is not None else "—",
            "TOTAL CAJAS": _fmt_num(cajas) if cajas is not None else "—",
            "CFO": _cell(row, 12),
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
        "LOTE PROVEEDOR": "",
        "LOTE TRAZABILIDAD": "",
        "PROCEDENCIA": "",
        "Nº CP.": "",
        "Nº SACOS": _fmt_num(tot_sacos),
        "KILOS": _fmt_num(tot_kilos),
        "PESO CAJA": "",
        "TOTAL CAJAS": _fmt_num(tot_cajas),
        "CFO": ""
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
        tabla_rows.append({"fecha": fecha, "prod_acum_kg": kg_str, "_kg_raw": kg})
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
        if total_kg is None or total_kg < 100:
            # Intentar col 23 (Total ingreso) o col 24 (Salida cilindro)
            for alt in (27, 24, 23):
                v = _pn(row, alt)
                if v is not None and v > 500:
                    total_kg = v
                    break

        if total_kg is None or total_kg < 100:
            continue

        tabla_rows.append({"fecha": fecha, "total_kg": _fmt_num(total_kg), "_kg_raw": total_kg})
        kg_vals.append(total_kg)

    total = _safe_sum(kg_vals)
    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {"fecha": "TOTAL", "total_kg": _fmt_num(total)}
    return base


# ── RC.PD.06: Fecha Salida + Total Kg por planilla ───────────────────────────
def parse_rc_pd_06_from_07_tabla(rows):
    """
    RC.PD.06 — Salida de Cilindros — Ingreso a Depósito MPS.
    Estructura real del sheet: bloques por planilla.
    Cada planilla tiene:
      - Fila 'FECHA SALIDA:': col 11, col 13 = fecha real
      - Fila 'TOTAL': col 23 = total kg del lote en esa planilla
    La tabla para el informe RC.TR.02 será:
      Fecha = fecha de salida (col 13 de la fila con 'FECHA SALIDA')
      Total Kg = col 23 de la fila TOTAL de cada planilla
    """
    base = extract_tab_metrics(rows)

    tabla_rows = []
    kg_vals = []
    latest, latest_ts = "", 0

    # Parsear por bloques de planilla
    current_fecha_salida = ""
    for row in rows:
        col1 = _cell(row, 1)
        col11 = _cell(row, 11)
        col13 = _cell(row, 13)

        # Detectar fila de FECHA SALIDA (col 11 = 'FECHA SALIDA:' o similar)
        if "FECHA SALIDA" in col11.upper() and col13:
            current_fecha_salida = col13
            dt = parse_date(col13)
            if dt and dt.timestamp() > latest_ts:
                latest_ts = dt.timestamp()
                latest = col13
            continue

        # Detectar fila TOTAL de la planilla (col 1 = 'TOTAL')
        if col1.upper().strip() == "TOTAL" and current_fecha_salida:
            total_kg = _pn(row, 23)  # Col X (idx 23) = total acumulado
            if total_kg is not None and 0 < total_kg < 500000:
                tabla_rows.append({
                    "fecha": current_fecha_salida,
                    "total_kg_despacho": _fmt_num(total_kg),
                    "_kg_raw": total_kg
                })
                kg_vals.append(total_kg)
            current_fecha_salida = ""  # Reset para el siguiente bloque

    total = _safe_sum(kg_vals)
    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {"fecha": "TOTAL", "total_kg_despacho": _fmt_num(total)}
    if latest:
        base["latestDate"] = latest
        base["latestDateTs"] = latest_ts
    return base

    base = extract_tab_metrics(rows)

    tabla_rows = []
    kg_vals = []
    latest, latest_ts = "", 0

    SKIP_KWORDS = {"REGISTRO", "BENEFICIADORA", "SALIDA", "INGRESO", "CILINDRO",
                   "FECHA", "TOTAL", "RESPONSABLE", "CONTROL", "CODIGO"}

    for row in rows:
        # Buscar fecha en col B(1), A(0), C(2)
        fecha = ""
        for ci in (1, 0, 2):
            v = _cell(row, ci)
            if not v:
                continue
            # Aceptar: "16-1", "16/01", fechas completas, numeros de dia
            if re.search(r"\d{1,2}[/-]\d{1,4}", v) or re.search(r"\d{1,2}[/-][a-zA-Z]{3}", v):
                if not any(kw in v.upper() for kw in SKIP_KWORDS):
                    fecha = v
                    break
        if not fecha:
            continue

        total_kg = _pn(row, 6)  # Col G
        if total_kg is None or total_kg <= 0:
            continue
        # Filtrar valores extremadamente grandes (errores de celdas mergeadas)
        if total_kg > 1000000:
            continue

        tabla_rows.append({
            "fecha": fecha,
            "total_kg_despacho": _fmt_num(total_kg),
            "_kg_raw": total_kg
        })
        kg_vals.append(total_kg)
        dt = parse_date(fecha)
        if dt and dt.timestamp() > latest_ts:
            latest_ts = dt.timestamp()
            latest = fecha

    total = _safe_sum(kg_vals)
    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {"fecha": "TOTAL", "total_kg_despacho": _fmt_num(total)}
    if latest:
        base["latestDate"] = latest
        base["latestDateTs"] = latest_ts
    return base


# ── RC.PD.07: 2 secciones — Salida Cilindros (col B/G) + PLLA (col H/I/Z) ───
def parse_rc_pd_07_tabla(rows):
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
        if not plla_h or not re.match(r'^\d{1,2}$', plla_h.strip()):
            continue
        # Fecha en col I debe tener patrón de fecha
        if not fecha_i or not re.search(r'\d{1,2}[/-]\d{1,2}', fecha_i):
            continue

        kg_z  = _pn(row, 25)  # Col Z
        kg_aa = _pn(row, 26)  # Col AA
        kg = kg_z if (kg_z and 0 < kg_z < 500000) else (kg_aa if (kg_aa and 0 < kg_aa < 500000) else None)

        if kg is None:
            continue

        tabla_rows.append({
            "fecha": fecha_i,
            "plla": plla_h,
            "kg": _fmt_num(kg),
            "_kg_raw": kg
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

    base = extract_tab_metrics(rows)

    tabla_rows = []
    kg_vals = []
    latest, latest_ts = "", 0

    # Palabras clave que indican fila de encabezado/texto del sheet
    SKIP_KEYWORDS = {"REGISTRO", "BENEFICIADORA", "INGRESO", "SALIDA", "MPSC",
                     "SANCOCHADO", "CARACTERISTICA", "FECHA", "PLLA", "PLANILLA",
                     "RESPONSABLE", "CONTROL"}

    for row in rows:
        fecha = _cell(row, 8)   # Col I
        plla_raw = _cell(row, 7)    # Col H

        # Filtrar filas de texto/encabezado:
        # 1. Si el texto de plla_raw es demasiado largo (encabezado del sheet)
        if len(plla_raw) > 30:
            continue
        # 2. Si cualquier palabra clave de encabezado aparece en plla o fecha
        fecha_up = fecha.upper()
        plla_up = plla_raw.upper()
        if any(kw in plla_up or kw in fecha_up for kw in SKIP_KEYWORDS):
            continue
        # 3. Si TOTAL aparece en fecha o plla
        if "TOTAL" in fecha_up or "TOTAL" in plla_up:
            continue

        kg_z = _pn(row, 25)     # Col Z
        kg_aa = _pn(row, 26)    # Col AA

        # Usar Z si tiene valor razonable (< 1M kg), si no AA
        if kg_z is not None and 0 < kg_z < 500000:
            kg = kg_z
        elif kg_aa is not None and 0 < kg_aa < 500000:
            kg = kg_aa
        else:
            kg = None

        if kg is None:
            continue

        plla_display = plla_raw if plla_raw else "—"
        fecha_display = fecha if fecha else "—"

        tabla_rows.append({
            "fecha": fecha_display,
            "plla": plla_display,
            "kg": _fmt_num(kg),
            "_kg_raw": kg
        })
        kg_vals.append(kg)

        dt = parse_date(fecha)
        if dt and dt.timestamp() > latest_ts:
            latest_ts = dt.timestamp()
            latest = fecha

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

    for row in rows:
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

        # Fila TOTAL de la planilla
        if col1_up == "TOTAL" and cur_fecha_quebrado:
            kg_1ra = _pn(row, 10)  # Col K = almendra de 1ª

            # Tabla A: quebrado
            if cur_kg_sanc is not None and 0 < cur_kg_sanc < 100000:
                tabla_quebrado.append({
                    "fecha": cur_fecha_quebrado,
                    "plla": cur_plla or "—",
                    "kg_sancochada": _fmt_num(cur_kg_sanc),
                    "_kg_raw": cur_kg_sanc
                })
                kg_sanc_vals.append(cur_kg_sanc)

            # Tabla B: clasificada
            if kg_1ra is not None and 0 < kg_1ra < 100000:
                tabla_clasificada.append({
                    "fecha": cur_fecha_quebrado,
                    "plla": cur_plla or "—",
                    "kg_clasificada": _fmt_num(kg_1ra),
                    "_kg_raw": kg_1ra
                })
                kg_clas_vals.append(kg_1ra)

            # Reset para siguiente planilla
            cur_fecha_quebrado = ""
            cur_plla = ""
            cur_kg_sanc = None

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

    """
    RC.PD.08 genera 2 tabla_rows:
      tabla_quebrado: Fecha(col C=2) + PLLA + Almendra Sancochada Kg
      tabla_clasificada: Fecha(col C=2) + PLLA + Suma 1ra+Broken (col K=10)
    Busca PLLA y Sancochada dinámicamente en más filas de cabecera.
    Filtra filas de texto de encabezado del sheet.
    """
    base = parse_rc_pd_08(rows)  # conservar métricas originales

    tabla_quebrado = []
    tabla_clasificada = []
    kg_sanc_vals = []
    kg_clas_vals = []
    latest, latest_ts = "", 0

    # Buscar índice de columna PLLA y Sancochada en las primeras 15 filas
    plla_idx = None
    sanc_idx = None
    for i, row in enumerate(rows[:15]):
        for j, cell in enumerate(row):
            cell_up = str(cell).upper().strip()
            if ("PLLA" in cell_up or "PLANILLA" in cell_up) and plla_idx is None and j < 8:
                plla_idx = j
            if ("SANCOCHA" in cell_up or "SANCOCHAD" in cell_up or "ALMENDRA S" in cell_up) and sanc_idx is None:
                sanc_idx = j
    if plla_idx is None:
        plla_idx = 0  # fallback col A
    if sanc_idx is None:
        sanc_idx = 3  # fallback col D

    SKIP_WORDS = {"TOTAL", "FECHA", "PLLA", "PLANILLA", "REGISTRO", "BENEFICIADORA",
                  "ALMENDRA", "QUEBRADO", "SANCOCHAD", "PELADA", "CLASIFICAD",
                  "TIPO", "CORTE", "CALIDAD"}

    for row in rows:
        # Col C (idx 2) confirmada por usuario; col B solo tiene texto de etiqueta
        fecha = _cell(row, 2)
        if not fecha:
            continue
        fecha_up = fecha.upper()
        # Filtrar filas de encabezado/texto
        if any(kw in fecha_up for kw in SKIP_WORDS):
            continue
        # Aceptar formatos: "16-1", "16/01/2026", "3-1-26", DD/MM/YY, etc.
        if not re.search(r"\d{1,2}[/-]\d{1,2}", fecha):
            continue

        plla = _cell(row, plla_idx)
        # Filtrar plla que sea texto de encabezado
        if len(plla) > 20 or any(kw in plla.upper() for kw in SKIP_WORDS):
            plla = "—"

        kg_sanc = _pn(row, sanc_idx)
        # Si el sanc_idx no dio resultado, buscar en rango D-G (cols 3-6)
        if kg_sanc is None:
            for alt in (3, 4, 5, 6, 7):
                v = _pn(row, alt)
                if v is not None and 0 < v < 50000:
                    kg_sanc = v
                    break

        kg_clas = _pn(row, 10)   # Col K = suma 1ra + broken
        if kg_clas is None:
            for alt in (9, 11, 12, 8):
                v = _pn(row, alt)
                if v is not None and 0 < v < 50000:
                    kg_clas = v
                    break

        # Tabla A: quebrado / sancochado
        if kg_sanc is not None and 0 < kg_sanc < 100000:
            tabla_quebrado.append({
                "fecha": fecha,
                "plla": plla or "—",
                "kg_sancochada": _fmt_num(kg_sanc),
                "_kg_raw": kg_sanc
            })
            kg_sanc_vals.append(kg_sanc)

        # Tabla B: clasificada
        if kg_clas is not None and 0 < kg_clas < 100000:
            tabla_clasificada.append({
                "fecha": fecha,
                "plla": plla or "—",
                "kg_clasificada": _fmt_num(kg_clas),
                "_kg_raw": kg_clas
            })
            kg_clas_vals.append(kg_clas)

        dt = parse_date(fecha)
        if dt and dt.timestamp() > latest_ts:
            latest_ts = dt.timestamp()
            latest = fecha

    total_sanc = _safe_sum(kg_sanc_vals)
    total_clas = _safe_sum(kg_clas_vals)

    # Calcular merma (sancochada - clasificada)
    merma = None
    merma_pct = None
    if total_sanc and total_clas:
        merma = round(total_sanc - total_clas, 4)
        if total_sanc > 0:
            merma_pct = round(merma / total_sanc * 100, 2)

    base["tabla_quebrado"] = tabla_quebrado
    base["tabla_quebrado_total"] = {
        "fecha": "TOTAL",
        "plla": "",
        "kg_sancochada": _fmt_num(total_sanc)
    }
    base["tabla_clasificada"] = tabla_clasificada
    base["tabla_clasificada_total"] = {
        "fecha": "TOTAL",
        "plla": "",
        "kg_clasificada": _fmt_num(total_clas)
    }
    base["merma_kg"] = _fmt_num(merma)
    base["merma_pct"] = f"{merma_pct}%" if merma_pct is not None else "—"
    if latest:
        base["latestDate"] = latest
        base["latestDateTs"] = latest_ts

    return base


# ── RC.PD.09: Tabla por bloques de PLLA (impares col G, pares col N) ──────────
def parse_rc_pd_09_tabla(rows):
    """
    RC.PD.09 — Estructura real del sheet (por bloques de 2 PLLAs en paralelo):
    
    Fila de fechas/PLLA:
      Col C(2) = Fecha PLLA impar  |  Col G(6) = N°PLLA impar (1, 3, 5...)
      Col K(10)= Fecha PLLA par    |  Col N(13)= N°PLLA par (2, 4, 6...)
    
    Luego filas de temperatura (ignorar para esta tabla).
    
    Fila marcadora: Col C(2) = 'KILOGRAMOS' y Col G(6)/'TOTAL'
    Fila de KG (inmediatamente después):
      Col G(6) = KG salida horno PLLA impar
      Col M(12)= KG salida horno PLLA par
    
    Regla: ignorar bloques donde G y N no tienen N°PLLA válido (0-10).
    Los lotes tienen 6, 7 u 8 PLLAs — solo procesamos los que existen.
    """
    base = parse_rc_pd_09(rows)  # conservar métricas originales

    # Estado del parser
    blocks = []       # Lista de bloques: {plla_impar, fecha_impar, plla_par, fecha_par}
    cur_block = None
    kg_row_pending = False  # Próxima fila con números es la de KG

    for row in rows:
        c2  = _cell(row, 2)   # Col C
        g6  = _cell(row, 6)   # Col G
        k10 = _cell(row, 10)  # Col K
        n13 = _cell(row, 13)  # Col N

        # ── Detectar fila de KG (viene después de la fila KILOGRAMOS/TOTAL) ──
        if kg_row_pending:
            kg_impar = _pn(row, 6)   # Col G
            kg_par   = _pn(row, 12)  # Col M
            if cur_block is not None:
                cur_block["kg_impar"] = kg_impar
                cur_block["kg_par"]   = kg_par
                blocks.append(cur_block)
                cur_block = None
            kg_row_pending = False
            continue

        # ── Detectar marcador de fila KILOGRAMOS ──
        if "KILOGRAMOS" in c2.upper() or "TOTAL" in g6.upper():
            kg_row_pending = True
            continue

        # ── Detectar fila de inicio de bloque (tiene N°PLLA en col G o N) ──
        # N°PLLA impar: col G debe ser dígito 1-10
        g6_num = None
        if g6 and re.match(r'^\d{1,2}$', g6.strip()):
            g6_num = int(g6.strip())

        # N°PLLA par: col N debe ser dígito 1-10
        n13_num = None
        if n13 and re.match(r'^\d{1,2}$', n13.strip()):
            n13_num = int(n13.strip())

        # Necesitamos al menos un PLLA número válido
        if g6_num is None and n13_num is None:
            continue

        # Verificar que tengamos fechas válidas
        fecha_impar = c2 if (c2 and re.search(r'\d{1,2}[/-]\d{1,2}', c2)) else ""
        fecha_par   = k10 if (k10 and re.search(r'\d{1,2}[/-]\d{1,2}', k10)) else ""

        # Guardar bloque pendiente
        cur_block = {
            "plla_impar": str(g6_num) if g6_num else "",
            "fecha_impar": fecha_impar,
            "plla_par": str(n13_num) if n13_num else "",
            "fecha_par": fecha_par,
            "kg_impar": None,
            "kg_par": None,
        }

    # Construir tabla_rows unificada de 3 columnas (N° PLLA, Fecha, KG Salida)
    flat_rows = []
    kg_vals = []
    latest, latest_ts = "", 0

    for b in blocks:
        if b["plla_impar"] and b["kg_impar"] is not None:
            flat_rows.append({
                "plla": b["plla_impar"],
                "fecha": b["fecha_impar"] or "—",
                "kg_salida": _fmt_num(b["kg_impar"]),
                "_kg_raw": b["kg_impar"],
                "_plla_num": int(b["plla_impar"]) if b["plla_impar"].isdigit() else 999
            })
            kg_vals.append(b["kg_impar"])
            dt = parse_date(b["fecha_impar"])
            if dt and dt.timestamp() > latest_ts:
                latest_ts = dt.timestamp()
                latest = b["fecha_impar"]

        if b["plla_par"] and b["kg_par"] is not None:
            flat_rows.append({
                "plla": b["plla_par"],
                "fecha": b["fecha_par"] or "—",
                "kg_salida": _fmt_num(b["kg_par"]),
                "_kg_raw": b["kg_par"],
                "_plla_num": int(b["plla_par"]) if b["plla_par"].isdigit() else 999
            })
            kg_vals.append(b["kg_par"])
            dt = parse_date(b["fecha_par"])
            if dt and dt.timestamp() > latest_ts:
                latest_ts = dt.timestamp()
                latest = b["fecha_par"]

    # Ordenar secuencialmente por N° PLLA
    flat_rows.sort(key=lambda x: x["_plla_num"])
    # Limpiar clave temporal de ordenamiento
    for r in flat_rows:
        del r["_plla_num"]

    total_kg = _safe_sum(kg_vals)

    base["tabla_rows"] = flat_rows
    base["tabla_total"] = {
        "plla": "TOTAL",
        "fecha": "",
        "kg_salida": _fmt_num(total_kg),
        "_kg_raw": total_kg,
    }
    base["tabla_total_general"] = _fmt_num(total_kg)
    if latest:
        base["latestDate"] = latest
        base["latestDateTs"] = latest_ts
    return base


# ── RC.PD.11: Control de Sellado — Tabla Consolidada de 5 Columnas ────────────
def parse_rc_pd_11_tabla(rows, tab_idx=0):
    """
    RC.PD.11 — Control de Sellado (Tabla unificada de 5 columnas):
      1. Fecha: Col B (idx 1) de fila superior ("Primera")
      2. N° PLLA: Col C (idx 2) de fila superior
      3. Conformación Lote: Col D (idx 3) de fila superior
      4. Total Cajas (Suma Primera + Segunda):
         - Hojas 1 a 5 (tab_idx < 5): Top Col N (idx 13) + Bottom Col O (idx 14)
         - Hoja 6 en adelante (tab_idx >= 5): Top Col N (idx 13) + Bottom Col P (idx 15)
      5. Total Kilos (Suma Primera + Segunda):
         - Hojas 1 a 5 (tab_idx < 5): Top Col P (idx 15) + Bottom Col P (idx 15)
         - Hoja 6 en adelante (tab_idx >= 5): Top Col Q (idx 16) + Bottom Col Q (idx 16)
    """
    base = parse_rc_pd_11(rows)  # conservar métricas originales

    is_first_5 = (tab_idx < 5)
    cajas_top_col = 13   # Col N
    cajas_bot_col = 14 if is_first_5 else 15  # Col O si 1-5, Col P si 6+
    kilos_top_col = 15 if is_first_5 else 16  # Col P si 1-5, Col Q si 6+
    kilos_bot_col = 15 if is_first_5 else 16  # Col P si 1-5, Col Q si 6+

    tabla_rows = []
    cajas_vals = []
    kilos_vals = []
    latest, latest_ts = "", 0

    i = 0
    while i < len(rows):
        r_top = rows[i]
        col_b = _cell(r_top, 1)
        col_c = _cell(r_top, 2)
        col_d = _cell(r_top, 3)

        # Detectar inicio de bloque de datos (tiene fecha en Col B y PLLA en Col C)
        if re.search(r"\d{1,2}[/-]\d{1,2}", col_b) and col_c and not any(kw in col_b.upper() for kw in ("FECHA", "TOTAL", "BENEFICIADORA")):
            fecha = col_b
            plla = col_c
            lote = col_d

            # Fila inferior ("Segunda")
            r_bot = rows[i + 1] if (i + 1 < len(rows)) else []

            cajas_top = _pn(r_top, cajas_top_col) or 0
            cajas_bot = _pn(r_bot, cajas_bot_col) or 0
            cajas_sum = cajas_top + cajas_bot

            kilos_top = _pn(r_top, kilos_top_col) or 0
            kilos_bot = _pn(r_bot, kilos_bot_col) or 0
            kilos_sum = kilos_top + kilos_bot

            tabla_rows.append({
                "fecha": fecha,
                "plla": plla,
                "lote": lote,
                "cajas": _fmt_num(cajas_sum),
                "kilos": _fmt_num(kilos_sum),
                "_cajas_raw": cajas_sum,
                "_kilos_raw": kilos_sum
            })
            cajas_vals.append(cajas_sum)
            kilos_vals.append(kilos_sum)

            dt = parse_date(fecha)
            if dt and dt.timestamp() > latest_ts:
                latest_ts = dt.timestamp()
                latest = fecha

            # Si r_bot es la sub-fila de la misma PLLA, saltamos 2 filas
            bot_c = _cell(r_bot, 2)
            if bot_c and (bot_c == col_c or not bot_c.isdigit()):
                i += 1
        i += 1

    tot_cajas = _safe_sum(cajas_vals)
    tot_kilos = _safe_sum(kilos_vals)

    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {
        "fecha": "TOTAL",
        "plla": "",
        "lote": "",
        "cajas": _fmt_num(tot_cajas),
        "kilos": _fmt_num(tot_kilos)
    }
    if latest:
        base["latestDate"] = latest
        base["latestDateTs"] = latest_ts
    return base


# ── RC.PD.10: Fechas col B, PLLA col C, Cajas col AE, Mini tabla AB/AC/AD ─────
def parse_rc_pd_10_tabla(rows):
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
    ab_vals = []  # Chía
    ac_vals = []  # Sobrón
    ad_vals = []  # Chala

    for row in rows:
        fecha = _cell(row, 1)   # Col B
        if not fecha or "TOTAL" in fecha.upper():
            continue
        if not re.match(r"\d{1,2}[/-]\d{1,2}", fecha):
            continue

        plla = _cell(row, 2)     # Col C
        cajas = _pn(row, 30)     # Col AE
        if cajas is None:
            continue

        kilos_fijo = 20
        total_kg = round(cajas * kilos_fijo, 4) if cajas else None

        tabla_rows.append({
            "fecha": fecha,
            "plla": plla or "—",
            "cajas": _fmt_num(cajas),
            "kilos": str(kilos_fijo),
            "total_kg": _fmt_num(total_kg),
            "_cajas_raw": cajas,
            "_totalkg_raw": total_kg
        })
        if cajas:
            cajas_vals.append(cajas)
        if total_kg:
            kg_vals.append(total_kg)

        # Mini tabla valores
        v_ab = _pn(row, 27)  # Col AB → Chía
        v_ac = _pn(row, 28)  # Col AC → Sobrón
        v_ad = _pn(row, 29)  # Col AD → Chala
        if v_ab is not None:
            ab_vals.append(v_ab)
        if v_ac is not None:
            ac_vals.append(v_ac)
        if v_ad is not None:
            ad_vals.append(v_ad)

    total_cajas = _safe_sum(cajas_vals)
    total_kg_all = _safe_sum(kg_vals)

    # Mini tabla: último de AB, último de AD, penúltimo de AC
    mini_chia = ab_vals[-1] if ab_vals else None
    mini_chala = ad_vals[-1] if ad_vals else None
    mini_sobron = ac_vals[-2] if len(ac_vals) >= 2 else (ac_vals[-1] if ac_vals else None)

    # Calcular merma: total kg procesados vs total declarado
    total_clasificado = _safe_sum([v for v in [mini_chia, mini_chala, mini_sobron] if v])
    merma = None
    merma_pct = None
    if total_kg_all and total_clasificado:
        merma = round(total_kg_all - total_clasificado, 4)
        merma_pct = round(merma / total_kg_all * 100, 2) if total_kg_all else None

    base["tabla_rows"] = tabla_rows
    base["tabla_total"] = {
        "fecha": "TOTAL",
        "plla": "",
        "cajas": _fmt_num(total_cajas),
        "kilos": "20",
        "total_kg": _fmt_num(total_kg_all)
    }
    base["mini_tabla"] = [
        {"tipo": "Chía", "kg": _fmt_num(mini_chia)},
        {"tipo": "Chala", "kg": _fmt_num(mini_chala)},
        {"tipo": "Sobrón", "kg": _fmt_num(mini_sobron)},
    ]
    base["merma_kg"] = _fmt_num(merma)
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


def parse_tab(code, rows, tab_idx=0):
    """Usa parser especializado si existe, sino el genérico."""
    fn = _CUSTOM_PARSERS.get(code)
    if fn:
        try:
            return fn(rows, tab_idx=tab_idx)
        except TypeError:
            return fn(rows)
    return extract_tab_metrics(rows)


def summarize_record(code, sheet_id):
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
                rows = get_table(sheet_id, tab["gid"])
                info = parse_tab(code, rows, tab_idx=tab_idx)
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
                    
                    if len(row) > cajas_idx and cajas_idx != -1:
                        cajas_val = row[cajas_idx].strip()
                        cajas = parse_number(cajas_val)
                        if cajas is not None and cajas > 0:
                            total_cajas += cajas

    return {
        "lote_proveedor": lote_proveedor,
        "lote_trazabilidad": lote_trazabilidad,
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


def build_lote_info_pd02():
    """Para cada pestaña combina RC.PD.02(D6,E6,last I) + RC.PD.11(D23 exportado)."""
    sheet_id = PRODUCTION_SHEETS["RC.PD.02"]
    sheet11_id = PRODUCTION_SHEETS["RC.PD.11"]
    result = {}
    try:
        tabs = get_tabs(sheet_id)
        # Filtrar pestañas archivadas con fecha
        tabs = [t for t in tabs if not re.search(r'\d{8}', t["name"])]
        tabs11 = get_tabs(sheet11_id)
        tabs11_by_name = {t["name"]: t for t in tabs11}
        for tab in tabs:
            try:
                rows = get_sheet_rows_csv(sheet_id, tab["gid"])
                info = extract_lote_info_from_csv(rows)
                tab11 = tabs11_by_name.get(tab["name"])
                if tab11:
                    rows11 = get_sheet_rows_csv(sheet11_id, tab11["gid"])
                    info["exportado"] = extract_exportado_pd11_from_csv(rows11)
                else:
                    info["exportado"] = None
                result[tab["name"]] = info
            except Exception as exc:
                result[tab["name"]] = {
                    "lote_proveedor": "",
                    "lote_trazabilidad": "",
                    "recepcion_mp": None,
                    "exportado": None,
                    "cp_min": "",
                    "cp_max": "",
                    "error": str(exc),
                }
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
    data = build_all()
    write_files(data)
    lote_data = build_lote_info_pd02()
    write_lote_info(lote_data)
    ok_count = sum(1 for item in data.values() if item.get("status") == "ok")
    print(json.dumps({"registros": len(data), "ok": ok_count, "lotes_info": len(lote_data)}, ensure_ascii=False))
