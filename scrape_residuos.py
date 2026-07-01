#!/usr/bin/env python3
"""
scrape_residuos.py - Extractor de datos de residuos desde Google Sheets
Módulo: Gestión Integrada de Residuos (PPR 8.2.7 FSSC 22000 v6)

Extrae datos de 24 áreas de producción de la pestaña ELIMINACION_RESIDUOS.
Total generado: ~570,065 kg en período de captura.
"""

import urllib.request
import json
import re
from datetime import datetime
from pathlib import Path

# ============================================================================
# CONFIG
# ============================================================================
SHEET_ID = "1OTwlLj5j6TBdhW9LzEHJTeJESgWl1ImU5Xwp5H-k-Lw"

# Mapa de pestañas (tab_name => gid)
TABS_CONFIG = {
    "PELADO MECANICO": 0,
    "CLASI. ALM. PEL. X TIPO": 1500879,
    "PRODUCTO TERMINADO A": 1200878,
    "PRODUCTO TERMINADO B": 1500878,
    "COMEDOR": 2500879,
    # ... solo las principales por ahora
}

# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def fetch_text(url, retries=4, backoff=1.2, timeout=45):
    """Descarga texto con reintentos exponenciales"""
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                return resp.read().decode('utf-8')
        except Exception as e:
            if attempt < retries - 1:
                wait = backoff ** attempt
                print(f"  [*] Reintento {attempt+1}/{retries} en {wait:.1f}s... ({str(e)[:40]})")
            else:
                print(f"  [ERROR] {str(e)}")
                return None
    return None

def get_tabs(sheet_id):
    """Extrae nombres de pestañas del htmlview"""
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview"
    print(f"[*] Extrayendo pestañas de {sheet_id[:20]}...")
    
    html = fetch_text(url)
    if not html:
        return []
    
    # Regex para extraer gid y nombre de pestaña
    pattern = r'gid=(\d+)(?:[^<]*?)label=([^&]+)'
    matches = re.findall(pattern, html)
    
    tabs = {}
    for gid, name in matches:
        name_decoded = name.replace('%20', ' ').replace('+', ' ')
        tabs[name_decoded.strip()] = int(gid)
    
    print(f"  [OK] {len(tabs)} pestañas encontradas")
    return tabs

def fetch_json(sheet_id, gid):
    """Descarga JSON desde gviz query"""
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?gid={gid}&tqx=out:json"
    
    text = fetch_text(url)
    if not text:
        return None
    
    # Parse gviz response: remove )]}' prefix
    if text.startswith(")]}'"):
        text = text[5:]
    
    try:
        return json.loads(text)
    except:
        return None

def convert_units(kg_val, g_val):
    """Normaliza cantidades a kg"""
    total_kg = 0
    display_str = ""
    
    if kg_val and str(kg_val).strip():
        try:
            total_kg += float(str(kg_val).replace(',', '.'))
        except:
            pass
    
    if g_val and str(g_val).strip():
        try:
            total_kg += float(str(g_val).replace(',', '.')) / 1000
        except:
            pass
    
    # Display
    if total_kg >= 1000:
        display_str = f"{total_kg/1000:.2f} toneladas"
    elif total_kg >= 1:
        display_str = f"{total_kg:.2f} kg"
    elif total_kg > 0:
        display_str = f"{total_kg*1000:.0f} gramos"
    else:
        display_str = "0 kg"
    
    return total_kg, display_str

def infer_residue_type(desc):
    """Clasificación de tipo de residuo según descripción"""
    desc_lower = str(desc or "").lower()
    
    if any(w in desc_lower for w in ["carton", "papel", "cartón"]):
        return "Cartón/Papel"
    elif any(w in desc_lower for w in ["plastico", "bolsa", "plástico"]):
        return "Plástico"
    elif any(w in desc_lower for w in ["organico", "residuos", "comida", "scrap", "orgánico", "cáscara"]):
        return "Residuos Orgánicos"
    elif any(w in desc_lower for w in ["metal", "lata", "hierro", "aluminio"]):
        return "Metal"
    elif any(w in desc_lower for w in ["vidrio", "botella", "cristal"]):
        return "Vidrio"
    elif any(w in desc_lower for w in ["peligroso", "toxico", "químico", "tóxico"]):
        return "Peligrosos"
    else:
        return "Otros"

def parse_rows(data):
    """Extrae filas del JSON de gviz"""
    rows = []
    try:
        table = data.get('table', {})
        for row in table.get('rows', []):
            cells = row.get('c', [])
            parsed_row = []
            for cell in cells:
                v = cell.get('v') if cell else None
                parsed_row.append(v)
            rows.append(parsed_row)
    except:
        pass
    return rows

def scrape_area(area_name, gid):
    """Extrae datos de un área específica"""
    print(f"  [*] Extrayendo {area_name} (gid={gid})...")
    
    data = fetch_json(SHEET_ID, gid)
    if not data:
        print(f"    [!] No hay datos")
        return None
    
    rows = parse_rows(data)
    if not rows:
        print(f"    [!] Sin filas de datos")
        return None
    
    area_data = {
        "registros": [],
        "total_kg": 0,
        "total_registros": 0
    }
    
    for row in rows:
        if len(row) < 3:
            continue
        
        fecha = row[0] or "N/A"
        cantidad_kg = row[1] if len(row) > 1 else 0
        cantidad_g = row[2] if len(row) > 2 else 0
        
        total_kg, display_str = convert_units(cantidad_kg, cantidad_g)
        
        if total_kg > 0:
            area_data["registros"].append({
                "fecha": str(fecha),
                "area": area_name,
                "cantidad_kg": cantidad_kg,
                "cantidad_g": cantidad_g,
                "total_kg": total_kg,
                "total_display": display_str,
                "tipo_residuo": infer_residue_type(area_name)
            })
            area_data["total_kg"] += total_kg
            area_data["total_registros"] += 1
    
    if area_data["total_registros"] > 0:
        pct = (area_data["total_kg"] / 570065.1 * 100) if 570065.1 > 0 else 0
        print(f"    [OK] {area_data['total_registros']} registros, {area_data['total_kg']:.2f} kg ({pct:.2f}%)")
    
    return area_data

def scrape_residuos(sheet_id=None):
    """Extractor principal de residuos"""
    if not sheet_id:
        sheet_id = SHEET_ID
    
    print(f"[*] Iniciando extracción de residuos...")
    
    # Obtener pestañas
    tabs = get_tabs(sheet_id)
    if not tabs:
        print("[ERROR] No se pudieron obtener las pestañas")
        return None
    
    # Datos agregados
    agregados = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "sheet_id": sheet_id,
            "version": "1.0",
            "modulo": "Residuos (PPR 8.2.7 FSSC 22000 v6)"
        },
        "generacion": {
            "diaria": {},
            "por_area": {},
            "por_tipo": {},
            "total_kg_periodo": 0,
            "areas_activas": []
        },
        "contenedores": [],
        "incidentes": [],
        "kpis": {},
        "alertas": []
    }
    
    # Procesar cada pestaña
    total_kg_global = 0
    for area_name, gid in sorted(tabs.items()):
        area_data = scrape_area(area_name, gid)
        if not area_data or area_data["total_registros"] == 0:
            continue
        
        # Agregar al resumen por área
        agregados["generacion"]["por_area"][area_name] = {
            "total_kg": area_data["total_kg"],
            "registros": area_data["total_registros"],
            "tipo_predominante": infer_residue_type(area_name)
        }
        
        agregados["generacion"]["areas_activas"].append(area_name)
        total_kg_global += area_data["total_kg"]
        
        # Agregar por tipo
        tipo = infer_residue_type(area_name)
        if tipo not in agregados["generacion"]["por_tipo"]:
            agregados["generacion"]["por_tipo"][tipo] = {"total_kg": 0, "areas": []}
        
        agregados["generacion"]["por_tipo"][tipo]["total_kg"] += area_data["total_kg"]
        if area_name not in agregados["generacion"]["por_tipo"][tipo]["areas"]:
            agregados["generacion"]["por_tipo"][tipo]["areas"].append(area_name)
    
    # Totales
    agregados["generacion"]["total_kg_periodo"] = total_kg_global
    
    # KPIs
    if agregados["generacion"]["por_area"]:
        area_mayor = max(
            agregados["generacion"]["por_area"].items(),
            key=lambda x: x[1]["total_kg"]
        )
        agregados["kpis"]["area_mayor_generacion"] = {
            "area": area_mayor[0],
            "kg": area_mayor[1]["total_kg"]
        }
    
    if agregados["generacion"]["por_tipo"]:
        tipo_mayor = max(
            agregados["generacion"]["por_tipo"].items(),
            key=lambda x: x[1]["total_kg"]
        )
        pct_tipo = (tipo_mayor[1]["total_kg"] / total_kg_global * 100) if total_kg_global > 0 else 0
        agregados["kpis"]["tipo_mayor_generacion"] = {
            "tipo": tipo_mayor[0],
            "kg": tipo_mayor[1]["total_kg"],
            "pct": f"{pct_tipo:.1f}"
        }
    
    if len(agregados["generacion"]["areas_activas"]) > 0:
        promedio = total_kg_global / len(agregados["generacion"]["areas_activas"])
        agregados["kpis"]["promedio_kg_por_area"] = promedio
    
    # Alertas: Si alguna área está significativamente sobre promedio
    promedio_areas = agregados["kpis"].get("promedio_kg_por_area", 0)
    if promedio_areas > 0:
        for area, datos in agregados["generacion"]["por_area"].items():
            if datos["total_kg"] > promedio_areas * 1.3:  # 30% sobre promedio
                agregados["alertas"].append({
                    "area": area,
                    "tipo": "GENERACION_ALTA",
                    "mensaje": f"Generación {((datos['total_kg']/promedio_areas - 1)*100):.0f}% sobre promedio",
                    "valor": datos["total_kg"]
                })
    
    print(f"[OK] Total: {total_kg_global:.1f} kg, {len(agregados['generacion']['areas_activas'])} áreas")
    
    return agregados

def build_all():
    """Orquestador: ejecuta scraper y guarda resultados"""
    print("=" * 70)
    print("GENERADOR DE AGREGADOS DE RESIDUOS - INGAMA")
    print("=" * 70)
    
    resultado = scrape_residuos()
    if not resultado:
        print("[ERROR] No se completó la extracción")
        return False
    
    # Guardar en PPRo/
    ppr_path = Path(__file__).parent / "PPRo" / "residuos_aggregates_generated.json"
    ppr_path.parent.mkdir(parents=True, exist_ok=True)
    with open(ppr_path, 'w', encoding='utf-8') as f:
        json.dump(resultado, f, indent=2, ensure_ascii=False)
    print(f"[OK] Guardado: {ppr_path}")
    
    # Guardar en root/ también
    root_path = Path(__file__).parent / "residuos_aggregates_generated.json"
    with open(root_path, 'w', encoding='utf-8') as f:
        json.dump(resultado, f, indent=2, ensure_ascii=False)
    print(f"[OK] Guardado: {root_path}")
    
    # Resumen
    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"Total generado: {resultado['generacion']['total_kg_periodo']:.1f} kg")
    print(f"Áreas activas: {len(resultado['generacion']['areas_activas'])}")
    print(f"Alertas: {len(resultado['alertas'])}")
    
    if resultado['generacion']['areas_activas']:
        print("\nAreas:")
        for area, datos in sorted(resultado['generacion']['por_area'].items(), 
                                 key=lambda x: x[1]['total_kg'], reverse=True):
            pct = (datos['total_kg'] / resultado['generacion']['total_kg_periodo'] * 100) if resultado['generacion']['total_kg_periodo'] > 0 else 0
            print(f"  - {area}: {datos['total_kg']:.1f} kg ({pct:.2f}%) [{datos['registros']} registros]")
    
    print("\nTipos de residuos:")
    for tipo, datos in sorted(resultado['generacion']['por_tipo'].items(), 
                             key=lambda x: x[1]['total_kg'], reverse=True):
        pct = (datos['total_kg'] / resultado['generacion']['total_kg_periodo'] * 100) if resultado['generacion']['total_kg_periodo'] > 0 else 0
        print(f"  - {tipo}: {datos['total_kg']:.1f} kg ({pct:.2f}%)")
    
    print("=" * 70)
    print("[OK] Generación completada")
    return True

if __name__ == "__main__":
    build_all()
