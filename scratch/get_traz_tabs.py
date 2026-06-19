import urllib.request
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

sheet_id = "1l3hsYsWK8SH1oPDk0hmjgTu5V3HoRTv6WpCAZriW4Xg"
url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview"

req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=15) as response:
        html = response.read().decode('utf-8', 'ignore')
    
    # Try finding items.push({name: "TABNAME", pageUrl: ...})
    pattern = re.compile(r'items\.push\(\{name: "([^"]+)", pageUrl: "[^"]+", gid: "([^"]+)"')
    tabs = pattern.findall(html)
    
    if not tabs:
        # Try finding name in JSON blobs
        pattern = re.compile(r'"name":"([^"]+)"')
        tabs_raw = pattern.findall(html)
        tabs = [(t, "") for t in tabs_raw]
        
    print(f"Tabs found in Sistema Trazabilidad 2026 ({len(tabs)}):")
    seen = set()
    for t_name, gid in tabs:
        t_clean = t_name.strip()
        # Filter out JS noise
        noise = {'undefined', 'null', 'true', 'false', 'object', 'string', 'number', 'sheet'}
        if t_clean and t_clean not in seen and len(t_clean) < 50 and t_clean.lower() not in noise and '\\' not in t_clean:
            seen.add(t_clean)
            print(f" - {t_clean} (gid: {gid})")
            
except Exception as e:
    print("Error fetching tabs:", e)
