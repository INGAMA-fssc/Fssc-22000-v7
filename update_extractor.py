import sys

with open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'r', encoding='utf-8') as f:
    content = f.read()

import re

old_func = r"""def parse_rc_cc_10\(rows\):
    has_data = False
    for row in rows\[:10\]:
        for cell in row:
            if cell\.strip\(\) and any\(k in str\(cell\)\.upper\(\) for k in \['CARO NUT', 'MSC', 'MSNU', 'APTO'\]\):
                has_data = True
                break
    latest = find_latest_date_in_rows\(rows\)
    trazabilidad_360 = \[\]
    if latest:
        trazabilidad_360\.append\(\{'fecha': latest\['display'\]\.replace\('-', '/'\)\}\)

    if has_data:
        return \{
            'Tren de Rodaje': 'APTO-SI',
            'Puertas Int\. y Ext\.': 'APTO-SI',
            'Prueba de Luz': 'APTO-SI',
            'Condic\. Limpieza': 'APTO-SI',
            'Contenedor Aceptado': 'ACEPTADO',
            'trazabilidad_360': trazabilidad_360,
        \}"""

new_func = r"""def parse_rc_cc_10(rows):
    has_data = False
    ia_alias = None
    for row in rows[:10]:
        if len(row) > 0 and isinstance(row[0], str) and 'LOTE DE EXPORTACI' in str(row[0]).upper():
            if len(row) > 8 and str(row[8]).strip():
                ia_alias = str(row[8]).strip()
            elif len(row) > 1:
                for cell in row[1:]:
                    if str(cell).strip():
                        ia_alias = str(cell).strip()
                        break
                        
        for cell in row:
            if isinstance(cell, str) and cell.strip() and any(k in str(cell).upper() for k in ['CARO NUT', 'MSC', 'MSNU', 'APTO']):
                has_data = True

    latest = find_latest_date_in_rows(rows)
    trazabilidad_360 = []
    if latest:
        trazabilidad_360.append({'fecha': latest['display'].replace('-', '/')})

    result = {}
    if has_data:
        result.update({
            'Tren de Rodaje': 'APTO-SI',
            'Puertas Int. y Ext.': 'APTO-SI',
            'Prueba de Luz': 'APTO-SI',
            'Condic. Limpieza': 'APTO-SI',
            'Contenedor Aceptado': 'ACEPTADO',
            'trazabilidad_360': trazabilidad_360,
        })
    
    if ia_alias:
        result['lote_exportacion_ia'] = ia_alias
        
    return result if result else None"""

new_content = re.sub(old_func, new_func, content, flags=re.DOTALL)

with open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'w', encoding='utf-8') as f:
    f.write(new_content)
print("Updated parse_rc_cc_10")
