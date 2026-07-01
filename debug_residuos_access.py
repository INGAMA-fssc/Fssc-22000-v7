#!/usr/bin/env python3
"""Debug - Verificar acceso a Google Sheets de Residuos"""

import urllib.request
import re

SHEET_ID = "1OTwlLj5j6TBdhW9LzEHJTeJESgWl1ImU5Xwp5H-k-Lw"
URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/htmlview"

print("[*] Intentando acceder a:", URL)
print()

try:
    with urllib.request.urlopen(URL, timeout=10) as resp:
        html = resp.read().decode('utf-8')
        print(f"[OK] Descargado: {len(html)} caracteres")
        print()
        
        # Buscar referencias a pestañas
        print("[*] Buscando referencias gid=...")
        gid_refs = re.findall(r'gid=(\d+)', html)
        print(f"    Encontradas {len(gid_refs)} referencias")
        if gid_refs:
            print(f"    GIDs: {set(gid_refs)}")
        print()
        
        # Buscar label=
        print("[*] Buscando referencias label=...")
        label_refs = re.findall(r'label=([^&"<]+)', html)
        print(f"    Encontradas {len(label_refs)} referencias")
        if label_refs:
            print(f"    Labels (primeras 10): {label_refs[:10]}")
        print()
        
        # Buscar tab titles
        print("[*] Buscando <div>...</div> con títulos...")
        titles = re.findall(r'<div[^>]*>([A-Z][A-Za-z0-9\s\-áéíóúñ\.]*)</div>', html[:5000])
        print(f"    Encontrados {len(titles)} títulos")
        if titles:
            print(f"    (primeros 20): {titles[:20]}")
        print()
        
        # Patrón combinado gid=...label=
        print("[*] Buscando patrón combinado gid=\\d+...label=...")
        pattern = r'gid=(\d+)(?:[^<]*?)label=([^&]+)'
        matches = re.findall(pattern, html)
        print(f"    Encontradas {len(matches)} coincidencias")
        if matches:
            print(f"    Primeras 5:")
            for gid, label in matches[:5]:
                print(f"      gid={gid} label={label}")
        
except Exception as e:
    print(f"[ERROR] {e}")
    import traceback
    traceback.print_exc()
