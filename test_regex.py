import sys, re
sys.path.extend(['backend/src/integrations', 'backend/src/core'])
import extractor_registros_calidad_rc_cc as ext

sheet_id = ext.SHEETS['RC.CC.13']
for tab in ext.get_tabs(sheet_id):
    if 'DA 05' in tab['name'] or 'DA 04' in tab['name'] or 'BSI 01' in tab['name']:
        rows = ext.get_table(sheet_id, tab['gid'])
        for row in rows[:5]:
            for cell in row:
                s = str(cell).strip()
                if 'PRODUCTO TERMINADO' in s.upper():
                    m = re.search(r'PRODUCTO TERMINADO\s+([A-Z0-9\s-]+?)(?:\s+C[óoO]digo|\s+C[A-Z]*digo|\s+C\w+digo|\s*$)', s, re.IGNORECASE)
                    if m: 
                        print(f"{tab['name']}: Matched -> '{m.group(1).strip()}'")
                    else: 
                        print(f"{tab['name']}: NO MATCH -> '{s}'")
