import codecs
import re

with codecs.open(r'backend\src\integrations\extractor_registros_produccion_rc_pd.py', 'r', encoding='utf-8') as f:
    content = f.read()

old_pattern = r'tabla_rows\.append\(\{"fecha": fecha, "prod_acum_kg": kg_str, "_kg_raw": kg\}\)'
new_repl = r'''        medium_kg = _pn(row, 6) or 0
        midget_kg = _pn(row, 10) or 0
        tabla_rows.append({"fecha": fecha, "prod_acum_kg": kg_str, "_kg_raw": kg, "medium_kg": medium_kg, "midget_kg": midget_kg})'''

content = re.sub(old_pattern, new_repl, content)

with codecs.open(r'backend\src\integrations\extractor_registros_produccion_rc_pd.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Regex replace done for RC.PD.03!')
