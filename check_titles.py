import codecs
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

idx = html.find('const RCCC_METADATA = {')
end_idx = html.find('let currentRCCC', idx)
block = html[idx:end_idx]

matches = re.findall(r'\"(RC\.[^\"]+)\"[\s\S]*?titulo:\s*\"([^\"]+)\"', block)
for code, title in matches:
    print(f'{code}: {title}')
