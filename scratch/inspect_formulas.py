import re
import openpyxl

content = open('TRAZABILIDAD/RC_PD_Panel_Nuevo.gs', 'r', encoding='utf-8').read()

lines = content.split('\n')
in_data = False
current_key = None
data = {}
for line in lines:
    if 'const REPORT_FORMULAS_DATA = {' in line:
        in_data = True
        continue
    if in_data:
        if line.strip() == '};' or line.strip() == '}':
            break
        m_key = re.search(r'"([^"]+)"\s*:\s*\[', line)
        if m_key:
            current_key = m_key.group(1)
            data[current_key] = []
            continue
        m_cell = re.search(r'cell:\s*"([^"]+)"', line)
        if m_cell and current_key:
            data[current_key].append(m_cell.group(1))

def a1_to_coords(a1):
    cleaned = a1.replace("$", "").split(":")[0]
    match = re.match(r'^([A-Z]+)(\d+)$', cleaned, re.IGNORECASE)
    if not match: return 1, 1
    col_str = match.group(1).upper()
    row = int(match.group(2))
    col = 0
    for c in col_str:
        col = col * 26 + (ord(c) - 64)
    return row, col

for k, cells in data.items():
    coords = [a1_to_coords(c) for c in cells]
    by_col = {}
    for r, c in coords:
        if c not in by_col: by_col[c] = []
        by_col[c].append(r)
    
    blocks = []
    for c in sorted(by_col.keys()):
        rows = sorted(by_col[c])
        start_r = rows[0]
        prev_r = rows[0]
        for r in rows[1:]:
            if r == prev_r + 1:
                prev_r = r
            else:
                blocks.append((c, start_r, prev_r))
                start_r = r
                prev_r = r
        blocks.append((c, start_r, prev_r))
    
    print(f"Sheet '{k}': {len(cells)} cells, grouped into {len(blocks)} column-segment blocks:")
    for c, s, e in blocks[:10]:
        col_letter = openpyxl.utils.get_column_letter(c)
        print(f"  {col_letter}{s}:{col_letter}{e} ({e-s+1} cells)")
    if len(blocks) > 10:
        print("  ...")
