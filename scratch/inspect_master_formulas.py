import urllib.request, urllib.parse, json, re
from concurrent.futures import ThreadPoolExecutor, as_completed

sid = '1wuuJsYZuvBzWoozgNseSzcc44GlIRUqn'

# Obtener pestañas
url = f'https://docs.google.com/spreadsheets/d/{sid}/htmlview'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=10) as r:
        html = r.read().decode('utf-8', errors='replace')
    tabs = re.findall(r'items\.push\(\{name:\s*"([^"]+)"', html)
    tabs = [t.replace('\\"', '"').replace('\\\\', '\\').strip() for t in tabs]
    print("Pestañas del Master:", tabs)
except Exception as e:
    print("ERROR al obtener pestañas:", e)
    tabs = []

# Filtrar informes
report_tabs = [t for t in tabs if "RC.TR" in t]
print("Pestañas de informe a inspeccionar:", report_tabs)

def fetch_sheet_data(t):
    encoded_name = urllib.parse.quote(t)
    gurl = f"https://docs.google.com/spreadsheets/d/{sid}/gviz/tq?tqx=out:json&sheet={encoded_name}"
    req2 = urllib.request.Request(gurl, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req2, timeout=8) as resp:
            raw = resp.read().decode("utf-8")
        match = re.search(r"setResponse\((.*)\);?\s*$", raw)
        data = json.loads(match.group(1))
        rows = data['table']['rows']
        
        row_vals = []
        for r in rows:
            cells = r.get('c', [])
            row_vals.append([c.get('v') if c else None for c in cells])
        return t, row_vals
    except Exception as e:
        return t, f"ERROR: {e}"

results = {}
with ThreadPoolExecutor(max_workers=5) as executor:
    futures = [executor.submit(fetch_sheet_data, t) for t in report_tabs]
    for fut in as_completed(futures):
        t, data = fut.result()
        results[t] = data

for t in report_tabs:
    data = results.get(t)
    if isinstance(data, str):
        print(f"\nError en {t}: {data}")
    else:
        print(f"\n=== {t} === (Filas: {len(data)})")
        # Mostrar las primeras 10 filas
        for idx, r in enumerate(data[:15]):
            print(f"  Fila {idx+1}: {r[:8]}")
