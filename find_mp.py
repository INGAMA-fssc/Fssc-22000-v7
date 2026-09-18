import json
with open('backend/src/core/memoria_calculos/mapeo_trazabilidad_lotes.json', 'r', encoding='utf-8') as f:
    mapeo = json.load(f)
for k, v in mapeo.items():
    if 'IA-001' in k:
        print(f"{k}: {v['lotes_mp']}")
    if 'IA-005' in k:
        print(f"{k}: {v['lotes_mp']}")
