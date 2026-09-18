import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace font-size:10px -> font-size:8px for text-heavy result cells
content = content.replace('font-size:10px;">Se encuentra dentro de los limites', 'font-size:8px;">Se encuentra dentro de los limites')
content = content.replace('font-size:10px;">Todos los parametros de control', 'font-size:8px;">Todos los parametros de control')

# Use a non-raw string or decode for unicode character
replacement = 'font-size:8px;">Todos los par\u00E1metros'
content = re.sub(r'font-size:10px;">Todos los par[^m]+metros', replacement, content)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done changing font-size to 8!')
