import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

replacements = {
    'titulo: "RC.CC.14 - CONTROL DE % DE HUMEDAD DE LA MPH ALMACENADA"': 
    'titulo: "RC.CC.14 - CONTROL DE % DE HUMEDAD DE LA MPH ALMACENADA (PPRO-02)"',
    
    'titulo: "RC.CC.01 - CONTROL DE CALIDAD % DE CHIA - OMBLIGOS Y TIPO DE ALMENDRA EN EL SELECCIONADO DE MPS"': 
    'titulo: "RC.CC.01 - CONTROL DE CALIDAD % DE CHIA - OMBLIGOS Y TIPO DE ALMENDRA EN EL SELECCIONADO DE MPS (PPRO-04)"',
    
    'titulo: "RC.CC.1.1 - CONTROL DE CALIDAD % CORTE (Chías)"': 
    'titulo: "RC.CC.1.1 - CONTROL DE CALIDAD % CORTE (Chías) (PPRO-05)"',
    
    'titulo: "RC.CC.17 - CONTROL DEL SANCOCHADO DE ALMENDRA EN CASCARA"': 
    'titulo: "RC.CC.17 - CONTROL DEL SANCOCHADO DE ALMENDRA EN CASCARA (PCC-01)"',
    
    'titulo: "RC.PD.05 - CONTROL DE INGRESO DE ALMENDRA A CILINDROS"': 
    'titulo: "RC.PD.05 - CONTROL DE INGRESO DE ALMENDRA A CILINDROS (PPRO-03)"',
    
    'titulo: "RC.CC.04 - CONTROL DE CALIDAD DE ALMENDRA DESHIDRATADA DAÑADAS Y SEVERAMENTE DAÑADAS"': 
    'titulo: "RC.CC.04 - CONTROL DE CALIDAD DE ALMENDRA DESHIDRATADA DAÑADAS Y SEVERAMENTE DAÑADAS (PPRO-06)"',
    
    'titulo: "RC.CC.05 - PRODUCTO TERMINADO"': 
    'titulo: "RC.CC.05 - PRODUCTO TERMINADO (PPRO-06)"',
    
    'titulo: "RC.CC.11 - EMBALADO DE BROKEN"': 
    'titulo: "RC.CC.11 - EMBALADO DE BROKEN (PPRO-08)"',
    
    'titulo: "RC.CC.07 - CONTROL CALIDAD DEL DETECTOR DE METALES"': 
    'titulo: "RC.CC.07 - CONTROL CALIDAD DEL DETECTOR DE METALES (PCC-02)"',
    
    # Let's also fix the RC.PD.09 to PCC-01 (instead of just PCC)
    'titulo: "RC.PD.09 - CONTROL DE ALMENDRA PELADA DESHIDRATADA (PCC)"':
    'titulo: "RC.PD.09 - CONTROL DE ALMENDRA PELADA DESHIDRATADA (PCC-01)"'
}

for old, new in replacements.items():
    html = html.replace(old, new)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('Hardcoded all specific PPRO-X and PCC-X tags directly into RCCC_METADATA titles.')
