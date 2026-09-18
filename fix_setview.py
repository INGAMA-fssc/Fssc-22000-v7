import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# The broken string is: setView('\''+v+'\'')
# I want to replace it with: setView(\''+v+'\')
broken = r"setView('\''+v+'\'')"
fixed = r"setView(\''+v+'\')"

content = content.replace(broken, fixed)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
