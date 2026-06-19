import re
import json

html = open('scratch/test_htmlview.html', encoding='utf-8').read()

match = re.search(r'_docs_flag_initialData\s*=\s*(\{.*?\});', html)
if match:
    data = json.loads(match.group(1))
    print("Claves de _docs_flag_initialData:", list(data.keys()))
    
    # Busquemos si hay alguna lista de hojas en la estructura
    # A veces está en data["sheetNames"] o similar. Imprimamos claves interesantes
    for k, v in data.items():
        if isinstance(v, list) and len(v) > 0:
            print(f"Clave {k} es lista con longitud {len(v)}: {str(v)[:150]}...")
        elif isinstance(v, dict):
            print(f"Clave {k} es dict con claves: {list(v.keys())}")
else:
    print("No se encontró _docs_flag_initialData en htmlview")
