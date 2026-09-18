import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

idx = html.find('let html = "";', html.find('const registers = ['))
if idx != -1:
    print(html[idx:idx+1000].encode('ascii', 'ignore').decode('ascii'))
