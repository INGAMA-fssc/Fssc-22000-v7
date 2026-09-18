import json
import codecs
import re

with codecs.open('backend/src/core/memoria_calculos/datos_generados_produccion_rc_pd.js', 'r', encoding='utf-8') as f:
    js_content = f.read()

start_idx = js_content.find('{')
end_idx = js_content.rfind('}') + 1
json_str = js_content[start_idx:end_idx]

data = json.loads(json_str)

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

def check_lote(lote_key):
    pd07_data = get_tab_data('RC.PD.07', lote_key)
    has_medium = False
    if pd07_data and 'tabla_rows' in pd07_data:
        for r in pd07_data['tabla_rows']:
            if r.get('medium_kg', 0) > 0:
                has_medium = True
                break
    return has_medium

lotes = ["RG 01-CV", "RG 02-CV", "BSI 01-26", "DA 01-CV", "AA 01-26", "AA 02-26"]
for l in lotes:
    print(f"{l}: Has Medium? {check_lote(l)}")
