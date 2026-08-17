import json
with open('backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.json', 'r', encoding='utf-8') as f:
    d = json.load(f)
for k, v in d.items():
    if 'RC.CC.10' in v:
        print(f"{k}: {v['RC.CC.10'].get('lote_exportacion_ia', 'NOT FOUND')}")
