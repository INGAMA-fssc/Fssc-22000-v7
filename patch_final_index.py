import codecs

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'r', 'utf-8') as f:
    lines = f.readlines()

new_lines = lines[:1707] + [
    '        medium_cajas = _pn(row, 7) or 0\n',
    '        midget_cajas = _pn(row, 10) or 0\n'
]

for i, line in enumerate(lines[1707:1716]):
    if i == 1715 - 1707:
        new_lines.append(line.replace('}', ',\n            "medium_cajas": medium_cajas,\n            "medium_kg": medium_cajas * 20 if medium_cajas else 0,\n            "midget_cajas": midget_cajas,\n            "midget_kg": midget_cajas * 20 if midget_cajas else 0\n        }'))
    else:
        new_lines.append(line)

new_lines += lines[1716:]

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'w', 'utf-8') as f:
    f.writelines(new_lines)
    
print("Patched correctly by index!")
