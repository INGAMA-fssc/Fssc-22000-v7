import sys, os, codecs, re
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table

# 1. Build date -> lot mapping from RC.CC.01
date_to_lot = {}
tabs_01 = get_tabs(SHEETS['RC.CC.01'])

print("Scanning RC.CC.01 for lot dates...")
for i, tab in enumerate(tabs_01):
    lot_name = tab['name'].strip()
    rows = get_table(SHEETS['RC.CC.01'], tab['gid'])
    for row in rows[:50]:
        for cell in row:
            s = str(cell).strip()
            # Match DD/MM/YYYY or D/M/YYYY
            m = re.match(r'^(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})$', s)
            if m:
                d, m_, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
                if y < 100: y += 2000
                date_norm = f"{d:02d}/{m_:02d}/{y}"
                date_to_lot[date_norm] = lot_name

# 2. Read task-2755.log for RC.CC.04 PLLA dates
with open(r'C:\Users\HP\.gemini\antigravity-ide\brain\ec519a58-3936-4045-851a-0de0d035b53e\.system_generated\tasks\task-2755.log', 'r', encoding='utf-8') as f:
    log_content = f.read()

plla_to_date = {}
for line in log_content.split('\n'):
    if 'Tab' in line and 'Fecha:' in line:
        parts = line.split('Fecha:')
        if len(parts) == 2:
            fecha_str = parts[1].strip()
            if fecha_str:
                m_date = re.match(r'^(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})$', fecha_str)
                if m_date:
                    d, m_, y = int(m_date.group(1)), int(m_date.group(2)), int(m_date.group(3))
                    if y < 100: y += 2000
                    date_norm = f"{d:02d}/{m_:02d}/{y}"
                    tab_match = re.search(r'Tab\s+(\d+):', line)
                    if tab_match:
                        tab_idx = int(tab_match.group(1))
                        plla_to_date[tab_idx] = date_norm

# 3. Group by lot
lot_ranges = {}
current_lot = None
start_plla = None
end_plla = None

sorted_tabs = sorted(plla_to_date.keys())
for tab_idx in sorted_tabs:
    fecha = plla_to_date[tab_idx]
    found_lot = date_to_lot.get(fecha)
    
    if found_lot:
        if found_lot == current_lot:
            end_plla = tab_idx
        else:
            if current_lot:
                lot_ranges[current_lot] = (start_plla, end_plla)
            current_lot = found_lot
            start_plla = tab_idx
            end_plla = tab_idx

if current_lot:
    lot_ranges[current_lot] = (start_plla, end_plla)

print("\n\nRANGOS_PLANILLAS_LOTES = {")
for lot, (start, end) in lot_ranges.items():
    print(f"    '{lot}': ({start}, {end}),")
print("}")
