import json
import re

# The real source of dates is the generated data from our first run:
with open('backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.json', 'r', encoding='utf-8') as f:
    datos = json.load(f)
    
# Map each lot to its dates from RC.CC.05 or RC.CC.07 or anywhere that has dates
lot_fechas = {}
for lot, data in datos.items():
    fechas = set()
    for reg, reg_data in data.items():
        if isinstance(reg_data, dict) and 'controles' in reg_data:
            for c_name, c_data in reg_data['controles'].items():
                if isinstance(c_data, dict) and 'labels' in c_data:
                    for l in c_data['labels']:
                        if re.match(r'\d{2}/\d{2}/\d{4}', str(l)):
                            fechas.add(l.split(' ')[0])
    lot_fechas[lot] = list(fechas)

# Load log
with open(r'C:\Users\HP\.gemini\antigravity-ide\brain\ec519a58-3936-4045-851a-0de0d035b53e\.system_generated\tasks\task-2755.log', 'r', encoding='utf-8') as f:
    log_content = f.read()

# Parse log: Tab X: PLL X | PLL# X | Fecha: DD/MM/YYYY
date_mapping = {}
for line in log_content.split('\n'):
    if 'Tab' in line and 'Fecha:' in line:
        parts = line.split('Fecha:')
        if len(parts) == 2:
            fecha_str = parts[1].strip()
            if fecha_str:
                tab_match = re.search(r'Tab\s+(\d+):', line)
                if tab_match:
                    tab_idx = int(tab_match.group(1))
                    date_mapping[tab_idx] = fecha_str

# Group by lot
lot_ranges = {}
current_lot = None
start_plla = None
end_plla = None

sorted_tabs = sorted(date_mapping.keys())
for tab_idx in sorted_tabs:
    fecha = date_mapping[tab_idx]
    
    found_lot = None
    for lot_key, fechas in lot_fechas.items():
        if fecha in fechas:
            found_lot = lot_key
            break
            
    if found_lot:
        if found_lot == current_lot:
            end_plla = tab_idx
        else:
            if current_lot:
                lot_ranges[current_lot] = (start_plla, end_plla)
            current_lot = found_lot
            start_plla = tab_idx
            end_plla = tab_idx
    else:
        # Date not found in any lot
        pass

if current_lot:
    lot_ranges[current_lot] = (start_plla, end_plla)

print('RANGOS_PLANILLAS_LOTES = {')
for lot, (start, end) in lot_ranges.items():
    print(f"    '{lot}': ({start}, {end}),")
print('}')
