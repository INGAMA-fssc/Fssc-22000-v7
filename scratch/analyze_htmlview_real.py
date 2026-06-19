import re

html = open('scratch/test_htmlview.html', encoding='utf-8').read()

print("Buscando en htmlview...")

# Busquemos enlaces con gid=
links = re.findall(r'href=["\'][^"\']*gid=(\d+)[^"\']*["\'][^>]*>(.*?)</a>', html, re.IGNORECASE)
print(f"Enlaces con 'gid=': {len(links)}")
for l in links[:30]:
    print(f"  gid={l[0]} -> text: {l[1].strip()}")

# Busquemos elementos de menu de pestañas
# En htmlview los botones a menudo tienen la clase "sheet-button" o similar
sheet_button_matches = re.findall(r'<div[^>]*class=["\'][^"\']*sheet-button[^"\']*["\'][^>]*>(.*?)</div>', html, re.IGNORECASE | re.DOTALL)
print(f"Divs 'sheet-button': {len(sheet_button_matches)}")
for s in sheet_button_matches[:20]:
    print(f"  content: {s.strip()[:100]}")

# Busquemos cualquier tag de script que contenga la configuracion del menu de hojas
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
for i, s in enumerate(scripts):
    if 'sheet' in s.lower() or 'gid' in s.lower():
        print(f"  Script {i} (longitud {len(s)}): {s[:200]}...")
