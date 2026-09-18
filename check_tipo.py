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
    
    match14 = re.search(r'\"RC\.CC\.14\"[\s\S]*?tipoControl:\s*\"([^\"]+)\"', block)
    if match14:
        print('RC.CC.14 tipoControl:', match14.group(1))
    else:
        print('RC.CC.14 tipoControl not found')
