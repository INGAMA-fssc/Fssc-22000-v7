import json
import os

def regen_static():
    root = os.path.dirname(os.path.abspath(__file__))
    
    # Paths
    json_path = os.path.join(root, 'PPRo', 'aggregates_by_tab_generated.json')
    meta_path = os.path.join(root, 'PPRo', 'dashboard_meta_generated.json')
    
    html_files = ['INGAMA_Dashboar Oficial.html', 'index.html']
    
    print(f"[REGEN_STATIC] Leyendo agregados desde {json_path}...")
    with open(json_path, 'r', encoding='utf-8') as f:
        json_data = json.load(f)
    json_str = json.dumps(json_data, ensure_ascii=False)
    
    print(f"[REGEN_STATIC] Leyendo metadatos desde {meta_path}...")
    with open(meta_path, 'r', encoding='utf-8') as f:
        meta_data = json.load(f)
    meta_str = json.dumps(meta_data, ensure_ascii=False)
    
    # Read Trazabilidad data if present
    traz_path = os.path.join(root, 'Produccion', 'trazabilidad_lote_generated.json')
    traz_str = "{}"
    if os.path.exists(traz_path):
        print(f"[REGEN_STATIC] Leyendo trazabilidad desde {traz_path}...")
        with open(traz_path, 'r', encoding='utf-8') as f:
            traz_data = json.load(f)
        traz_str = json.dumps(traz_data, ensure_ascii=False)

    for filename in html_files:
        html_path = os.path.join(root, filename)
        if not os.path.exists(html_path):
            print(f"[REGEN_STATIC] Saltando {filename} (no existe).")
            continue
            
        print(f"[REGEN_STATIC] Procesando dashboard HTML: {html_path}...")
        with open(html_path, 'r', encoding='utf-8') as f:
            html_lines = f.readlines()
            
        aggs_found = False
        meta_found = False
        traz_found = False
        new_lines = []
        
        for line in html_lines:
            if line.strip().startswith('window.AGGREGATES_BY_TAB_GENERATED = {') or line.strip().startswith('window.AGGREGATES_BY_TAB_GENERATED = {"'):
                new_lines.append(f'window.AGGREGATES_BY_TAB_GENERATED = {json_str};\n')
                aggs_found = True
            elif line.strip().startswith('window.DASHBOARD_META_GENERATED = {') or line.strip().startswith('window.DASHBOARD_META_GENERATED = {"'):
                new_lines.append(f'window.DASHBOARD_META_GENERATED = {meta_str};\n')
                meta_found = True
            elif line.strip().startswith('window.TRAZABILIDAD_DATA = {') or line.strip().startswith('window.TRAZABILIDAD_DATA = {"'):
                new_lines.append(f'window.TRAZABILIDAD_DATA = {traz_str};\n')
                traz_found = True
            else:
                new_lines.append(line)
                
        if aggs_found:
            print(f"  [OK] window.AGGREGATES_BY_TAB_GENERATED actualizado en {filename}.")
        else:
            print(f"  [WARN] No se encontró la variable window.AGGREGATES_BY_TAB_GENERATED en {filename}.")
            
        if meta_found:
            print(f"  [OK] window.DASHBOARD_META_GENERATED actualizado en {filename}.")
        else:
            print(f"  [WARN] No se encontró la variable window.DASHBOARD_META_GENERATED en {filename}.")
            
        if traz_found:
            print(f"  [OK] window.TRAZABILIDAD_DATA actualizado en {filename}.")
            
        # Escribir de vuelta el archivo HTML actualizado
        with open(html_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
            
    print("[REGEN_STATIC] Inyección en HTML completada con éxito.")

if __name__ == '__main__':
    regen_static()
