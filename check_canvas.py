import codecs
import re
with codecs.open('index.html', 'r', 'utf-8') as f: html = f.read()
match = re.search(r'function renderTendenciasRCCC\(\).*?\<canvas id=\"([^\"]+)\"', html, re.DOTALL)
if match: print(match.group(1))
