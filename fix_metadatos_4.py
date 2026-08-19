with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_idx = -1
for i, l in enumerate(lines):
    if 'window.METADATOS_LOTES_PRODUCCION = window.METADATOS_LOTES_PRODUCCION || {' in l:
        start_idx = i
        break

if start_idx != -1:
    brace_count = 0
    end_idx = -1
    for i in range(start_idx, len(lines)):
        brace_count += lines[i].count('{')
        brace_count -= lines[i].count('}')
        if brace_count == 0 and i > start_idx:
            end_idx = i
            break
            
    print(f"Start: {start_idx}, End: {end_idx}")
    print("Start line:", lines[start_idx].strip()[:50])
    print("End line:", lines[end_idx].strip())
    print("Line after end:", lines[end_idx+1].strip())
    
    if end_idx != -1:
        del lines[start_idx:end_idx+1]
        
        script_tag = '<script src="backend/src/core/memoria_calculos/metadatos_lotes_produccion.js?v=6"></script>\n'
        for i, l in enumerate(lines):
            if 'datos_generados_trazabilidad_lotes.js' in l:
                lines.insert(i + 1, script_tag)
                break
                
        with open('index.html', 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print("Successfully removed JSON and injected script tag!")
else:
    print("Start not found!")
