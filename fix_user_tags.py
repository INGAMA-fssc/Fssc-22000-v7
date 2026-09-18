import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

replacements = {
    # RC.CC.17 -> Remove PCC-01
    'titulo: "RC.CC.17 - CONTROL DEL SANCOCHADO DE ALMENDRA EN CASCARA (PCC-01)"': 
    'titulo: "RC.CC.17 - CONTROL DEL SANCOCHADO DE ALMENDRA EN CASCARA"',
    
    # RC.CC.1.1 -> Update to PPRO-01
    'titulo: "RC.CC.1.1 - CONTROL DE CALIDAD % CORTE (Chías) (PPRO-05)"': 
    'titulo: "RC.CC.1.1 - CONTROL DE CALIDAD % CORTE (Chías) (PPRO-01)"',
    
    # RC.CC.04 -> Remove PPRO-06
    'titulo: "RC.CC.04 - CONTROL DE CALIDAD DE ALMENDRA DESHIDRATADA DAÑADAS Y SEVERAMENTE DAÑADAS (PPRO-06)"': 
    'titulo: "RC.CC.04 - CONTROL DE CALIDAD DE ALMENDRA DESHIDRATADA DAÑADAS Y SEVERAMENTE DAÑADAS"',
    
    # RC.CC.11 -> Update to PPRO-07
    'titulo: "RC.CC.11 - EMBALADO DE BROKEN (PPRO-08)"': 
    'titulo: "RC.CC.11 - EMBALADO DE BROKEN (PPRO-07)"',
    
    # RC.PD.05 -> Remove PPRO-03
    'titulo: "RC.PD.05 - CONTROL DE INGRESO DE ALMENDRA A CILINDROS (PPRO-03)"': 
    'titulo: "RC.PD.05 - CONTROL DE INGRESO DE ALMENDRA A CILINDROS"'
}

for old, new in replacements.items():
    html = html.replace(old, new)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('Applied exact tag corrections based on user feedback.')
