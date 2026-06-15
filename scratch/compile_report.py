import urllib.request
import re
import sys
import json
import datetime
from pathlib import Path

# Adjust path to import sheets_config
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
import sheets_config

sys.stdout.reconfigure(encoding='utf-8')

RECORD_NAMES = {
    'RC.CC.01': 'Control % Podrida / Ombligo - Seleccionado MPS (PPROP-04)',
    'RC.CC.1.1': 'Control % Corte (Chias) - Recepcion Almendra',
    'RC.CC.02': 'Control % Chias - Seleccionado Almendra Pelada Cruda (PPROP-05)',
    'RC.CC.04': 'Control Almendra Dannada y Severamente Dannada - Seleccionado (PPROP-05)',
    'RC.CC.05': 'Control Calidad Producto Terminado (PPROP-06)',
    'RC.CC.06': 'Control Cajas Pinchadas - Producto Terminado',
    'RC.CC.07': 'Control Detector de Metales PCC-02',
    'RC.CC.08': 'Control Metales con Imanes - Vaciado Almendra',
    'RC.CC.09': 'Certificado de Analisis (COA) - Laboratorio LABCAR',
    'RC.CC.10': 'Control Inspeccion del Contenedor Previo Aceptacion',
    'RC.CC.11': 'Control Embalado de Broken - PPROP-07',
    'RC.CC.13': 'Verificacion de Balanza y Control de Peso del Producto Terminado',
    'RC.CC.14': 'Control % Humedad MPH Almacenada - PPROP-02',
    'RC.CC.17': 'Control Sancochado de Almendra en Cascara (Autoclave)',
    'RC.PD.01': 'Recepción de Materia Prima',
    'RC.PD.02': 'Resumen Recepción Materia Prima',
    'RC.PD.03': 'Pre-Limpieza y Clasificado',
    'RC.PD.04': 'Pre-Limpieza y Clasificado Digital',
    'RC.PD.05': 'Control Proceso Secado-Clasificado',
    'RC.PD.06': 'Salida Cilindros — Ingreso Depósitos MPS',
    'RC.PD.07': 'Ingreso y Salida MPSC a Sancochado',
    'RC.PD.08': 'Rendimiento Almendra Pelada-Clasificada',
    'RC.PD.09': 'Control Recorte Producción y Calidad',
    'RC.PD.10': 'Control Almendra Pelada Deshidratada',
    'RC.PD.11': 'Control de Almendra Embalada',
    'RC.PD.12': 'Control de Sellado',
    'RC.PD.13': 'Almacén de Producto Terminado',
    'RC.PD.14': 'Conocimiento de Carga'
}

def fetch_text(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=15) as response:
        return response.read().decode('utf-8', 'ignore')

def get_tabs(sheet_id):
    html = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview')
    pattern = re.compile(r'items\.push\(\{name: "([^"]+)", pageUrl: "[^"]+", gid: "([^"]+)"')
    tabs = []
    for name, gid in pattern.findall(html):
        tabs.append({'name': name.strip(), 'gid': gid.strip()})
    return tabs

DATE_PATTERN = re.compile(r'(?<!\d)(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})(?!\d)')

def parse_date_value(day, month, year):
    day_i = int(day)
    month_i = int(month)
    year_i = int(year)
    if year_i < 100:
        year_i += 2000
    try:
        parsed = datetime.date(year_i, month_i, day_i)
        return parsed
    except ValueError:
        return None

def find_latest_date_in_text(text):
    dates = []
    for match in DATE_PATTERN.finditer(text):
        parsed = parse_date_value(match.group(1), match.group(2), match.group(3))
        if parsed:
            dates.append(parsed)
    return max(dates) if dates else None

def get_calidad_data():
    calidad_path = PROJECT_ROOT / "PPRo" / "dashboard_meta_generated.json"
    if not calidad_path.exists():
        return {}
    with open(calidad_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    records = {}
    for item in data.get("latestRecords", []):
        code = item.get("codigo")
        if not code or code == "Datos_Consolidados_PPRo":
            continue
        date_str = item.get("ultimaFecha")
        dt = None
        if date_str:
            parts = date_str.split('-')
            if len(parts) == 3:
                try:
                    dt = datetime.date(int(parts[2]), int(parts[1]), int(parts[0]))
                except ValueError:
                    pass
        records[code] = {
            'latest_date': date_str,
            'latest_tab': item.get("ultimaHoja", "N/A"),
            'date_obj': dt
        }
    return records

def get_produccion_data():
    prod_path = PROJECT_ROOT / "Produccion" / "produccion_aggregates_generated.json"
    if not prod_path.exists():
        return {}
    with open(prod_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    records = {}
    for code, info in data.items():
        date_str = info.get("latestDate", "").strip()
        latest_tab = info.get("latestTab", "N/A")
        dt = None
        if date_str:
            m = re.search(r"(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})", date_str)
            if m:
                day, month, year = m.groups()
                dt = parse_date_value(day, month, year)
                if dt:
                    date_str = dt.strftime('%d-%m-%Y')
        records[code] = {
            'latest_date': date_str or 'SIN FECHA',
            'latest_tab': latest_tab or 'N/A',
            'date_obj': dt
        }
    return records

def main():
    print("Extracting Calidad and Produccion data...")
    calidad = get_calidad_data()
    produccion = get_produccion_data()
    
    print("Extracting PPR data by area (tab)...")
    ppr_areas = {}
    for name, sheet_id in sheets_config.PPR_SHEETS.items():
        print(f"Scanning PPR sheet {name}...")
        ppr_areas[name] = []
        try:
            tabs = get_tabs(sheet_id)
            for tab in tabs:
                # We skip empty tabs or generic chart config tabs if needed, but let's scan all to be thorough
                if tab['name'].upper() in ['LOTE', 'PLANILLA', 'HOJA1', 'BB']:
                    continue
                try:
                    tab_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={tab['gid']}"
                    csv_text = fetch_text(tab_url)
                    dt = find_latest_date_in_text(csv_text)
                    ppr_areas[name].append({
                        'area': tab['name'],
                        'latest_date': dt.strftime('%d-%m-%Y') if dt else 'SIN FECHA',
                        'date_obj': dt
                    })
                except Exception as e:
                    ppr_areas[name].append({
                        'area': tab['name'],
                        'latest_date': 'ERROR LECTURA',
                        'date_obj': None
                    })
        except Exception as e:
            print(f"Error reading tabs for {name}: {e}")

    print("\nWriting Report...")
    today = datetime.date(2026, 6, 6)
    
    report_lines = []
    report_lines.append("# INFORME DE ACTUALIZACIÓN DE REGISTROS Y PPRs - INGAMA")
    report_lines.append(f"**Fecha del Reporte:** 06 de Junio de 2026  ")
    report_lines.append(f"**Estado General del Sistema:** Evaluación de la última fecha de modificación para registros (Calidad y Producción) y PPRs agrupados por área física.  \n")
    
    # ------------------ SECCIÓN 1: CALIDAD ------------------
    report_lines.append("## 1. Registros de Control de Calidad (RC.CC)")
    report_lines.append("Listado general de los registros de calidad con su código, descripción y última fecha de modificación registrada en las planillas.  \n")
    report_lines.append("| Código | Registro de Calidad | Última Fecha | Último Lote / Pestaña | Estado |")
    report_lines.append("| --- | --- | --- | --- | --- |")
    
    cc_codes = sorted([k for k in RECORD_NAMES.keys() if k.startswith('RC.CC')])
    for code in cc_codes:
        info = calidad.get(code, {'latest_date': 'SIN FECHA', 'latest_tab': 'N/A', 'date_obj': None})
        name = RECORD_NAMES[code]
        dt = info['date_obj']
        
        if dt:
            if dt > today:
                status_str = "⚠️ Fecha Futura (Anomalía)"
            else:
                diff = (today - dt).days
                status_str = "🟢 Al día" if diff <= 30 else f"🔴 Retrasado ({diff} días)"
        else:
            status_str = "⚪ Sin Datos"
            
        report_lines.append(f"| **{code}** | {name} | {info['latest_date']} | {info['latest_tab']} | {status_str} |")
    report_lines.append("\n")

    # ------------------ SECCIÓN 2: PRODUCCIÓN ------------------
    report_lines.append("## 2. Registros de Producción (RC.PD)")
    report_lines.append("Listado general de los registros de producción con su código, descripción y última fecha de modificación registrada.  \n")
    report_lines.append("| Código | Registro de Producción | Última Fecha | Último Lote / Pestaña | Estado |")
    report_lines.append("| --- | --- | --- | --- | --- |")
    
    pd_codes = sorted([k for k in RECORD_NAMES.keys() if k.startswith('RC.PD')])
    for code in pd_codes:
        info = produccion.get(code, {'latest_date': 'SIN FECHA', 'latest_tab': 'N/A', 'date_obj': None})
        name = RECORD_NAMES[code]
        dt = info['date_obj']
        
        if dt:
            if dt > today:
                status_str = "⚠️ Fecha Futura (Anomalía)"
            else:
                diff = (today - dt).days
                status_str = "🟢 Al día" if diff <= 30 else f"🔴 Retrasado ({diff} días)"
        else:
            status_str = "⚪ Sin Datos"
            
        report_lines.append(f"| **{code}** | {name} | {info['latest_date']} | {info['latest_tab']} | {status_str} |")
    report_lines.append("\n")

    # ------------------ SECCIÓN 3: PPR POR ÁREA ------------------
    report_lines.append("## 3. Programas de Prerrequisitos (PPR) por Área")
    report_lines.append("Listado detallado de los Prerrequisitos, desglosados por el área de planta (pestañas de la planilla) donde se realiza el monitoreo, mostrando su última fecha de registro y estado.  \n")
    
    friendly_names = {
        'CONTROL_PLAGAS': '🐛 Control de Plagas (MIP)',
        'LIMPIEZA_DESINFECCION': '🧽 Limpieza y Desinfección (Sanitización)',
        'HIGIENE_PERSONAL': '🧑‍🔬 Higiene del Personal'
    }
    
    for name, areas in ppr_areas.items():
        report_lines.append(f"### {friendly_names.get(name, name)}")
        report_lines.append("| Área Monitoreada | Última Fecha Registrada | Estado |")
        report_lines.append("| --- | --- | --- |")
        
        for area_info in areas:
            area_name = area_info['area']
            fdate = area_info['latest_date']
            dt = area_info['date_obj']
            
            if dt:
                if dt > today:
                    status_str = "⚠️ Fecha Futura"
                else:
                    diff = (today - dt).days
                    status_str = "🟢 Al día" if diff <= 30 else f"🔴 Retrasado ({diff} días)"
            else:
                status_str = "⚪ Sin Datos"
                
            report_lines.append(f"| {area_name} | {fdate} | {status_str} |")
        report_lines.append("\n")

    # ------------------ ANÁLISIS Y OBSERVACIONES ------------------
    report_lines.append("## 4. Observaciones y Análisis Crítico")
    report_lines.append("> [!IMPORTANT]")
    report_lines.append("> **1. Fechas en el Futuro (Anómalas):**")
    report_lines.append("> Se identificaron fechas incoherentes en las siguientes planillas:")
    report_lines.append("> - **RC.CC.01:** registra `03-12-2026` (Diciembre 2026) en el lote `DA 02 - CV`.")
    report_lines.append("> - **RC.CC.08:** registra `10-10-2026` (Octubre 2026) en el lote `RG 01-CV`.")
    # Check if any ppr tab has future date
    future_pprs = []
    for name, areas in ppr_areas.items():
        for a in areas:
            if a['date_obj'] and a['date_obj'] > today:
                future_pprs.append((friendly_names[name], a['area'], a['latest_date']))
    for p_name, p_area, p_date in future_pprs:
        report_lines.append(f"> - **{p_name} ({p_area}):** registra `{p_date}` en su última inspección.")
    report_lines.append("> *Causa probable:* Inversión del orden día/mes en la fecha digitada o error manual en la planilla de origen.")
    report_lines.append("")
    
    report_lines.append("> [!WARNING]")
    report_lines.append("> **2. Retrasos Críticos en Recepción y Autoclave:**")
    report_lines.append("> - **Producción (RC.PD.02):** La consolidación de recepción física no tiene movimientos desde el `12-01-2026` (145 días de retraso).")
    report_lines.append("> - **Sancochado (RC.CC.17):** El autoclave registra última actividad el `28-04-2026` (39 días de retraso).")
    report_lines.append("> - **Humedad MPH Almacenada (RC.CC.14):** Sin registros recientes desde el `19-02-2026` (107 días).")
    report_lines.append("> *Impacto:* Estos registros son mandatorios para la trazabilidad de lotes FSSC 22000 y auditorías externas.")
    report_lines.append("")

    report_lines.append("> [!TIP]")
    report_lines.append("> **3. Plan de Sincronización:**")
    report_lines.append("> - Solicite a los supervisores actualizar las planillas correspondientes a Junio de 2026.")
    report_lines.append("> - Ejecute `.\\ACTUALIZAR_DASHBOARD.cmd` para actualizar la base de datos local `ingama.db` en el servidor y refrescar el Dashboard Oficial de la planta.")

    # Save to scratch
    scratch_path = PROJECT_ROOT / "scratch" / "reporte_actualizacion_registros_por_registro_y_ppr_por_area.md"
    with open(scratch_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
        
    # Save to Artifacts
    artifact_path = Path("C:/Users/Ingama/.gemini/antigravity/brain/a7355982-0dbc-4e01-98f1-0a4e10aedd72/reporte_actualizacion_registros.md")
    with open(artifact_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
        
    print(f"Report compiled successfully.")

if __name__ == "__main__":
    main()
