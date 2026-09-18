import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

html = html.replace(
    'titulo: "RC.PD.05 - CONTROL DE INGRESO DE ALMENDRA A CILINDROS",',
    'titulo: "RC.PD.05 - CONTROL DE INGRESO DE ALMENDRA A CILINDROS (PPRO)",\n    tipoControl: "PPRO",'
)

html = html.replace(
    'titulo: "RC.PD.09 - CONTROL DE ALMENDRA PELADA DESHIDRATADA",',
    'titulo: "RC.PD.09 - CONTROL DE ALMENDRA PELADA DESHIDRATADA (PCC)",\n    tipoControl: "PCC",'
)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('Updated RC.PD.05 and RC.PD.09 titles.')
