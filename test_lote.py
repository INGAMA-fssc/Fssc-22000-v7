import sys, re
sys.path.extend(['backend/src/integrations', 'backend/src/core'])
import extractor_registros_calidad_rc_cc as ext

def get_dynamic_lote(rows):
    for row in rows[:15]:
        for i, cell in enumerate(row):
            s = str(cell).strip()
            
            if 'LOTE DE PROVEEDOR' in s.upper():
                m = re.search(r'LOTE DE PROVEEDOR\s*[:\.]?\s*([A-Z0-9\s-]+)', s, re.IGNORECASE)
                if m:
                    val = m.group(1).strip()
                    if val.upper() not in ('NO.', 'FECHA', 'NO', ''):
                        return val
                if i + 1 < len(row):
                    next_val = str(row[i+1]).strip()
                    if next_val and next_val.upper() not in ('NO.', 'FECHA', 'NO', ''):
                        return next_val
                        
            if 'PRODUCTO TERMINADO' in s.upper():
                m = re.search(r'PRODUCTO TERMINADO\s+([A-Z0-9\s-]+?)(?:\s+C[Óo]DIGO|\s+N|\s*$)', s, re.IGNORECASE)
                if m:
                    val = m.group(1).strip()
                    if val:
                        return val

    # fallback
    return ext._lot_from_rows(rows)

sheet_id = ext.SHEETS['RC.CC.13']
for tab in ext.get_tabs(sheet_id):
    rows = ext.get_table(sheet_id, tab['gid'])
    old_lote = ext._lot_from_rows(rows)
    new_lote = get_dynamic_lote(rows)
    print(f"{tab['name']:20s} -> OLD: {old_lote} | NEW: {new_lote}")
