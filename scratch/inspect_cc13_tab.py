import urllib.request, urllib.parse, json, re

sid = '1xCVOvIesYySTqYB9qbroVoJtCHhfgPd6Wo0xg5ceZq0'
url = f'https://docs.google.com/spreadsheets/d/{sid}/gviz/tq?tqx=out:json&sheet=PLL%201'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=10) as r:
        raw = r.read().decode('utf-8')
    m = re.search(r'setResponse\((.*)\);?\s*$', raw)
    data = json.loads(m.group(1))
    rows = [[(c.get('v') if c else None) for c in r.get('c', [])] for r in data['table']['rows']]
    for i, r in enumerate(rows[:15]):
        print(f"Row {i+1}:", r[:10])
except Exception as e:
    print("ERROR:", e)
