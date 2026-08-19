import sys
import urllib.request
import csv
import io
sys.path.append('backend/src/integrations')
from configuracion_ids_google_sheets import RC_PD_SHEETS
from extractor_registros_produccion_rc_pd import parse_rc_pd_15_oferta

spreadsheet_id = RC_PD_SHEETS["RC.PD.15"]
url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/gviz/tq?tqx=out:csv&sheet=OFERTA"

req = urllib.request.Request(url)
with urllib.request.urlopen(req) as response:
    content = response.read().decode('utf-8')
    f = io.StringIO(content)
    reader = csv.reader(f)
    rows = list(reader)

print("Parsed:")
parsed = parse_rc_pd_15_oferta(rows)
print(list(parsed.keys()))
for k, v in parsed.items():
    print(k, v)
