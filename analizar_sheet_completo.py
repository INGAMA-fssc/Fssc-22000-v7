#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análisis completo del Sheet de Residuos
Explora todas las hojas disponibles y sus datos
"""

import urllib.request
import json
import re
from datetime import datetime

SHEET_ID = "1OTwlLj5j6TBdhW9LzEHJTeJESgWl1ImU5Xwp5H-k-Lw"

# Todos los GIDs del sheet
ALL_GIDS = {
    '607268051': 'BB',
    '42168193': 'DF-',
    '874473957': 'Recepción y Almacenamiento de MPH',
    '1214310528': 'Pre- Limpieza y Clasificado de MPH',
    '696726390': 'SECADO DE MPHC',
    '1450121609': 'CALDERO',
    '1156661605': 'ALMACENAMIENTO DE MPSC',
    '1015357744': 'PRE- LIMPIEZA Y CLASIFICADO DE MPS',
    '1011531332': 'SELECCIONADO DE MPS',
    '1459334755': 'PELADO MECANICO',
    '1169156555': 'CLASI. ALM. PEL. X TIPO',
    '768818646': 'PRODUCTO TERMINADO A',
    '1677276552': 'PRODUCTO TERMINADO B',
    '508805946': 'Comedor',
    '9704097': 'OFICINA ADM.',
    '243724820': 'OF. DE PRODUCCIÓN Y CALIDAD',
    '1878373260': 'Vestidores',
    '889426842': 'Bañ os',
    '1680320017': 'Taller',
    '1426058749': 'ENFRIADO',
    '257742582': 'SELEC ALM PELADA CRUDA',
    '865903191': 'Otros 1',
    '468073467': 'Otros 2',
    '466792106': 'Otros 3',
}

def fetch_json_from_gid(sheet_id, gid):
    """Descarga JSON desde gviz"""
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?gid={gid}&tqx=out:json"
    
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            text = resp.read().decode('utf-8')
            if text.startswith(")]}'"):
                text = text[5:]
            return json.loads(text)
    except Exception as e:
        return None

def parse_gviz_table(data):
    """Extrae tabla completa de gviz"""
    try:
        table = data.get('table', {})
        
        # Encabezados
        cols = table.get('cols', [])
        headers = [col.get('label', f'Col{i}') for i, col in enumerate(cols)]
        
        # Filas
        rows = []
        for row in table.get('rows', []):
            cells = row.get('c', [])
            parsed_row = [cell.get('v') if cell else None for cell in cells]
            rows.append(parsed_row)
        
        return {
            'headers': headers,
            'rows': rows,
            'col_types': [col.get('type', 'string') for col in cols],
            'num_rows': len(rows)
        }
    except:
        return None

print("=" * 100)
print("[*] ANÁLISIS COMPLETO DE TODAS LAS HOJAS DE RESIDUOS")
print("=" * 100)
print()

sheet_summary = {}
total_kg_all = 0
data_types = {}

for gid, area_name in sorted(ALL_GIDS.items()):
    print(f"[*] {area_name:50s} (gid={gid:12s})...", end=" ", flush=True)
    
    data = fetch_json_from_gid(SHEET_ID, gid)
    if not data:
        print("[SIN ACCESO]")
        continue
    
    table = parse_gviz_table(data)
    if not table or table['num_rows'] == 0:
        print("[VACÍO]")
        continue
    
    # Análisis básico
    num_cols = len(table['headers'])
    num_rows = table['num_rows']
    
    # Extraer info
    sheet_summary[area_name] = {
        'gid': gid,
        'num_cols': num_cols,
        'num_rows': num_rows,
        'headers': table['headers'],
        'col_types': table['col_types'],
        'first_5_rows': table['rows'][:5] if table['rows'] else [],
        'sample_data': table['rows'][:3] if table['rows'] else []
    }
    
    # Detectar tipos de datos en columnas
    for i, (header, col_type) in enumerate(zip(table['headers'], table['col_types'])):
        if header not in data_types:
            data_types[header] = set()
        data_types[header].add(col_type)
    
    # Intentar sumar columnas numéricas
    try:
        for col_idx, col_type in enumerate(table['col_types']):
            if col_type == 'number':
                col_total = sum(row[col_idx] for row in table['rows'] if row[col_idx] is not None)
                if col_total > 0:
                    total_kg_all += col_total if col_total < 1000000 else 0  # evitar errores
    except:
        pass
    
    print(f"[OK] {num_rows:4d} registros × {num_cols} columnas")

print()
print("=" * 100)
print("[*] RESUMEN DE ESTRUCTURA")
print("=" * 100)
print()

print("📊 Hojas con datos (total:", len(sheet_summary), ")")
print()

for area_name, info in sorted(sheet_summary.items(), key=lambda x: x[1]['num_rows'], reverse=True):
    print(f"  {area_name:50s} {info['num_rows']:>5d} registros × {info['num_cols']} columnas")
    print(f"    ├─ Columnas: {', '.join(info['headers'][:5])}" + ("..." if len(info['headers']) > 5 else ""))
    if info['sample_data']:
        print(f"    └─ Datos (primeros): {info['sample_data'][0][:3]}")
    print()

print("=" * 100)
print("[*] TIPOS DE DATOS DETECTADOS")
print("=" * 100)
print()

for col_name, types in sorted(data_types.items()):
    print(f"  {col_name:40s} → {', '.join(types)}")

print()
print("=" * 100)
print(f"[✓] Análisis completado - {len(sheet_summary)} hojas con datos")
print("=" * 100)
