
import sys; sys.path.append('c:/ANTIGRAVITY/INGAMA/backend/src/integrations')
from extractor_registros_produccion_rc_pd import get_tabs, get_sheet_rows_csv
from configuracion_ids_google_sheets import RC_PD_SHEETS
sheet15_id = RC_PD_SHEETS['RC.PD.15']
tabs15 = get_tabs(sheet15_id)
almacen_tab = next((t for t in tabs15 if 'ALMACEN DE PT EL ALTO-2026' in t['name'].upper()), None)
if almacen_tab:
    rows = get_sheet_rows_csv(sheet15_id, almacen_tab['gid'])
    for r in rows:
        if len(r) > 32:
            print(f'V: {r[21]}, X: {r[23]}, AG: {r[32]}')

