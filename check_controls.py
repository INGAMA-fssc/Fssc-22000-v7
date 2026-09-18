import codecs
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

idx = html.find('const RCCC_METADATA = {')
end_idx = html.find('let currentRCCC', idx)
block = html[idx:end_idx]

m4 = re.search(r'\"RC\.CC\.04\"[\s\S]*?controles:\s*\{([\s\S]*?)\}', block)
if m4: 
    print('RC.CC.04 controles:')
    print(m4.group(1)[:500])

m5 = re.search(r'\"RC\.CC\.05\"[\s\S]*?controles:\s*\{([\s\S]*?)\}', block)
if m5: 
    print('\nRC.CC.05 controles:')
    print(m5.group(1)[:500])
