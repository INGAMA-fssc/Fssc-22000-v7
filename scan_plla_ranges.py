
import sys, os, codecs, json, re
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table

import json
with open('backend/src/core/memoria_calculos/metadatos_lotes_produccion.json', 'r', encoding='utf-8') as f:
    meta = json.load(f)

# Build trazabilidad code -> proveedor name mapping
traz_to_prov = {}
for prov, data in meta.items():
    traz = data.get('lote_trazabilidad', '').upper().strip()
    if traz:
        traz_to_prov[traz] = prov

def normalize_traz(s):
    """Normalize trazabilidad code for comparison."""
    s = s.upper().strip()
    s = re.sub(r'\s+', ' ', s)
    # Remove trailing zeros -> ORG. 01 -> ORG. 1 variants
    return s

def find_date_in_rows(rows):
    """Find first date-like value in first 10 rows."""
    for row in rows[:10]:
        for cell in row:
            s = str(cell).strip()
            m = re.search(r'(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})', s)
            if m:
                return s
    return ''

def find_lot_in_rows(rows):
    """Try to find lot identifier in the sheet cells."""
    for row in rows[:15]:
        for cell in row:
            s = str(cell).strip().upper()
            if not s:
                continue
            # Check if it matches any known trazabilidad code
            for traz, prov in traz_to_prov.items():
                if traz in s:
                    return prov
            # Check ORG/CONV patterns
            m = re.search(r'\b(ORG|CONV)\.?\s*0*(\d+)\b', s)
            if m:
                code = f"{m.group(1)} {int(m.group(2)):02d}"
                # Try variations
                for traz, prov in traz_to_prov.items():
                    traz_norm = re.sub(r'[^A-Z0-9]', '', traz)
                    code_norm = re.sub(r'[^A-Z0-9]', '', code)
                    if code_norm == traz_norm or code in traz:
                        return prov
    return None

def extract_pll_number(tab_name):
    """Extract planilla number from tab name."""
    m = re.search(r'PLL\s*(\d+)', tab_name, re.IGNORECASE)
    if m:
        return int(m.group(1))
    return None

def scan_register(code_key):
    print(f"\n{'='*60}")
    print(f"REGISTRO: {code_key}")
    print(f"{'='*60}")
    
    tabs = get_tabs(SHEETS[code_key])
    print(f"Total tabs: {len(tabs)}")
    
    results = []
    for i, tab in enumerate(tabs):
        tab_name = tab['name']
        pll_num = extract_pll_number(tab_name)
        rows = get_table(SHEETS[code_key], tab['gid'])
        date_found = find_date_in_rows(rows)
        lot_found = find_lot_in_rows(rows)
        
        # Also check if tab name itself contains lot identifier
        if not lot_found:
            for traz, prov in traz_to_prov.items():
                if traz in tab_name.upper():
                    lot_found = prov
                    break
        
        results.append({
            'tab_index': i+1,
            'tab_name': tab_name,
            'pll_num': pll_num,
            'date': date_found,
            'lot': lot_found or '???'
        })
        print(f"  Tab {i+1:3d}: {tab_name:40s} | PLL# {str(pll_num):4s} | Fecha: {date_found:20s} | Lote: {lot_found or '???'}")
    
    return results

# Scan RC.CC.04 (Almendra Deshidratada)
r04 = scan_register('RC.CC.04')

# Scan RC.CC.05 (Producto Terminado)
r05 = scan_register('RC.CC.05')
