import codecs

with codecs.open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'r', 'utf-8') as f:
    content = f.read()

# 1. Update _lot_from_rows regex
old_regex = "m = re.search(r'\\\\b(ORG|CONV)\\\\.?\\\\s*0*(\\\\d+)\\\\b', s)"
new_regex = "m = re.search(r'\\\\b(ORG|CONV|IA)\\\\.?\\\\s*-?\\\\s*0*(\\\\d+)\\\\b', s)"
content = content.replace(old_regex, new_regex)

# 2. Update populate_lot_mapping to include IA mapping
old_pop = '''            for k, v in data.items():
                prov = v.get('lote_proveedor')
                traz = v.get('lote_trazabilidad')
                if prov and traz:
                    norm_traz = re.sub(r'[^A-Z0-9]', '', str(traz).upper())
                    if norm_traz:
                        LOT_MAPPING[norm_traz] = prov'''

new_pop = '''            for idx, (k, v) in enumerate(data.items(), start=1):
                prov = v.get('lote_proveedor')
                traz = v.get('lote_trazabilidad')
                if prov and traz:
                    norm_traz = re.sub(r'[^A-Z0-9]', '', str(traz).upper())
                    if norm_traz:
                        LOT_MAPPING[norm_traz] = prov
                if prov:
                    LOT_MAPPING[f'IA{idx:02d}'] = prov
                    LOT_MAPPING[f'IA{idx}'] = prov'''
content = content.replace(old_pop, new_pop)

with codecs.open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'w', 'utf-8') as f:
    f.write(content)
print('Updated successfully')
