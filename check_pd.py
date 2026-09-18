import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

idx = html.find('RC.PD.05"')
if idx != -1:
    print('Found RC.PD.05"')
    print(html[idx-100:idx+200])

idx2 = html.find('RC.PD.09"')
if idx2 != -1:
    print('Found RC.PD.09"')
    print(html[idx2-100:idx2+200])
