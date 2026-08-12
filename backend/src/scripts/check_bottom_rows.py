import sys, pathlib, json
sys.path.append('backend/src/integrations')
import extractor_registros_produccion_rc_pd as ext
sheet_id = ext.PRODUCTION_SHEETS['RC.PD.12']
tabs = ext.get_tabs(sheet_id)
for tab in tabs[:3]:
    rows = ext.get_sheet_rows_csv(sheet_id, tab['gid'])
    print(f"\n--- {tab['name']} ---")
    for r in rows[-6:]:
        print(r)
