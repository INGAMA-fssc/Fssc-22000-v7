import codecs
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

idx = html.find('const RCCC_METADATA = {')
if idx != -1:
    end_idx = html.find('let currentRCCC', idx)
    block = html[idx:end_idx]
    
    for match in re.finditer(r'\"(RC\.PD\.[^\"]+)\":\s*\{\s*titulo:\s*\"([^\"]+)\"', block):
        print(f'{match.group(1)}: {match.group(2)}')
