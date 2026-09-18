import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace(r"\'", "'")

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
