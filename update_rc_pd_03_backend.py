import sys
import codecs

with codecs.open(r'backend\src\integrations\extractor_registros_produccion_rc_pd.py', 'r', encoding='utf-8') as f:
    content = f.read()

old_logic = '''
        if kg is None:
            continue

        kg_str = _fmt_num(kg)
        tabla_rows.append({"fecha": fecha, "prod_acum_kg": kg_str, "_kg_raw": kg})
        kg_vals.append(kg)
'''

new_logic = '''
        if kg is None:
            continue

        # Extract Medium (Col G = idx 6) and Midget (Col K = idx 10) for type filtering
        medium_kg = _pn(row, 6) or 0
        midget_kg = _pn(row, 10) or 0

        kg_str = _fmt_num(kg)
        tabla_rows.append({
            "fecha": fecha, 
            "prod_acum_kg": kg_str, 
            "_kg_raw": kg,
            "medium_kg": medium_kg,
            "midget_kg": midget_kg
        })
        kg_vals.append(kg)
'''

content = content.replace(old_logic, new_logic)

with codecs.open(r'backend\src\integrations\extractor_registros_produccion_rc_pd.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done injecting Medium/Midget into RC.PD.03 backend extraction!')
