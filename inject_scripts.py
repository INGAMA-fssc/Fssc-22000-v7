import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

scripts = '''
<!-- docx.js para descargar en Word -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/FileSaver.js/2.0.5/FileSaver.min.js"></script>
<script src="https://unpkg.com/docx@8.5.0/build/index.js"></script>
'''

html = html.replace('<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>', scripts + '<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('scripts injected')
