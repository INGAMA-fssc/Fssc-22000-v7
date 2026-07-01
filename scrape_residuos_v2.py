#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scrape_residuos.py (v2) - Extractor de datos de residuos desde Google Sheets
Módulo: Gestión Integrada de Residuos (PPR 8.2.7 FSSC 22000 v6)

Extrae datos de 24 áreas de producción de la hoja ELIMINACION_RESIDUOS.
"""

import urllib.request
import json
import re
from datetime import datetime
from pathlib import Path
import sys
import time

# CONFIG
SHEET_ID = "1OTwlLj5j6TBdhW9LzEHJTeJESgWl1ImU5Xwp5H-k-Lw"

# Mapeo manual de GID a nombre de área
TABS_MAPPING = {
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
    '1426058749': 'Almacén Materia Prima',
    '465792106': 'Otros 1',
    '468073467': 'Otros 2',
}

print("=" * 80)
print("[*] GENERADOR DE AGREGADOS DE RESIDUOS - INGAMA")
print("[*] Módulo: PPR 8.2.7 FSSC 22000 v6")
print("=" * 80)
print()

def fetch_json_from_gid(sheet_id, gid, retries=3):
    """Descarga JSON desde gviz para un GID específico"""
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?gid={gid}&tqx=out:json"
    
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=15) as resp:
                text = resp.read().decode('utf-8')
                
                # Remover prefijo )]}' que añade Google
                if text.startswith(")]}'"):
                    text = text[5:]
                
                data = json.loads(text)
                return data
        except Exception as e:
            if attempt < retries - 1:
                print(f"    [*] Reintento {attempt+1}/{retries}...")
                time.sleep(1)
            else:
                print(f"    [ERROR] No se pudo acceder: {str(e)[:50]}")
                return None
    
    return None

def parse_gviz_rows(data):
    """Extrae filas de datos desde respuesta Google Visualization"""
    rows = []
    try:
        if 'table' in data:
            for row in data['table'].get('rows', []):
                cells = row.get('c', [])
                parsed_row = []
                for cell in cells:
                    value = cell.get('v') if cell else None
                    parsed_row.append(value)
                rows.append(parsed_row)
    except:
        pass
    return rows

def scrape_area(area_name, gid):
    """Extrae datos de un área específica"""
    sys.stdout.write(f"  [*] {area_name:45s} (gid={gid:12s}) ... ")
    sys.stdout.flush()
    
    data = fetch_json_from_gid(SHEET_ID, gid)
    if not data:
        print("[ERROR]")
        return None
    
    rows = parse_gviz_rows(data)
    if not rows:
        print("[SIN DATOS]")
        return None
    
    total_kg = 0
    registros = 0
    
    # Procesar filas
    for row in rows:
        if len(row) < 2:
            continue
        
        try:
            # Columna 1: cantidad en kg
            # Columna 2: cantidad en gramos (si existe)
            kg_val = row[0]
            g_val = row[1] if len(row) > 1 else 0
            
            kg_num = 0
            if kg_val and str(kg_val).strip():
                try:
                    kg_num += float(str(kg_val).replace(',', '.'))
                except:
                    pass
            
            if g_val and str(g_val).strip():
                try:
                    kg_num += float(str(g_val).replace(',', '.')) / 1000.0
                except:
                    pass
            
            if kg_num > 0:
                total_kg += kg_num
                registros += 1
        except:
            continue
    
    if registros > 0:
        pct = (total_kg / 570065.1 * 100) if 570065.1 > 0 else 0
        print(f"[OK] {registros:3d} reg | {total_kg:10,.1f} kg | {pct:5.2f}%")
        return {
            'area': area_name,
            'total_kg': total_kg,
            'registros': registros,
            'gid': gid
        }
    else:
        print("[VACÍO]")
        return None

# ============================================================================
# EJECUCIÓN
# ============================================================================

print(f"[*] Sheet ID: {SHEET_ID}")
print(f"[*] Número de áreas: {len(TABS_MAPPING)}")
print()
print("[*] Extrayendo datos de áreas...")
print()

resultados = []
total_global = 0

for gid, area_name in sorted(TABS_MAPPING.items()):
    result = scrape_area(area_name, gid)
    if result:
        resultados.append(result)
        total_global += result['total_kg']

print()
print("=" * 80)
print("[RESUMEN]")
print("=" * 80)
print(f"Total generado: {total_global:,.1f} kg")
print(f"Áreas con datos: {len(resultados)}")
print(f"Registros totales: {sum(r['registros'] for r in resultados)}")
print()

if resultados:
    print("Top 5 áreas por generación:")
    for i, result in enumerate(sorted(resultados, key=lambda x: x['total_kg'], reverse=True)[:5], 1):
        pct = (result['total_kg'] / total_global * 100) if total_global > 0 else 0
        print(f"  {i}. {result['area']:40s} {result['total_kg']:10,.1f} kg ({pct:5.2f}%) [{result['registros']} registros]")

print()
print("=" * 80)
print("[✓] Análisis completado")
print("=" * 80)
