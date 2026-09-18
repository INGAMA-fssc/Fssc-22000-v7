import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

replacements = {
    # RC.CC.1.1 -> Remove PPRO-01
    'titulo: "RC.CC.1.1 - CONTROL DE CALIDAD % CORTE (Chías) (PPRO-01)"': 
    'titulo: "RC.CC.1.1 - CONTROL DE CALIDAD % CORTE (Chías)"',
    
    # RC.CC.02 -> Add PPRO-05
    'titulo: "RC.CC.02 - SELECCIONADO DE ALMENDRA PELADA CRUDA"': 
    'titulo: "RC.CC.02 - SELECCIONADO DE ALMENDRA PELADA CRUDA (PPRO-05)"'
}

for old, new in replacements.items():
    if old in html:
        html = html.replace(old, new)
        print(f"Replaced {old} -> {new}")
    else:
        print(f"NOT FOUND: {old}")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('Applied exact tag corrections based on the final diagram images.')
