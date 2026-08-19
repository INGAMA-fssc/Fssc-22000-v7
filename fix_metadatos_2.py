with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

start_idx = content.find('window.METADATOS_LOTES_PRODUCCION = window.METADATOS_LOTES_PRODUCCION || {')
end_idx = content.find('const keys = Object.keys(window.METADATOS_LOTES_PRODUCCION);')

if start_idx != -1 and end_idx != -1:
    content = content[:start_idx] + content[end_idx:]
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("REMOVED!")
else:
    print(f"NOT FOUND! start={start_idx}, end={end_idx}")
