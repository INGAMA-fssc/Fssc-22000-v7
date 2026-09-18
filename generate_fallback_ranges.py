import json

REFERENCE_TAB_ORDER = [
    'RG 01-CV', 'RG 02-CV', 'BSI 01-26', 'DA 01-CV', 'AA 01-26', 'AA 02-26',
    'RG 03-CV', 'RG 04-CV', 'FV 01-CV', 'DA 02-CV', 'RE 01-CV', 'BSI 02-26',
    'BSI 03-26', 'BSI 04-26', 'BSI 05-26', 'RG 05-CV', 'DA 03-CV', 'DA 04-CV',
    'DA 05-CV', 'AA 03-26', 'DA 06-CV', 'RG 06-CV', 'BSI 06-26', 'MB 01-CV',
    'AA 08-26', 'Copia de AA 08-26'
]

manual = {
    'RG 01-CV': (1, 8),
    'RG 02-CV': (9, 14),
    'BSI 01-26': (15, 21),
    'DA 01-CV': (22, 28),
    'AA 01-26': (29, 34),
    'AA 02-26': (35, 40),
    'RG 03-CV': (41, 46),
    'RG 04-CV': (47, 55),
}

with open('backend/src/core/memoria_calculos/metadatos_lotes_produccion.json', 'r', encoding='utf-8') as f:
    meta = json.load(f)

current_plla = 56
res = dict(manual)

for lot in REFERENCE_TAB_ORDER:
    if lot in res: continue
    
    count = meta.get(lot, {}).get('recepciones_count', 7)
    if not isinstance(count, int): count = 7
    
    if current_plla + count - 1 > 161:
        count = 161 - current_plla + 1
        
    if current_plla > 161:
        res[lot] = (161, 161)
    else:
        res[lot] = (current_plla, current_plla + count - 1)
        current_plla += count

print('RANGOS_PLANILLAS_LOTES = {')
for lot, (start, end) in res.items():
    print(f"    '{lot}': ({start}, {end}),")
print('}')
