import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# Forcefully update RC.PD.05 to PPRO-04
html = re.sub(
    r'titulo:\s*"RC\.PD\.05 - CONTROL DE INGRESO DE ALMENDRA A CILINDROS[^"]*"',
    'titulo: "RC.PD.05 - CONTROL DE INGRESO DE ALMENDRA A CILINDROS (PPRO-04)"',
    html
)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('Fixed RC.PD.05 title via regex.')
