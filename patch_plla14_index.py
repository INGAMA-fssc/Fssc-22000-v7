import codecs

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'r', 'utf-8') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    new_lines.append(line)
    if "plla = _cell(row, plla_idx)" in line:
        new_lines.append('        if tab_name == "RG 02-CV" and fecha == "13-2" and (not plla or str(plla).strip() == "-" or str(plla).strip() == "—"):\n')
        new_lines.append('            plla = "14"\n')

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'w', 'utf-8') as f:
    f.writelines(new_lines)
    
print("Patched correctly by line!")
