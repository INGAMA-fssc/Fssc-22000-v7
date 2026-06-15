import json
import os

def regen_static():
    root = os.path.dirname(os.path.abspath(__file__))
    
    # Paths
    json_path = os.path.join(root, 'PPRo', 'aggregates_by_tab_generated.json')
    meta_path = os.path.join(root, 'PPRo', 'dashboard_meta_generated.json')
    html_path = os.path.join(root, 'INGAMA_Dashboar Oficial.html')
    
    print(f"[REGEN_STATIC] Leyendo agregados desde {json_path}...")
    with open(json_path, 'r', encoding='utf-8') as f:
        json_data = json.load(f)
    json_str = json.dumps(json_data, ensure_ascii=False)
    
    print(f"[REGEN_STATIC] Leyendo metadatos desde {meta_path}...")
    with open(meta_path, 'r', encoding='utf-8') as f:
        meta_data = json.load(f)
    meta_str = json.dumps(meta_data, ensure_ascii=False)
    
    print(f"[REGEN_STATIC] Leyendo dashboard HTML {html_path}...")
    with open(html_path, 'r', encoding='utf-8') as f:
        html_lines = f.readlines()
        
    aggs_found = False
    meta_found = False
    new_lines = []
    
    for line in html_lines:
        if line.strip().startswith('window.AGGREGATES_BY_TAB_GENERATED = {') or line.strip().startswith('window.AGGREGATES_BY_TAB_GENERATED = {"'):
            new_lines.append(f'window.AGGREGATES_BY_TAB_GENERATED = {json_str};\n')
            aggs_found = True
            print("  [OK] window.AGGREGATES_BY_TAB_GENERATED actualizado en HTML.")
        elif line.strip().startswith('window.DASHBOARD_META_GENERATED = {') or line.strip().startswith('window.DASHBOARD_META_GENERATED = {"'):
            new_lines.append(f'window.DASHBOARD_META_GENERATED = {meta_str};\n')
            meta_found = True
            print("  [OK] window.DASHBOARD_META_GENERATED actualizado en HTML.")
        else:
            new_lines.append(line)
            
    if not aggs_found:
        print("  [WARN] No se encontró la variable window.AGGREGATES_BY_TAB_GENERATED en el HTML.")
    if not meta_found:
        print("  [WARN] No se encontró la variable window.DASHBOARD_META_GENERATED en el HTML.")
        
    # Write back the updated HTML dashboard file
    with open(html_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print("[REGEN_STATIC] Inyección en HTML completada con éxito.")

if __name__ == '__main__':
    regen_static()
