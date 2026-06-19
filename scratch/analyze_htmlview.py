import re

html = open('scratch/test_sheet.html', encoding='utf-8').read()

print("Buscando elementos de pestañas...")

# 1. Busquemos etiquetas <a> con href que contengan "gid=" o "sheet"
links = re.findall(r'<a[^>]+href=["\'][^"\']*gid=(\d+)[^"\']*["\'][^>]*>(.*?)</a>', html, re.IGNORECASE)
print(f"Enlaces con 'gid=' encontrados: {len(links)}")
for l in links[:20]:
    print(f"  gid={l[0]} -> text: {l[1].strip()}")

# 2. Busquemos etiquetas <li class="sheet-tab"> o similar
li_matches = re.findall(r'<li[^>]*>(.*?)</li>', html, re.IGNORECASE | re.DOTALL)
print(f"Etiquetas <li> encontradas: {len(li_matches)}")
for li in li_matches[:20]:
    if 'gid=' in li or 'sheet' in li.lower():
        print(f"  li content: {li.strip()[:100]}")

# 3. Busquemos la palabra "sheet" o "tab" en las ID de elementos
ids = re.findall(r'id=["\']([^"\']*(?:sheet|tab)[^"\']*)["\']', html, re.IGNORECASE)
print(f"IDs con 'sheet' o 'tab': {ids[:20]}")

# 4. Busquemos clases CSS con "sheet" o "tab"
classes = re.findall(r'class=["\']([^"\']*(?:sheet|tab)[^"\']*)["\']', html, re.IGNORECASE)
print(f"Clases con 'sheet' o 'tab': {set(classes[:20])}")
