import codecs, sys
sys.stdout.reconfigure(encoding='utf-8')
with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

checks = [
    ('var currentTrazTipo', 'Var declaration'),
    ('function onTrazTipoChange', 'Function def'),
    ('trazTipoSelect', 'UI dropdown'),
    ('r.medium_kg || 0) > 0', 'PD05 medium filter'),
    ('r.midget_kg || 0) > 0', 'PD05 midget filter'),
    ('tiposPorFecha08', 'CC08 tipos filter'),
    ('filasAuto.filter', 'CC17 filas filter'),
]
all_ok = True
for needle, desc in checks:
    found = needle in content
    status = 'OK' if found else 'MISSING'
    if not found:
        all_ok = False
    print(f'{status}: {desc}')

print()
print('ALL OK' if all_ok else 'SOME CHECKS FAILED')
