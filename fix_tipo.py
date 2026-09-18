import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

old_logic = "const currentTipo = (typeof window.currentTrazTipo !== 'undefined') ? window.currentTrazTipo.toUpperCase() : 'TODOS';"
new_logic = "const currentTipo = (typeof currentTrazTipo !== 'undefined') ? currentTrazTipo.toUpperCase() : 'TODOS';"

content = content.replace(old_logic, new_logic)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
