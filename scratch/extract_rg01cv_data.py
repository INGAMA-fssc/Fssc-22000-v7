# -*- coding: utf-8 -*-
"""
extract_rg01cv_data.py (Versión Paralela)
Busca y extrae la información del primer lote 'RG 01-CV'
de todas las hojas de producción (RC.PD) y calidad (RC.CC) de forma rápida.
"""

import json
import re
import sys
import urllib.request
import urllib.parse
from pathlib import Path
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configurar socket timeout global para evitar cuelgues
socket.setdefaulttimeout(10)

# Agregar el directorio raíz al path de importación
sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_PD_SHEETS, RC_CC_SHEETS

# Lote objetivo
TARGET_LOTE = "RG 01-CV"

def normalize_name(s):
    return re.sub(r'\s+', ' ', str(s or '').replace('\u00A0', ' ').replace('.', '').strip().lower())

TARGET_NORM = normalize_name(TARGET_LOTE)

# Obtener pestañas usando htmlview
def get_sheet_tabs(sheet_id):
    url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            html = r.read().decode('utf-8', errors='replace')
        tabs = re.findall(r'items\.push\(\{name:\s*"([^"]+)"', html)
        result = []
        for t in tabs:
            t_clean = t.replace('\\"', '"').replace('\\\\', '\\').strip()
            if t_clean not in result:
                result.append(t_clean)
        return result
    except Exception:
        return []

# Fetch de gviz para una pestaña específica
def fetch_gviz(sheet_id, sheet_name=None):
    if sheet_name:
        encoded_name = urllib.parse.quote(sheet_name)
        url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:json&sheet={encoded_name}"
    else:
        url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:json"
    
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            raw = resp.read().decode("utf-8")
        match = re.search(r"setResponse\((\{.*\})\);?\s*$", raw, re.DOTALL)
        if not match:
            return None
        return json.loads(match.group(1))
    except Exception:
        return None

def cell_value(cell):
    if not cell:
        return None
    f = cell.get("f")
    v = cell.get("v")
    if f is not None:
        return str(f).strip()
    return v

def extract_all_rows(gviz_data):
    if not gviz_data:
        return []
    table = gviz_data.get("table", {})
    rows_raw = table.get("rows", [])
    rows_out = []
    for row in rows_raw:
        cells = row.get("c", []) if row else []
        row_vals = [cell_value(c) for c in cells]
        if any(v not in (None, "", " ") for v in row_vals):
            rows_out.append(row_vals)
    return rows_out

# Helpers para clasificación de lotes en RC.CC.05 y otros por PLL
def _canonical_lote(tab_name):
    n = str(tab_name or '').upper().replace('[^A-Z0-9\\s]', ' ').strip()
    if 'RG 01-CV' in n or 'RG01CV' in n or 'RG 01 CV' in n:
        return 'RG 01-CV'
    m = re.search(r'PLL\s*0*(\d+)', tab_name, re.IGNORECASE)
    if not m:
        m = re.match(r'^(\d+)$', tab_name)
    if m:
        num = int(m.group(1))
        if num <= 8:
            return 'RG 01-CV'
    return None

# Función para verificar una pestaña individual de un CC con lote en celda
def check_single_cc_tab(label, sid, tab_name, target_cell_idx, cell_label):
    gdata = fetch_gviz(sid, tab_name)
    rows = extract_all_rows(gdata)
    if not rows:
        return None
    
    r_idx, c_idx = target_cell_idx
    if len(rows) > r_idx:
        row = rows[r_idx]
        val = row[c_idx] if len(row) > c_idx else None
        # Probar celda adyacente si está vacía
        if not val and len(row) > (c_idx + 1):
            val = row[c_idx + 1]
        
        if val and (normalize_name(val) == TARGET_NORM or TARGET_NORM in normalize_name(val) or "conv.01" in normalize_name(val) or "conv. 01" in normalize_name(val)):
            return {
                "tab": tab_name,
                "val": val,
                "rows_count": len(rows),
                "rows": rows
            }
    return None

def process_pd(label, sid):
    tabs = get_sheet_tabs(sid)
    matched_tab = None
    for t in tabs:
        if normalize_name(t) == TARGET_NORM:
            matched_tab = t
            break
    
    if matched_tab:
        gdata = fetch_gviz(sid, matched_tab)
        rows = extract_all_rows(gdata)
        res = f"✓ {label}: Encontrada pestaña '{matched_tab}' con {len(rows)} filas.\n"
        if rows:
            res += f"   Fila 1: {rows[0][:6]}\n"
            total_found = False
            for r in rows:
                if any(isinstance(x, str) and "total" in x.lower() for x in r):
                    r_clean = [x for x in r if x is not None]
                    res += f"   TOTAL: {r_clean[:8]}\n"
                    total_found = True
            if not total_found:
                last_clean = [x for x in rows[-1] if x is not None]
                res += f"   Última Fila: {last_clean[:8]}\n"
        return res
    else:
        return f"✗ {label}: No tiene pestaña para {TARGET_LOTE}. Pestañas: {tabs[:4]}\n"

def process_cc(label, sid):
    tabs = get_sheet_tabs(sid)
    if not tabs:
        return f"✗ {label}: No se pudieron cargar pestañas.\n"
    
    if label == "RC.CC.02":
        # Lote en celda C7 (índice 6, 2) o B7 (índice 6, 1)
        matches = []
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = {executor.submit(check_single_cc_tab, label, sid, t, (6, 1), "C7"): t for t in tabs}
            for fut in as_completed(futures):
                res = fut.result()
                if res:
                    matches.append(res)
        
        if matches:
            res_str = f"✓ {label}: Encontrado por celda C7 en pestañas:\n"
            for m in matches:
                res_str += f"   - Tab '{m['tab']}' (Valor celda: '{m['val']}', Filas: {m['rows_count']})\n"
                # Mostrar fila de totales o última fila con datos
                rows = m['rows']
                for r in rows:
                    if any(isinstance(x, str) and "total" in x.lower() for x in r):
                        res_str += f"     TOTAL: {[x for x in r if x is not None][:6]}\n"
            return res_str
        else:
            return f"✗ {label}: No se encontró el lote en celda C7 en ninguna pestaña.\n"
            
    elif label == "RC.CC.13":
        # Lote en celda D9 (índice 8, 3) o C9 (índice 8, 2)
        matches = []
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = {executor.submit(check_single_cc_tab, label, sid, t, (8, 2), "D9"): t for t in tabs}
            for fut in as_completed(futures):
                res = fut.result()
                if res:
                    matches.append(res)
        
        if matches:
            res_str = f"✓ {label}: Encontrado por celda D9 en pestañas:\n"
            for m in matches:
                res_str += f"   - Tab '{m['tab']}' (Valor celda: '{m['val']}', Filas: {m['rows_count']})\n"
            return res_str
        else:
            return f"✗ {label}: No se encontró el lote en celda D9 en ninguna pestaña.\n"
            
    elif label == "RC.CC.11":
        matches_celda = []
        matches_nombre = []
        # Para las primeras 21 hojas, buscar por celda D4 (fila 3 col D -> índice 3, 3) o fila 3 col A/B
        # Haremos consultas paralelas para las primeras 21 hojas
        celda_tabs = [t for idx, t in enumerate(tabs) if (idx + 1) <= 21]
        nombre_tabs = [t for idx, t in enumerate(tabs) if (idx + 1) > 21]
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {executor.submit(check_single_cc_tab, label, sid, t, (2, 0), "D4"): t for t in celda_tabs}
            for fut in as_completed(futures):
                res = fut.result()
                if res:
                    matches_celda.append(res)
        
        for t in nombre_tabs:
            if normalize_name(t) == TARGET_NORM:
                matches_nombre.append(t)
                
        res_str = f"✓ {label}:\n"
        if matches_celda:
            res_str += f"   - Encontrado por celda en: {[m['tab'] for m in matches_celda]}\n"
        if matches_nombre:
            res_str += f"   - Encontrado por nombre de pestaña en: {matches_nombre}\n"
        if not matches_celda and not matches_nombre:
            res_str += f"   - No se encontró el lote en ninguna pestaña.\n"
        return res_str
        
    elif label in ["RC.CC.04", "RC.CC.05"]:
        matches = []
        # Filtrar pestañas que están en el rango de PLL para este lote
        matching_tabs = [t for t in tabs if _canonical_lote(t) == TARGET_LOTE]
        
        def fetch_tab_len(t):
            gdata = fetch_gviz(sid, t)
            rows = extract_all_rows(gdata)
            return t, len(rows)
            
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(fetch_tab_len, t) for t in matching_tabs]
            for fut in as_completed(futures):
                t, length = fut.result()
                matches.append((t, length))
                
        if matches:
            return f"✓ {label}: Encontrado por PLL en rango: {matches}\n"
        else:
            return f"✗ {label}: No se encontró ninguna pestaña PLL en el rango de {TARGET_LOTE} (pestañas: {tabs[:4]})\n"
            
    else:
        # CopyTo directo por nombre de pestaña
        matched_tab = None
        for t in tabs:
            if normalize_name(t) == TARGET_NORM:
                matched_tab = t
                break
        if matched_tab:
            gdata = fetch_gviz(sid, matched_tab)
            rows = extract_all_rows(gdata)
            return f"✓ {label}: Encontrada pestaña '{matched_tab}' con {len(rows)} filas.\n"
        else:
            return f"✗ {label}: No se encontró el lote (pestañas: {tabs[:4]})\n"

def main():
    print(f"============================================================")
    print(f"  EXTRACTOR DE DATOS PARA EL LOTE: {TARGET_LOTE} (PARALELO)")
    print(f"============================================================")
    
    # 1. Analizar RC.PD en paralelo
    print("\n--- REGISTROS DE PRODUCCION (RC.PD) ---")
    pd_labels = [f"RC.PD.{i:02d}" for i in range(2, 14)]
    
    with ThreadPoolExecutor(max_workers=12) as executor:
        futures = {executor.submit(process_pd, label, RC_PD_SHEETS[label]): label for label in pd_labels}
        for fut in as_completed(futures):
            print(fut.result().strip())

    # 2. Analizar RC.CC en paralelo
    print("\n--- REGISTROS DE CALIDAD (RC.CC) ---")
    cc_labels = ["RC.CC.01", "RC.CC.1.1", "RC.CC.02", "RC.CC.04", "RC.CC.05", "RC.CC.06", 
                 "RC.CC.07", "RC.CC.08", "RC.CC.09", "RC.CC.10", "RC.CC.11", "RC.CC.13", 
                 "RC.CC.14", "RC.CC.17"]
                 
    with ThreadPoolExecutor(max_workers=14) as executor:
        futures = {executor.submit(process_cc, label, RC_CC_SHEETS[label]): label for label in cc_labels}
        for fut in as_completed(futures):
            print(fut.result().strip())

if __name__ == "__main__":
    main()
