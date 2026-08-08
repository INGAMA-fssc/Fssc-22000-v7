import sys, json, re
sys.path.extend(['backend/src/integrations', 'backend/src/core'])
import extractor_registros_calidad_rc_cc as ext

def parse_rc_cc_13_test(rows):
    groups = {}
    for row in rows[1:]:
        if len(row) > 26:
            c0 = str(row[0] or '').strip()
            c1 = str(row[1] or '').strip()
            date_val = None
            if re.match(r'^\d{1,2}[-/]\d{1,2}[-/]\d{4}$', c0):
                date_val = c0
            elif re.match(r'^\d{1,2}[-/]\d{1,2}[-/]\d{4}$', c1):
                date_val = c1
            if date_val:
                if date_val not in groups:
                    groups[date_val] = []
                groups[date_val].append(row)
    if not groups: return {}
    results = []
    for date_val, g_rows in groups.items():
        tara, neto, difs, labels = [], [], [], []
        for row in g_rows:
            t_val = ext.to_float(row[24])
            n_val = ext.to_float(row[23])
            dif_val = ext.to_float(row[6])
            if t_val is not None and n_val is not None:
                tara.append(t_val)
                neto.append(n_val)
                if dif_val is not None: difs.append(dif_val)
                labels.append(str(row[2] or '').strip() or f"M{len(tara)}")
        if not tara: continue
        cumple = all((row[26] or '').strip().upper() == 'SI' for row in g_rows)
        res = {
            'Tara Promedio (kg)': ext.make_series_payload(tara, labels, 'mean'),
            'Peso Neto (kg)': ext.make_series_payload(neto, labels, 'mean'),
            'Cumple': 'SI' if cumple else 'NO',
            '__fecha__': date_val
        }
        if difs: res['Diferencia (kg)'] = ext.make_series_payload(difs, labels, 'mean')
        results.append(res)
    return results

sheet_id = ext.SHEETS['RC.CC.13']
for tab in ext.get_tabs(sheet_id):
    if tab['name'] in ('BSI 01-26 PLL01', 'DA 01-CV PLL02'):
        print(f"--- {tab['name']} ---")
        parsed = parse_rc_cc_13_test(ext.get_table(sheet_id, tab['gid']))
        print(json.dumps(parsed, indent=2))
