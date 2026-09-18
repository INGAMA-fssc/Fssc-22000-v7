import json
import codecs

with codecs.open('backend/src/core/memoria_calculos/datos_generados_produccion_rc_pd.js', 'r', encoding='utf-8') as f:
    js_content = f.read()

# Extract JSON safely
start_idx = js_content.find('{')
end_idx = js_content.rfind('}') + 1
json_str = js_content[start_idx:end_idx]

data = json.loads(json_str)
import re

def get_tab_data(code, lote_key):
    sheet_data = data.get(code)
    if not sheet_data or 'byTab' not in sheet_data:
        return None
    clean_target = re.sub(r'\s+', '', lote_key).upper()
    for k in sheet_data['byTab'].keys():
        k_clean = re.sub(r'\s+', '', k).upper()
        if k_clean == clean_target or clean_target in k_clean:
            return sheet_data['byTab'][k]
    return None

current_traz_lote = 'RG 01-CV'
is_medium = True
is_midget = False

valid_pllas = set()
pd07_data = get_tab_data('RC.PD.07', current_traz_lote)
if pd07_data and 'tabla_rows' in pd07_data:
    for r in pd07_data['tabla_rows']:
        if is_medium and r.get('medium_kg', 0) > 0:
            valid_pllas.add(str(r.get('plla')))
        if is_midget and r.get('midget_kg', 0) > 0:
            valid_pllas.add(str(r.get('plla')))

print("validPllas Set:", valid_pllas)

def filter_pllas(rows_arr):
    if not valid_pllas:
        return rows_arr
    return [r for r in rows_arr if str(r.get('plla')) in valid_pllas]

if pd07_data and 'tabla_rows' in pd07_data:
    print("Original PD07 rows:", len(pd07_data['tabla_rows']))
    filtered07 = filter_pllas(pd07_data['tabla_rows'])
    print("Filtered PD07 rows:", len(filtered07))

pd09_data = get_tab_data('RC.PD.09', current_traz_lote)
if pd09_data and 'tabla_rows' in pd09_data:
    print("Original PD09 rows:", len(pd09_data['tabla_rows']))
    filtered09 = filter_pllas(pd09_data['tabla_rows'])
    print("Filtered PD09 rows:", len(filtered09))
else:
    print("No PD09 tabla_rows found")
    if pd09_data:
        print("PD09 keys:", list(pd09_data.keys()))
