import codecs

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'r', 'utf-8') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if "medium_cajas = (_pn(r_top, 6) or 0) + (_pn(r_bot, 6) if r_bot else 0)" in line:
        new_lines.append('        medium_cajas = _pn(r_top, 6) or 0\n')
    elif "midget_cajas = (_pn(r_top, 9) or 0) + (_pn(r_bot, 9) if r_bot else 0)" in line:
        new_lines.append('        midget_cajas = _pn(r_top, 9) or 0\n')
    else:
        new_lines.append(line)

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'w', 'utf-8') as f:
    f.writelines(new_lines)
    
print("Patched correctly!")
