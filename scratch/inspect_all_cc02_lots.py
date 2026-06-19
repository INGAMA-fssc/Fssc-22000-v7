import urllib.request, urllib.parse, json, re
from concurrent.futures import ThreadPoolExecutor, as_completed

sid = '180CSHCjVKgng9xKAYFTthUfNr_qhNKeGuEXjIPF7tLU'

# Obtener pestañas
url = f'https://docs.google.com/spreadsheets/d/{sid}/htmlview'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=10) as r:
    html = r.read().decode('utf-8', errors='replace')
tabs = re.findall(r'items\.push\(\{name:\s*"([^"]+)"', html)
tabs = [t.replace('\\"', '"').replace('\\\\', '\\').strip() for t in tabs]

def fetch_lot_info(t):
    encoded_name = urllib.parse.quote(t)
    gurl = f"https://docs.google.com/spreadsheets/d/{sid}/gviz/tq?tqx=out:json&sheet={encoded_name}"
    req2 = urllib.request.Request(gurl, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req2, timeout=8) as resp:
            raw = resp.read().decode("utf-8")
        match = re.search(r"setResponse\((.*)\);?\s*$", raw)
        data = json.loads(match.group(1))
        rows = data['table']['rows']
        
        # Nº de Lote de Proveedor suele estar en fila 2 col 8 (index 1, 7)
        lote_val = None
        if len(rows) > 1:
            row2 = rows[1].get('c', [])
            if len(row2) > 7 and row2[7]:
                lote_val = row2[7].get('v')
            elif len(row2) > 6 and row2[6]:
                lote_val = row2[6].get('v')
                
        # Celda C7 (index 6, 2)
        c7_val = None
        if len(rows) > 6:
            row7 = rows[6].get('c', [])
            if len(row7) > 2 and row7[2]:
                c7_val = row7[2].get('v')
                
        return t, lote_val, c7_val
    except Exception as e:
        return t, f"ERROR: {e}", None

results = []
print("Fetching lot info for all tabs of RC.CC.02...")
with ThreadPoolExecutor(max_workers=25) as executor:
    futures = [executor.submit(fetch_lot_info, t) for t in tabs]
    for fut in as_completed(futures):
        results.append(fut.result())

# Ordenar por número de PLL
results.sort(key=lambda x: int(re.search(r'\d+', x[0]).group(0)) if re.search(r'\d+', x[0]) else 999)

for r in results[:25]:
    print(f"Tab {r[0]}: LoteProveedor={r[1]} | Celda C7={r[2]}")
