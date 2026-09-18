import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

old_str = 'font-size:10px;">TODOS LOS CONTROLES DE VERIFICACION ESTAN DENTRO DE LO ESTABLECIDO EN LA CONDICIONES DE TRANSPORTE</td>'
new_str = 'font-size:8px;">TODOS LOS CONTROLES DE VERIFICACION ESTAN DENTRO DE LO ESTABLECIDO EN LA CONDICIONES DE TRANSPORTE</td>'

content = content.replace(old_str, new_str)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done fixing font-size in RC.PD.03!')
