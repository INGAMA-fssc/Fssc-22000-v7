import json, time, re, sys, os
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from configuracion_ids_google_sheets import PPR_SHEETS, RC_CC_SHEETS

def fetch_text(url):
    last_error = None
    for attempt in range(4):
        try:
            import urllib.request
            with urllib.request.urlopen(url, timeout=45) as r:
                return r.read().decode('utf-8', 'ignore')
        except Exception as e:
            last_error = e
            time.sleep(1.2 * (attempt + 1))
    raise last_error

def get_tabs(sheet_id):
    text = fetch_text(f'https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview?t={int(time.time())}')
    return re.findall(r'items\.push\(\{name: "([^"]+)", pageUrl: "([^"]+)", gid: "([^"]+)"', text)

def fetch_json(sheet_id, gid):
    url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?gid={gid}&tqx=out:json&t={int(time.time())}'
    data = fetch_text(url)
    m = re.search(r'google\.visualization\.Query\.setResponse\((.+)\);?\s*$', data, re.DOTALL)
    if m:
        return json.loads(m.group(1))
    return None

def safe_val(c):
    if c is None: return None
    v = c.get('v')
    return v

def safe_str(c):
    v = safe_val(c)
    if v is None: return ''
    return str(v).strip()

def parse_date(v):
    if v is None: return None
    s = str(v)
    m = re.match(r'Date\((\d+),(\d+),(\d+)\)', s)
    if m:
        return f'{m.group(1)}-{int(m.group(2))+1:02d}-{int(m.group(3)):02d}'
    return s

# ──────────────────────────────────────────────
# 1. CONTROL DE PLAGAS
# ──────────────────────────────────────────────
def scrape_control_plagas(sheet_id):
    result = {
        'roedores': {'total_trampas': 0, 'areas': {}, 'ultima_inspeccion': None},
        'insectos': {'total_trampas': 0, 'areas': {}, 'ultima_inspeccion': None},
        'aves': {'total_trampas': 0, 'areas': {}, 'ultima_inspeccion': None},
        'dashboard_roedores': {},
        'dashboard_insectos': {},
        'dashboard_aves': {},
    }
    
    tabs = get_tabs(sheet_id)
    tab_map = {t[0].strip(): t[2] for t in tabs}
    
    # RC.Roedores 2024
    if 'RC.Roedores 2024' in tab_map:
        data = fetch_json(sheet_id, tab_map['RC.Roedores 2024'])
        if data:
            rows = data.get('table', {}).get('rows', [])
            areas = defaultdict(lambda: {'trampas': set(), 'actividad': []})
            for row in rows:
                cells = row.get('c', [])
                if len(cells) >= 5:
                    area_nombre = safe_str(cells[1])
                    no_trampa = safe_val(cells[2])
                    fecha = parse_date(safe_val(cells[3]))
                    actividad = safe_str(cells[4])
                    if area_nombre:
                        areas[area_nombre]['trampas'].add(no_trampa)
                        areas[area_nombre]['actividad'].append({'fecha': fecha, 'actividad': actividad})
            result['roedores']['areas'] = {k: {'trampas': len(v['trampas']), 'registros': len(v['actividad'])} for k, v in areas.items()}
            result['roedores']['total_trampas'] = sum(a['trampas'] for a in result['roedores']['areas'].values())
    
    # RC.Insectos
    if 'RC.Insectos' in tab_map:
        data = fetch_json(sheet_id, tab_map['RC.Insectos'])
        if data:
            rows = data.get('table', {}).get('rows', [])
            areas = defaultdict(lambda: {'trampas': set(), 'niveles': []})
            for row in rows:
                cells = row.get('c', [])
                if len(cells) >= 5:
                    area_nombre = safe_str(cells[1])
                    no_trampa = safe_val(cells[2])
                    nivel = safe_str(cells[4])
                    if area_nombre:
                        areas[area_nombre]['trampas'].add(no_trampa)
                        areas[area_nombre]['niveles'].append(nivel)
            result['insectos']['areas'] = {k: {'trampas': len(v['trampas']), 'nivel': v['niveles'][-1] if v['niveles'] else ''} for k, v in areas.items()}
            result['insectos']['total_trampas'] = sum(a['trampas'] for a in result['insectos']['areas'].values())
    
    # RC.Aves
    if 'RC.Aves' in tab_map:
        data = fetch_json(sheet_id, tab_map['RC.Aves'])
        if data:
            rows = data.get('table', {}).get('rows', [])
            areas = defaultdict(lambda: {'trampas': set(), 'niveles': []})
            for row in rows:
                cells = row.get('c', [])
                if len(cells) >= 5:
                    area_nombre = safe_str(cells[1])
                    no_trampa = safe_val(cells[2])
                    nivel = safe_str(cells[4])
                    if area_nombre:
                        areas[area_nombre]['trampas'].add(no_trampa)
                        areas[area_nombre]['niveles'].append(nivel)
            result['aves']['areas'] = {k: {'trampas': len(v['trampas']), 'nivel': v['niveles'][-1] if v['niveles'] else ''} for k, v in areas.items()}
            result['aves']['total_trampas'] = sum(a['trampas'] for a in result['aves']['areas'].values())
    
    # Dashboard summaries
    for dash_key, tab_name in [('dashboard_roedores', 'Dashboark Roedores'), ('dashboard_insectos', 'Dashboark Insectos'), ('dashboard_aves', 'Dashboark Aves')]:
        if tab_name in tab_map:
            data = fetch_json(sheet_id, tab_map[tab_name])
            if data:
                rows = data.get('table', {}).get('rows', [])
                for row in rows:
                    cells = row.get('c', [])
                    vals = [safe_str(c) for c in cells if c is not None]
                    if vals:
                        result[dash_key][vals[0]] = [v for v in vals[1:] if v]
    
    return result

# ──────────────────────────────────────────────
# 2. LIMPIEZA Y DESINFECCION
# ──────────────────────────────────────────────
def scrape_limpieza_desinfeccion(sheet_id):
    result = {
        'areas': {},
        'total_areas': 0,
        'cumplimiento_general': None,
    }
    
    tabs = get_tabs(sheet_id)
    areas_proceso = [t for t in tabs if t[0].strip() not in ('', 'INDICE', 'INDICE (2)')]
    
    total_cumplimiento = 0
    areas_con_datos = 0
    
    for tab_name, _, gid in areas_proceso:
        clean_name = tab_name.strip()
        data = fetch_json(sheet_id, gid)
        if not data:
            continue
        rows = data.get('table', {}).get('rows', [])
        
        # Count total items and checkmarked items
        total_items = 0
        cumplen = 0
        
        for row in rows:
            cells = row.get('c', [])
            for c in cells:
                v = safe_str(c)
                # Check for check marks or OK indicators
                if v in ('✓', '√', 'P', 'C', 'SI', 'OK', 'X'):
                    cumplen += 1
                    total_items += 1
                elif v and v not in ('', '-', 'N/A', 'NA'):
                    total_items += 1
        
        if total_items > 0:
            pct = round(cumplen / total_items * 100, 1)
        else:
            pct = None
        
        result['areas'][clean_name] = {
            'total_items': total_items,
            'cumplen': cumplen,
            'cumplimiento': pct,
        }
        
        if pct is not None:
            total_cumplimiento += pct
            areas_con_datos += 1
    
    result['total_areas'] = len(result['areas'])
    if areas_con_datos > 0:
        result['cumplimiento_general'] = round(total_cumplimiento / areas_con_datos, 1)
    
    return result

# ──────────────────────────────────────────────
# 3. HIGIENE PERSONAL / BPM
# ──────────────────────────────────────────────
def scrape_higiene_personal(sheet_id):
    result = {
        'areas': {},
        'total_areas': 0,
        'cumplimiento_general': None,
    }
    
    tabs = get_tabs(sheet_id)
    total_cumplimiento = 0
    areas_con_datos = 0
    
    for tab_name, _, gid in tabs:
        clean_name = tab_name.strip()
        data = fetch_json(sheet_id, gid)
        if not data:
            continue
        rows = data.get('table', {}).get('rows', [])
        
        total_items = 0
        cumplen = 0
        
        for row in rows:
            cells = row.get('c', [])
            for c in cells:
                v = safe_str(c)
                if v in ('✓', '√', 'P', 'C', 'SI', 'OK', 'X', '1'):
                    cumplen += 1
                    total_items += 1
                elif v and v not in ('', '-', 'N/A', 'NA', '0'):
                    total_items += 1
        
        if total_items > 0:
            pct = round(cumplen / total_items * 100, 1)
        else:
            pct = None
        
        result['areas'][clean_name] = {
            'total_items': total_items,
            'cumplen': cumplen,
            'cumplimiento': pct,
        }
        
        if pct is not None:
            total_cumplimiento += pct
            areas_con_datos += 1
    
    result['total_areas'] = len(result['areas'])
    if areas_con_datos > 0:
        result['cumplimiento_general'] = round(total_cumplimiento / areas_con_datos, 1)
    
    return result

# ──────────────────────────────────────────────
# BUILD ALL
# ──────────────────────────────────────────────
def build_all():
    print('[PPR] Scrapeando CONTROL_PLAGAS...')
    control_plagas = scrape_control_plagas(PPR_SHEETS['CONTROL_PLAGAS'])
    print(f'  Roedores: {control_plagas["roedores"]["total_trampas"]} trampas, {len(control_plagas["roedores"]["areas"])} areas')
    print(f'  Insectos: {control_plagas["insectos"]["total_trampas"]} trampas, {len(control_plagas["insectos"]["areas"])} areas')
    print(f'  Aves: {control_plagas["aves"]["total_trampas"]} trampas, {len(control_plagas["aves"]["areas"])} areas')
    
    print('[PPR] Scrapeando LIMPIEZA_DESINFECCION...')
    limpieza = scrape_limpieza_desinfeccion(PPR_SHEETS['LIMPIEZA_DESINFECCION'])
    print(f'  {limpieza["total_areas"]} areas, cumplimiento general: {limpieza["cumplimiento_general"]}%')
    
    print('[PPR] Scrapeando HIGIENE_PERSONAL...')
    higiene = scrape_higiene_personal(PPR_SHEETS['HIGIENE_PERSONAL'])
    print(f'  {higiene["total_areas"]} areas, cumplimiento general: {higiene["cumplimiento_general"]}%')
    
    # Build analytics in the format the dashboard expects (PPR_ANALYTICS-like)
    analytics = [
        {
            'id': 'limp', 'n': 'Limpieza (Sanitizacion)', 'cl': '8.2.4 i)',
            'cumplimiento': limpieza['cumplimiento_general'],
            'areas': limpieza['areas'],
            'total_areas': limpieza['total_areas'],
        },
        {
            'id': 'plag', 'n': 'Control de Plagas', 'cl': '8.2.4 d)',
            'roedores': {
                'total_trampas': control_plagas['roedores']['total_trampas'],
                'areas': len(control_plagas['roedores']['areas']),
            },
            'insectos': {
                'total_trampas': control_plagas['insectos']['total_trampas'],
                'areas': len(control_plagas['insectos']['areas']),
            },
            'aves': {
                'total_trampas': control_plagas['aves']['total_trampas'],
                'areas': len(control_plagas['aves']['areas']),
            },
        },
        {
            'id': 'hig', 'n': 'Higiene Personal', 'cl': '8.2.4 j)',
            'cumplimiento': higiene['cumplimiento_general'],
            'areas': higiene['areas'],
            'total_areas': higiene['total_areas'],
        },
    ]
    
    return {
        'analytics': analytics,
        'control_plagas': control_plagas,
        'limpieza': limpieza,
        'higiene': higiene,
        'last_updated': datetime.now().isoformat(),
    }


def write_files(data):
    out_dir = Path(__file__).parent
    
    aggregate_json = json.dumps(data, ensure_ascii=False, indent=2)
    (out_dir / 'ppr_aggregates_generated.json').write_text(aggregate_json, encoding='utf-8')
    
    js_content = 'window.PPR_AGGREGATES = ' + aggregate_json + ';\n'
    (out_dir / 'ppr_aggregates_generated.js').write_text(js_content, encoding='utf-8')
    
    print(f'[PPR] Archivos generados en {out_dir}')
    print(f'  ppr_aggregates_generated.json ({len(aggregate_json):,} bytes)')
    print(f'  ppr_aggregates_generated.js ({len(js_content):,} bytes)')


def build_dashboard_files():
    data = build_all()
    write_files(data)
    return data


if __name__ == '__main__':
    data = build_dashboard_files()
    print(f'\n[PPR] Done. Last updated: {data["last_updated"]}')
