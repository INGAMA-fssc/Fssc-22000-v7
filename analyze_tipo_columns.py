import codecs, sys
sys.stdout.reconfigure(encoding='utf-8')
with codecs.open(r'backend\src\integrations\extractor_registros_calidad_rc_cc.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Show first 30 lines of each parse function to understand column/tipo usage
targets = {
    'parse_rc_cc_01': 473,
    'parse_rc_cc_02': 356,
    'parse_rc_cc_04': 512,
    'parse_rc_cc_05': 595,
    'parse_rc_cc_06': 964,
    'parse_rc_cc_07': 1025,
    'parse_rc_cc_09': 1193,
    'parse_rc_cc_10': 1321,
    'parse_rc_cc_11': 732,
    'parse_rc_cc_13': 271,
    'parse_rc_cc_14': 1396,
}

for name, start in targets.items():
    idx = start - 1  # 0-based
    print(f'\n=== {name} (starts at line {start}) ===')
    # Look for 'tipo', 'medium', 'midget', 'calibre', 'tipo_almendra' in next 40 lines
    for i in range(idx, min(idx+40, len(lines))):
        l = lines[i].strip()
        low = l.lower()
        if any(kw in low for kw in ['tipo', 'medium', 'midget', 'calibre', 'almendra', 'row[2]', 'row[3]']):
            print(f'  Line {i+1}: {l[:100]}')
