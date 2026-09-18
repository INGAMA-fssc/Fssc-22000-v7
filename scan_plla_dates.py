
import sys, os, codecs, json, re
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table

# Load metadata - use cp_min/cp_max to know which PLLA correlate
with open('backend/src/core/memoria_calculos/metadatos_lotes_produccion.json', 'r', encoding='utf-8') as f:
    meta = json.load(f)

lots_ordered = list(meta.keys())

def parse_date(s):
    """Parse various date formats, return (year, month, day) tuple or None."""
    s = str(s).strip()
    # dd-mm-yy or dd/mm/yy or dd-mm-yyyy
    m = re.search(r'(\d{1,2})[/\-](\d{1,2})[/\-](\d{2,4})', s)
    if m:
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if y < 100:
            y += 2000
        return (y, mo, d)
    return None

def find_real_date_in_rows(rows):
    """Look for the actual planilla date in rows 2-5, not the header text."""
    for row in rows[1:6]:  # Skip row 0 (header with RC.CC.04 text), look at rows 2-6
        for cell in row:
            s = str(cell).strip()
            if not s or s.upper() in ('TRUE', 'FALSE', 'LOTE DE PROVEEDOR:', 'CONV.'):
                continue
            dt = parse_date(s)
            if dt and 2025 <= dt[0] <= 2027:
                return f"{dt[2]:02d}/{dt[1]:02d}/{dt[0]}"
    return None

def scan_register_with_dates(code_key):
    print(f"\n{'='*70}")
    print(f"REGISTRO: {code_key}")
    print(f"{'='*70}")
    
    tabs = get_tabs(SHEETS[code_key])
    print(f"Total tabs: {len(tabs)}")
    
    results = []
    for i, tab in enumerate(tabs):
        tab_name = tab['name']
        m = re.search(r'PLL\s*(\d+)', tab_name, re.IGNORECASE)
        pll_num = int(m.group(1)) if m else None
        
        rows = get_table(SHEETS[code_key], tab['gid'])
        date_found = find_real_date_in_rows(rows)
        
        results.append({
            'tab_index': i+1,
            'tab_name': tab_name,
            'pll_num': pll_num,
            'date': date_found or '???'
        })
        print(f"  Tab {i+1:3d}: {tab_name:40s} | PLL# {str(pll_num):4s} | Fecha: {date_found or '???'}")
    
    return results

# Scan both
r04 = scan_register_with_dates('RC.CC.04')
r05 = scan_register_with_dates('RC.CC.05')
