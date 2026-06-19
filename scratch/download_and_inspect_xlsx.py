import urllib.request
import os

sid = '1wuuJsYZuvBzWoozgNseSzcc44GlIRUqn'
url = f'https://docs.google.com/spreadsheets/d/{sid}/export?format=xlsx'

print("Descargando master spreadsheet en formato XLSX...")
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    os.makedirs('scratch', exist_ok=True)
    with open('scratch/master.xlsx', 'wb') as f:
        f.write(data)
    print("Descarga completa. Tamaño:", len(data), "bytes")
except Exception as e:
    print("ERROR descargando:", e)
