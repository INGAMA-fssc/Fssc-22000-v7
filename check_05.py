import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

idx = html.find('"RC.PD.05":')
if idx != -1:
    print('RC.PD.05 found around index', idx)
    print(html[idx-100:idx+200])
else:
    print('RC.PD.05 not found as a key')
