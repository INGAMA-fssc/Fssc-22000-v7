import json

def convert():
    with open('backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    with open('backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc_v12.js', 'w', encoding='utf-8') as f:
        f.write('window.AGGREGATES_BY_TAB_GENERATED = ' + json.dumps(data) + ';\n')

if __name__ == '__main__':
    convert()
