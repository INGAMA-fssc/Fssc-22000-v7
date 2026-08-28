"""
extractor_balance_flujo_zafra.py
Extrae datos de RC.PD.01 para el Balance de Flujo de Cantidades ZAFRA 2025-2026.
Replica en Python la logica del Google Apps Script "ZAFRA" de INGAMA.
"""

import json
import os
import sys
import urllib.request
import csv
import io

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extractor_registros_calidad_rc_cc import get_tabs

def get_csv_table(sheet_id, gid):
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req) as response:
            return list(csv.reader(io.StringIO(response.read().decode('utf-8'))))
    except Exception as e:
        print(f"Error fetching CSV for gid {gid}: {e}")
        return []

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


def _extract_row(rows):
    """
    Extrae un dict con los campos que necesitamos de una hoja del RC.PD.01 usando formato CSV crudo.
    """
    rec = {}
    rec['numero'] = ''
    rec['fecha_recepcion'] = ''
    rec['proveedor'] = ''
    rec['lote_proveedor'] = ''
    rec['lote_trazabilidad'] = ''
    rec['procedencia'] = ''
    rec['no_guia'] = ''
    rec['cfo'] = ''
    rec['n_sacos'] = '0'
    rec['peso_neto_kg'] = '0'
    rec['precio_caja'] = '0'
    rec['cajas'] = '0'

    for i, row in enumerate(rows):
        row_ext = row + [''] * max(0, 16 - len(row))
        
        if 'No.' in str(row_ext[14]): 
            rec['numero'] = str(row_ext[15]).strip()
        if 'Fecha de' in str(row_ext[5]): 
            rec['fecha_recepcion'] = str(row_ext[9]).strip()
        if 'Proveedor:' in str(row_ext[0]):
            rec['proveedor'] = str(row_ext[2]).strip()
            rec['lote_proveedor'] = str(row_ext[9]).strip()
            rec['lote_trazabilidad'] = str(row_ext[15]).strip()
        if 'MUNICIPIO:' in str(row_ext[12]): 
            rec['procedencia'] = str(row_ext[14]).strip()
        if 'GUÍA DE TRANSPORTE:' in str(row_ext[0]) or 'GUA DE TRANSPORTE:' in str(row_ext[0]) or 'GUIA DE TRANSPORTE' in str(row_ext[0].upper()): 
            rec['no_guia'] = str(row_ext[4]).strip()
        if 'CFO:' in str(row_ext[0]): 
            rec['cfo'] = str(row_ext[1]).strip()
            
        # Totals
        if 'Total' in str(row_ext[12]) and 'Descuentos' not in str(row_ext[12]): 
            rec['n_sacos'] = str(row_ext[13]).strip()
        if 'Peso Neto' in str(row_ext[12]): 
            rec['peso_neto_kg'] = str(row_ext[15]).strip()
        if 'Peso de Compra' in str(row_ext[0]):
            rec['precio_caja'] = str(row_ext[4]).strip()
            rec['cajas'] = str(row_ext[7]).strip()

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
        
        if grp:
            tot_row['fecha_recepcion'] = grp[0].get('fecha_recepcion', '')
            tot_row['proveedor'] = grp[0].get('proveedor', '')
            tot_row['lote_proveedor'] = grp[0].get('lote_proveedor', '')
            tot_row['lote_trazabilidad'] = grp[0].get('lote_trazabilidad', '')
            tot_row['procedencia'] = grp[0].get('procedencia', '')
            tot_row['cfo'] = grp[0].get('cfo', '')

        for k in NUMERIC_KEYS:
            v = round(total[k], 2)
            tot_row[k] = v if v else ''
        rows_out.append(tot_row)

    for i, tab in enumerate(tabs):
        tab_name_upper = tab['name'].strip().upper()
        if 'CALCULO' in tab_name_upper or 'RESUMEN' in tab_name_upper:
            print(f'  Saltando tab no-CP: {tab["name"]}')
            continue
            
        try:
            sheet_rows = get_csv_table(RC_PD_01_ID, tab['gid'])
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
