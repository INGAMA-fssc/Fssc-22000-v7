import codecs
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

idx = html.find('const registers = [')
if idx != -1:
    end_idx = html.find('];', idx)
    block = html[idx:end_idx]
    
    matches = re.findall(r'code:\s*"([^"]+)"[\s\S]*?name:\s*"([^"]+)"', block)
    for code, name in matches:
        print(f'{code}: {name}')
