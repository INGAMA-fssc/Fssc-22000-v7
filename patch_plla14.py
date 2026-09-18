import codecs

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'r', 'utf-8') as f:
    content = f.read()

old_plla = """        plla = _cell(row, plla_idx)
        plla_str = str(plla).strip().split('.')[0].lstrip('0')"""

new_plla = """        plla = _cell(row, plla_idx)
        if tab_name == "RG 02-CV" and fecha == "13-2" and not str(plla).strip():
            plla = "14"
        plla_str = str(plla).strip().split('.')[0].lstrip('0')"""

if old_plla in content:
    content = content.replace(old_plla, new_plla)
    with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'w', 'utf-8') as f:
        f.write(content)
    print("Patch applied.")
else:
    print("Could not find the target string!")
