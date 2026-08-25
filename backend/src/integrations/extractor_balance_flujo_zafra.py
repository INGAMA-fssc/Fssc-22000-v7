"""
extractor_balance_flujo_zafra.py
Extrae datos de RC.PD.01 para el Balance de Flujo de Cantidades ZAFRA 2025-2026.
Replica en Python la logica del Google Apps Script "ZAFRA" de INGAMA.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extractor_registros_calidad_rc_cc import get_tabs, get_table

# ── ID del spreadsheet fuente (RC.PD.01) ─────────────────────────────────
RC_PD_01_ID = '14E6s93GykPGqpVJH9f4gyKiXYV5yutpIvWOAFF7OmYg'

# ── Columnas de salida ────────────────────────────────────────────────────
COLUMNS = [
    {'key': 'numero',           'label': 'N Guia',             'align': 'center', 'width': 75},
    {'key': 'fecha_recepcion',  'label': 'Fecha Recepcion',    'align': 'center', 'width': 110},
    {'key': 'proveedor',        'label': 'PROVEEDOR',          'align': 'left',   'width': 190},
    {'key': 'lote_proveedor',   'label': 'LOTE Proveedor',     'align': 'center', 'width': 110},
    {'key': 'lote_trazabilidad','label': 'Lote Trazabilidad',  'align': 'center', 'width': 130},
    {'key': 'procedencia',      'label': 'Procedencia',        'align': 'left',   'width': 130},
    {'key': 'cfo',              'label': 'CFO',                'align': 'center', 'width': 80},
    {'key': 'n_sacos',          'label': 'N SACOS',            'align': 'center', 'width': 80},
    {'key': 'peso_neto_kg',     'label': 'KILOS',              'align': 'right',  'width': 95},
    {'key': 'precio_caja',      'label': 'P/Cja',              'align': 'right',  'width': 80},
    {'key': 'cajas',            'label': 'CAJAS',              'align': 'right',  'width': 80},
]

NUMERIC_KEYS = {'peso_neto_kg', 'precio_caja', 'cajas', 'n_sacos'}


def _val(rows, row_idx, col_idx):
    """Lee un valor de la matriz con seguridad."""
    try:
        v = rows[row_idx][col_idx]
        return str(v).strip() if v is not None else ''
    except (IndexError, TypeError):
        return ''


def _find_value_right(row, start_col, max_col=20):
    """Busca el primer valor no vacio a la derecha de start_col."""
    for c in range(start_col + 1, min(max_col, len(row))):
        v = str(row[c]).strip()
        if v:
            return v
    return ''


def _to_num(v):
    """Convierte string a float de forma segura."""
    try:
        return float(str(v).replace(',', '').replace(' ', '').replace('Kg.', '').strip())
    except (ValueError, TypeError):
        return 0.0


def _norm_key(v):
    return str(v or '').strip().upper()


def _extract_row(sheet_rows):
    """
    Extrae un dict con los campos que necesitamos de una hoja del RC.PD.01.
    Basado en la estructura observada:
      Fila 1  (idx 0): No. = col 15
      Fila 3  (idx 2): "Fecha de Recepcion:" en col 5, valor a la derecha
      Fila 4  (idx 3): Proveedor en col 2, Lote Prov en col 9 aprox, Lote Traz col 14
      Fila 5  (idx 4): Provincia / Procedencia en col 8
      Fila 6  (idx 5): Guia de transporte col 5, valor a derecha
      Fila 7  (idx 6): CFO col 5, valor a derecha
      Fila 19 (idx 18): Resumen total sacos en col 13, kg col 15
      Fila 25 (idx 24): Peso Neto col 15
      Fila 26 (idx 25): Precio/Caja col 4, col H=7 cajas
    """
    rec = {}

    # -- No. Registro (fila 1, col P=15)
    rec['numero'] = _val(sheet_rows, 0, 15)

    # -- Fecha de Recepcion (fila 3: valor en col 9, si no buscar a la derecha de la etiqueta)
    if len(sheet_rows) > 2:
        row3 = sheet_rows[2]
        fecha_val = _val(sheet_rows, 2, 9)
        if not fecha_val:
            for ci, cell in enumerate(row3):
                if 'fecha' in str(cell).lower():
                    fecha_val = _find_value_right(row3, ci)
                    break
        rec['fecha_recepcion'] = fecha_val

    # -- Proveedor, Lote Proveedor, Lote Trazabilidad (fila 4)
    # Estructura: Proveedor col2, Lote Prov label col5 -> valor col9, Lote Traz label col12 -> valor col14+
    if len(sheet_rows) > 3:
        row4 = sheet_rows[3]
        rec['proveedor'] = _val(sheet_rows, 3, 2)
        # Lote proveedor: col 9 directamente
        rec['lote_proveedor'] = _val(sheet_rows, 3, 9)
        # Lote trazabilidad: buscar valor a la derecha de la etiqueta (col 12+)
        rec['lote_trazabilidad'] = ''
        for ci, cell in enumerate(row4):
            cs = str(cell).lower()
            if 'trazabilidad' in cs and ci >= 10:
                rec['lote_trazabilidad'] = _find_value_right(row4, ci)
                break

    # -- Procedencia (fila 5, col I=8: municipio/lugar)
    if len(sheet_rows) > 4:
        row5 = sheet_rows[4]
        # Buscar MUNICIPIO o tomar col 8
        for ci, cell in enumerate(row5):
            if 'municipio' in str(cell).lower():
                rec['procedencia'] = _find_value_right(row5, ci)
                break
        else:
            rec['procedencia'] = _val(sheet_rows, 4, 8)

    # -- Guia de transporte / Nota de Venta (fila 6, col 9)
    rec['no_guia'] = _val(sheet_rows, 5, 9)

    # -- CFO (fila 7: col 9 o buscar a la derecha)
    if len(sheet_rows) > 6:
        row7 = sheet_rows[6]
        cfo_val = _val(sheet_rows, 6, 9)
        if not cfo_val:
            for ci, cell in enumerate(row7):
                if 'cfo' in str(cell).lower():
                    cfo_val = _find_value_right(row7, ci)
                    break
        rec['cfo'] = cfo_val

    # -- Total Sacos y KILOS brutos (fila 19: Resumen total)
    if len(sheet_rows) > 18:
        row19 = sheet_rows[18]
        # col 12=Orden "Total", col 13=n_sacos, col 15=kilos
        rec['n_sacos'] = _val(sheet_rows, 18, 13)

    # -- Peso Neto Kg (fila 25 idx 24, col P=15)
    rec['peso_neto_kg'] = _val(sheet_rows, 24, 15)

    # -- Precio / Caja (fila 26 idx 25, col E=4)
    rec['precio_caja'] = _val(sheet_rows, 25, 4)

    # -- Cajas (fila 26 idx 25, col H=7)
    rec['cajas'] = _val(sheet_rows, 25, 7)

    return rec


def build_all():
    """Lee todos los tabs del RC.PD.01 y construye la tabla consolidada."""
    print('Leyendo tabs del RC.PD.01...')
    tabs = get_tabs(RC_PD_01_ID)
    print(f'Total tabs: {len(tabs)}')

    rows_out = []
    prev_lote_key = None
    prev_prov_key = None
    group_rows = []

    def flush_group(grp):
        if not grp:
            return
        rows_out.extend(grp)
        total = {k: 0.0 for k in NUMERIC_KEYS}
        for r in grp:
            for k in NUMERIC_KEYS:
                total[k] += _to_num(r.get(k, 0))
        tot_row = {col['key']: '' for col in COLUMNS}
        tot_row['_tipo'] = 'TOTALES'
        tot_row['numero'] = 'TOTALES'
        for k in NUMERIC_KEYS:
            v = round(total[k], 2)
            tot_row[k] = v if v else ''
        rows_out.append(tot_row)

    for i, tab in enumerate(tabs):
        try:
            sheet_rows = get_table(RC_PD_01_ID, tab['gid'])
        except Exception as e:
            print(f'  Error tab {tab["name"]}: {e}')
            continue

        rec = _extract_row(sheet_rows)
        rec['_tipo'] = 'dato'
        rec['_tab'] = tab['name']

        lote_key = _norm_key(rec.get('lote_proveedor', ''))
        prov_key = _norm_key(rec.get('proveedor', ''))

        if prev_lote_key is not None:
            if lote_key != prev_lote_key or prov_key != prev_prov_key:
                flush_group(group_rows)
                group_rows = []

        group_rows.append(rec)
        prev_lote_key = lote_key
        prev_prov_key = prov_key

        if (i + 1) % 30 == 0:
            print(f'  {i+1}/{len(tabs)} procesados...')

    flush_group(group_rows)

    # TOTAL GENERAL
    grand = {k: 0.0 for k in NUMERIC_KEYS}
    for r in rows_out:
        if r.get('_tipo') == 'dato':
            for k in NUMERIC_KEYS:
                grand[k] += _to_num(r.get(k, 0))

    grand_row = {col['key']: '' for col in COLUMNS}
    grand_row['_tipo'] = 'TOTAL_GENERAL'
    grand_row['numero'] = 'TOTAL GENERAL'
    for k in NUMERIC_KEYS:
        v = round(grand[k], 2)
        grand_row[k] = v if v else ''
    rows_out.append(grand_row)

    print(f'Filas generadas: {len(rows_out)} ({sum(1 for r in rows_out if r.get("_tipo") == "dato")} datos + totales)')
    return {
        'columnas': COLUMNS,
        'filas': rows_out,
    }


def write_files(data):
    # integrations/ -> src/ -> backend/ -> project root -> backend/src/core/memoria_calculos
    base = os.path.normpath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        '..', 'core', 'memoria_calculos'
    ))
    os.makedirs(base, exist_ok=True)
    json_path = os.path.join(base, 'datos_balance_flujo_zafra.json')
    js_path   = os.path.join(base, 'datos_balance_flujo_zafra.js')

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    with open(js_path, 'w', encoding='utf-8') as f:
        f.write('window.DATOS_BALANCE_FLUJO_ZAFRA = ')
        json.dump(data, f, ensure_ascii=False)
        f.write(';\n')

    print(f'Generado: {json_path}')
    print(f'Generado: {js_path}')



if __name__ == '__main__':
    data = build_all()
    write_files(data)
    print('Completado.')
