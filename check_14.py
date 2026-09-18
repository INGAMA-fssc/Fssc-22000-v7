import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

idx = html.find('RC.CC.14')
if idx != -1:
    print('Found RC.CC.14 in index.html!')
    print(html[idx-100:idx+300].encode('ascii', 'ignore').decode('ascii'))
else:
    print('Not found')
