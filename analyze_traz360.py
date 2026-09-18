import codecs, sys
sys.stdout.reconfigure(encoding='utf-8')
with codecs.open(r'backend\src\integrations\extractor_registros_calidad_rc_cc.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Deeper scan - look at trazabilidad_360 in each function to understand date structure
# Also look for what columns have tipo data
funcs = {
    'parse_rc_cc_01': (473, 512),
    'parse_rc_cc_02': (356, 473),
    'parse_rc_cc_04': (512, 595),
    'parse_rc_cc_05': (595, 732),
    'parse_rc_cc_06': (964, 1025),
    'parse_rc_cc_07': (1025, 1107),
    'parse_rc_cc_09': (1193, 1321),
    'parse_rc_cc_10': (1321, 1396),
    'parse_rc_cc_11': (732, 964),
    'parse_rc_cc_13': (271, 356),
    'parse_rc_cc_14': (1396, 1425),
}

for name, (start, end) in funcs.items():
    idx_start = start - 1
    idx_end = min(end - 1, len(lines))
    print(f'\n=== {name} ===')
    # Find trazabilidad_360 lines and date extraction
    for i in range(idx_start, idx_end):
        l = lines[i].strip()
        low = l.lower()
        if 'trazabilidad_360' in low or 'fecha' in low[:30]:
            print(f'  Line {i+1}: {l[:110]}')
