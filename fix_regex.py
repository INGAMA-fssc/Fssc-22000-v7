import sys, re
path = 'backend/src/integrations/extractor_registros_produccion_rc_pd.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Regex fix for num_insp
old_insp = '''        if "FECHA DE INSPECC" in _cell(r, 1).upper() or "FECHA DE INSPECC" in _cell(r, 0).upper():
            fecha_insp = _cell(r, 3) or _cell(r, 2)
            num_insp = _cell(r, 7) or _cell(r, 6)'''
new_insp = '''        if "FECHA DE INSPECC" in _cell(r, 1).upper() or "FECHA DE INSPECC" in _cell(r, 0).upper():
            fecha_insp = _cell(r, 3) or _cell(r, 2)
            raw_insp = _cell(r, 7) or _cell(r, 6)
            m_insp = re.search(r'\\d+', raw_insp)
            if m_insp:
                num_insp = m_insp.group(0)
                if len(num_insp) == 1:
                    num_insp = "0" + num_insp'''
content = content.replace(old_insp, new_insp)

# 2. Regex fix for num_cc
old_cc = '''        for col in [8, 9, 10, 7]:
            val = _cell(r, col)
            m = re.search(r'(\\d{3}/\\d{4})', val)'''
new_cc = '''        # Evitar sobreescribir si ya encontramos un match en filas anteriores y estamos en filas de abajo
        for col in [8, 9, 10, 7]:
            val = _cell(r, col)
            m = re.search(r'(\\d{1,3}/\\d{2,4})', val)'''
content = content.replace(old_cc, new_cc)

# 3. Cache buster for get_sheet_rows_csv
old_csv = '''def get_sheet_rows_csv(sheet_id, gid):
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={gid}"'''
new_csv = '''def get_sheet_rows_csv(sheet_id, gid):
    import time
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={gid}&t={int(time.time())}"'''
content = content.replace(old_csv, new_csv)

# 4. Sleep in tab loop
old_sleep = '''        for tab in tabs:
            try:
                rows = get_sheet_rows_csv(sheet_id, tab["gid"])'''
new_sleep = '''        for tab in tabs:
            import time
            time.sleep(1.0)
            try:
                rows = get_sheet_rows_csv(sheet_id, tab["gid"])'''
content = content.replace(old_sleep, new_sleep)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print('Done')
