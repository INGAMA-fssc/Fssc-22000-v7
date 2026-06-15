import json

def regen_static():
    # Read the generated aggregates JSON
    with open('PPRo/aggregates_by_tab_generated.json', 'r', encoding='utf-8') as f:
        json_data = json.load(f)
    json_str = json.dumps(json_data, ensure_ascii=False)
    
    # Read the generated meta JSON
    with open('PPRo/dashboard_meta_generated.json', 'r', encoding='utf-8') as f:
        meta_data = json.load(f)
    meta_str = json.dumps(meta_data, ensure_ascii=False)
    
    # Read the main HTML dashboard file
    with open('INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
        html_lines = f.readlines()
        
    aggs_found = False
    meta_found = False
    new_lines = []
    
    for line in html_lines:
        if line.strip().startswith('window.AGGREGATES_BY_TAB_GENERATED = {') or line.strip().startswith('window.AGGREGATES_BY_TAB_GENERATED = {"'):
            new_lines.append(f'window.AGGREGATES_BY_TAB_GENERATED = {json_str};\n')
            aggs_found = True
            print("Successfully updated static window.AGGREGATES_BY_TAB_GENERATED!")
        elif line.strip().startswith('window.DASHBOARD_META_GENERATED = {') or line.strip().startswith('window.DASHBOARD_META_GENERATED = {"'):
            new_lines.append(f'window.DASHBOARD_META_GENERATED = {meta_str};\n')
            meta_found = True
            print("Successfully updated static window.DASHBOARD_META_GENERATED!")
        else:
            new_lines.append(line)
            
    if not aggs_found:
        print("WARNING: Could not find static window.AGGREGATES_BY_TAB_GENERATED in HTML!")
    if not meta_found:
        print("WARNING: Could not find static window.DASHBOARD_META_GENERATED in HTML!")
        
    # Write back the updated HTML dashboard file
    with open('INGAMA_Dashboar Oficial.html', 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print("Static injection completed.")

if __name__ == '__main__':
    regen_static()
