import codecs

with codecs.open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'r', 'utf-8') as f:
    content = f.read()

old = '''RANGOS_PLANILLAS_LOTES = {
    'RG 01-CV': (1, 8),
    'RG 02-CV': (9, 14),
    'BSI 01-26': (15, 21),
    'DA 01-CV': (22, 28)
}'''
new = '''RANGOS_PLANILLAS_LOTES = {
    'RG 01-CV': (1, 8),
    'RG 02-CV': (9, 14),
    'BSI 01-26': (15, 21),
    'DA 01-CV': (22, 28),
    'AA 01-26': (29, 34),
    'AA 02-26': (35, 40), # Placeholder, I will ask user for exact ranges
}'''

content = content.replace(old, new)
with codecs.open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'w', 'utf-8') as f:
    f.write(content)
print('Updated rangos successfully')
