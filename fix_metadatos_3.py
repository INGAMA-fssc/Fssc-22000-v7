with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start = -1
end = -1
for i, l in enumerate(lines):
    if 'window.METADATOS_LOTES_PRODUCCION = window.METADATOS_LOTES_PRODUCCION || {' in l:
        start = i
        break

if start != -1:
    for i in range(start + 1, len(lines)):
        if 'const keys = Object.keys(window.METADATOS_LOTES_PRODUCCION' in lines[i]:
            end = i
            break

if start != -1 and end != -1:
    del lines[start:end]
    
    script_tag = '<script src="backend/src/core/memoria_calculos/metadatos_lotes_produccion.js?v=6"></script>\n'
    for i, l in enumerate(lines):
        if 'datos_generados_trazabilidad_lotes.js' in l:
            lines.insert(i + 1, script_tag)
            break
            
    with open('index.html', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print(f"REMOVED lines {start} to {end}")
else:
    print(f"NOT FOUND: start={start}, end={end}")
