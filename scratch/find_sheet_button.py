import re

html = open('scratch/test_sheet.html', encoding='utf-8').read()

print("Buscando divs con clases de sheets...")

# Buscar divs con class conteniendo docs-sheet-button
divs = re.findall(r'(<div[^>]*docs-sheet-button[^>]*>.*?</div>)', html, re.IGNORECASE | re.DOTALL)
print(f"Total divs docs-sheet-button: {len(divs)}")
for d in divs[:10]:
    print(f"  div: {d[:200]}")

# Busquemos también cualquier script que tenga una estructura grande y contenga lotes
# Imprimamos el script con mayor longitud en el archivo
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
print(f"Total scripts: {len(scripts)}")
for i, s in enumerate(sorted(scripts, key=len, reverse=True)[:5]):
    print(f"  Script {i} (longitud {len(s)}): {s[:300]} ... {s[-300:]}\n")
