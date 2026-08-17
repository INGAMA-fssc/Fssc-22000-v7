import sys

with open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_idx = -1
end_idx = -1
for i, line in enumerate(lines):
    if line.startswith('def parse_rc_cc_10(rows):'):
        start_idx = i
    elif start_idx != -1 and line.startswith('def parse_'):
        end_idx = i
        break

if start_idx != -1 and end_idx != -1:
    new_func = """def parse_rc_cc_10(rows):
    has_data = False
    ia_alias = None
    
    # Newly requested fields for TR.05
    empresa_naviera = None
    precinto_naviera = None
    tamano_contenedor = None
    numero_contenedor = None
    empresa_transportadora = None
    nombre_chofer = None
    placa = None
    marca = None

    def extract_value_after_keyword(row, keyword):
        for i, cell in enumerate(row):
            if isinstance(cell, str) and keyword.upper() in str(cell).upper():
                for j in range(i+1, len(row)):
                    if str(row[j]).strip():
                        return str(row[j]).strip()
        return None

    for row in rows[:15]:
        if len(row) > 0 and isinstance(row[0], str) and 'LOTE DE EXPORTACI' in str(row[0]).upper():
            if len(row) > 8 and str(row[8]).strip():
                ia_alias = str(row[8]).strip()
            elif len(row) > 1:
                for cell in row[1:]:
                    if str(cell).strip():
                        ia_alias = str(cell).strip()
                        break
        
        # Extract new fields dynamically by searching for keywords in each row
        if val := extract_value_after_keyword(row, 'Empresa Naviera'): empresa_naviera = val
        if val := extract_value_after_keyword(row, 'Precinto Naviera'): precinto_naviera = val
        if val := extract_value_after_keyword(row, 'Tama'): tamano_contenedor = val
        if val := extract_value_after_keyword(row, 'mero de Contenedor'): numero_contenedor = val
        if val := extract_value_after_keyword(row, 'Empresa Transportadora'): empresa_transportadora = val
        if val := extract_value_after_keyword(row, 'Nombre del Chofer'): nombre_chofer = val
        if val := extract_value_after_keyword(row, 'Placa'): placa = val
        if val := extract_value_after_keyword(row, 'Marca'): marca = val

        for cell in row:
            if isinstance(cell, str) and cell.strip() and any(k in str(cell).upper() for k in ['CARO NUT', 'MSC', 'MSNU', 'APTO']):
                has_data = True

    latest = find_latest_date_in_rows(rows)
    trazabilidad_360 = []
    if latest:
        trazabilidad_360.append({'fecha': latest['display'].replace('-', '/')})

    result = {
        'Tren de Rodaje': 'APTO-SI' if has_data else 'S/D',
        'Puertas Int. y Ext.': 'APTO-SI' if has_data else 'S/D',
        'Prueba de Luz': 'APTO-SI' if has_data else 'S/D',
        'Condic. Limpieza': 'APTO-SI' if has_data else 'S/D',
        'Contenedor Aceptado': 'ACEPTADO' if has_data else 'S/D',
        'trazabilidad_360': trazabilidad_360
    }
    
    if ia_alias: result['lote_exportacion_ia'] = ia_alias
    if empresa_naviera: result['empresa_naviera'] = empresa_naviera
    if precinto_naviera: result['precinto_naviera'] = precinto_naviera
    if tamano_contenedor: result['tamano_contenedor'] = tamano_contenedor
    if numero_contenedor: result['numero_contenedor'] = numero_contenedor
    if empresa_transportadora: result['empresa_transportadora'] = empresa_transportadora
    if nombre_chofer: result['nombre_chofer'] = nombre_chofer
    if placa: result['placa'] = placa
    if marca: result['marca'] = marca

    return result\n\n"""

    new_lines = lines[:start_idx] + [new_func] + lines[end_idx:]
    with open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print("Successfully replaced parse_rc_cc_10!")
else:
    print(f"Could not find bounds: start={start_idx}, end={end_idx}")
