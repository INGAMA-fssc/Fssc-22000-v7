import codecs
import re
with codecs.open('index.html', 'r', 'utf-8') as f: html = f.read()
match = re.search(r'function renderTendenciasRCCC\(\)(.*?)function', html, re.DOTALL)
if match: 
    canvases = re.findall(r'\<canvas id=\"([^\"]+)\"', match.group(1))
    print("Canvases in renderTendenciasRCCC:", canvases)
