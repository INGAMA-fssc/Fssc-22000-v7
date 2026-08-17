import json

with open('backend/src/core/memoria_calculos/datos_generados_produccion_rc_pd.json', 'r', encoding='utf-8') as f:
    prod_data = json.load(f)

with open('backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.json', 'r', encoding='utf-8') as f:
    cal_data = json.load(f)
    
lots = set()

prod_tabs = prod_data.get('RC.PD.13', {}).get('byTab', {})
for lot in prod_tabs.keys():
    lots.add(lot)
    
for lot in cal_data.keys():
    lots.add(lot)
    
riberalta = []
lapaz = []
custodia = []
unmapped = []

for lot in lots:
    has_13 = lot in prod_tabs
    has_10 = lot in cal_data and 'RC.CC.10' in cal_data[lot]
        
    if not has_13 and not has_10:
        riberalta.append(lot)
    elif has_13 and not has_10:
        lapaz.append(lot)
    elif has_13 and has_10:
        custodia.append(lot)
    else:
        unmapped.append(lot)
        
print('En almacenes de RIBERALTA (!13 y !10):')
for l in sorted(riberalta): print('  -', l)

print('\nEn almacenes de LA PAZ (13 y !10):')
for l in sorted(lapaz): print('  -', l)

print('\nEN CUSTODIA DEL CLIENTE (13 y 10):')
for l in sorted(custodia): print('  -', l)
