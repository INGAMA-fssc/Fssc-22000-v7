import json

with open('backend/src/core/memoria_calculos/metadatos_lotes_produccion.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for k, v in data.items():
    if isinstance(v, dict) and 'comercializacion' in v:
        print(f"{k}: {v['comercializacion']}")
