import codecs
content = codecs.open('index.html', 'r', 'utf-8').read()
idx1 = content.find('<script src=\"backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.js')
idx2 = content.find('window.AGGREGATES_BY_TAB_GENERATED =')
print('Script tag at:', idx1)
print('Hardcoded block at:', idx2)
