import re
import json

html = open('scratch/test_sheet.html', encoding='utf-8').read()

print("Buscando patrones de metadatos...")

# Buscar bootstrapData o similares
bootstraps = re.findall(r'_bootstrapData\s*=\s*(\{.*?\});', html, re.DOTALL)
print("BootstrapData encontrados:", len(bootstraps))

# Si no, buscar cualquier cosa que parezca una lista de hojas
# Las hojas suelen estar en un array de objetos JSON que contienen campos como "sheetId", "title", "name", "id"
# Busquemos cadenas como '"name":' o '"title":' en el archivo
names = re.findall(r'"name"\s*:\s*"([^"]+)"', html)
print("Total 'name':", len(names))
print("Primeros 20 'name':", names[:20])

titles = re.findall(r'"title"\s*:\s*"([^"]+)"', html)
print("Total 'title':", len(titles))
print("Primeros 20 'title':", titles[:20])

# Busquemos si hay algun script que contenga la palabra "gid"
gids = re.findall(r'gid\s*:\s*(\d+)', html)
print("Total 'gids':", len(gids))

# Busquemos "sheetId"
sheet_ids = re.findall(r'"sheetId"\s*:\s*(\d+)', html)
print("Total 'sheetId':", len(sheet_ids))

# Busquemos si hay alguna lista de nombres de pestañas en la cadena global de configuración de gviz
# A veces viene en un formato como: {"id":..., "label":...}
# Busquemos cadenas de texto de longitud 2 a 30 que coincidan con nombres comunes de lotes
lote_pattern = re.findall(r'["\'](RG \d+-\w+|BSI \d+|DA \d+-\w+|AA \d+-\d+)["\']', html)
print("Lotes detectados como strings:", set(lote_pattern))
