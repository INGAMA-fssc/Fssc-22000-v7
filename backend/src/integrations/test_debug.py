import sys; sys.path.append('c:/ANTIGRAVITY/INGAMA/backend/src/integrations')
from extractor_registros_produccion_rc_pd import parse_rc_pd_10_tabla
from configuracion_ids_google_sheets import RC_PD_SHEETS
import csv, io, urllib.request

url = f'https://docs.google.com/spreadsheets/d/{RC_PD_SHEETS["RC.PD.10"]}/gviz/tq?tqx=out:csv&sheet=RG%2001-CV'
req = urllib.request.Request(url)
resp = urllib.request.urlopen(req)
csv_text = resp.read().decode('utf-8')
reader = csv.reader(io.StringIO(csv_text))
rows = list(reader)
res = parse_rc_pd_10_tabla(rows, tab_name='RG 01-CV')
for tr in res['tabla_rows']:
    print(f"{tr['cajas']} -> {tr['total_kg']}")
print('TOTAL:', res['tabla_total'])
