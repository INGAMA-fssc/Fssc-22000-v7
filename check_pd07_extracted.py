import json, codecs, re

with codecs.open('backend/src/core/memoria_calculos/datos_generados_produccion_rc_pd.js', 'r', encoding='utf-8') as f:
    js_content = f.read()

data = json.loads(js_content[js_content.find('{'):js_content.rfind('}')+1])

def get_tab_data(code, lote_key):
    sheet_data = data.get(code)
    clean_target = re.sub(r'\s+', '', lote_key).upper()
    for k in sheet_data['byTab'].keys():
        if clean_target in re.sub(r'\s+', '', k).upper():
            return sheet_data['byTab'][k]

pd07 = get_tab_data('RC.PD.07', 'RG 01-CV')
for r in pd07['tabla_rows']:
    print(f"PLLA {r.get('plla')}: Medium {r.get('medium_kg')}, Midget {r.get('midget_kg')}")
