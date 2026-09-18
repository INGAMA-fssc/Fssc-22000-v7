import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

html = html.replace('</body>', '<script src="backend/src/core/memoria_calculos/export_word.js?v=2"></script>\n</body>')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
