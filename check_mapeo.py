import json
with open('backend/src/core/memoria_calculos/mapeo_trazabilidad_lotes.json', 'r', encoding='utf-8') as f:
    mapeo = json.load(f)
for lote_exp, data in mapeo.items():
    if 'IA-005' in lote_exp:
        print(f"{lote_exp}: {data['lotes_mp']}")
