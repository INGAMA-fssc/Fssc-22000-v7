import codecs
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')
with codecs.open('index.html', 'r', 'utf-8') as f: html = f.read()
idx = html.find('const RCCC_METADATA = {')
end_idx = html.find('let currentRCCC', idx)
block = html[idx:end_idx]
m = re.search(r'\"RC\.CC\.04\"[\s\S]*?\},', block)
if m: print(m.group(0))
