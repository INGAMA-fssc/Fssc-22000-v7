with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'const keys = Object.keys(window.METADATOS_LOTES_PRODUCCION' in l:
        # Insert the missing function signature
        lines.insert(i, 'function getLoteInfo(tabName) {\n  if (!tabName) return null;\n  const clean = String(tabName).replace(/\\s+/g, \\'\\').toUpperCase();\n')
        break

with open('index.html', 'w', encoding='utf-8') as f:
    f.writelines(lines)
