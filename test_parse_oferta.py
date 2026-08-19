import sys
sys.path.append('backend/src/integrations')
from extractor_registros_produccion_rc_pd import parse_rc_pd_15_oferta, obtener_hoja_google_sheets
from configuracion_ids_google_sheets import RC_PD_SHEETS

spreadsheet_id = RC_PD_SHEETS["RC.PD.15"]
hoja_oferta = obtener_hoja_google_sheets(spreadsheet_id, "OFERTA")
if hoja_oferta:
    rows = hoja_oferta.get_all_values()
    print("Parsed data:")
    parsed = parse_rc_pd_15_oferta(rows)
    print(parsed)
else:
    print("No sheet found")
