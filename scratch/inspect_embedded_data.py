import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
    html = f.read()
lines = html.splitlines()
for i, line in enumerate(lines):
    if 'window.AGGREGATES_BY_TAB_GENERATED = {' in line or 'window.AGGREGATES_BY_TAB_GENERATED = ' in line:
        if 'calData.aggregates' not in line and 'JSON' not in line:
            print(f'Line {i+1}: {line[:120]}... (len: {len(line)})')
    if 'window.DASHBOARD_META_GENERATED = ' in line:
        if 'calData.meta' not in line:
            print(f'Line {i+1}: {line[:120]}... (len: {len(line)})')
