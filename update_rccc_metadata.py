import re
import codecs

real_titles = {
    "RC.CC.14": "CONTROL DE % DE HUMEDAD DE LA MPH ALMACENADA",
    "RC.CC.01": "CONTROL DE CALIDAD % CHÍA – OMBLIGOS – SELECCIONADO MATERIA PRIMA (SACOS)",
    "RC.CC.02": "CONTROL DE CALIDAD % CORTE (Chías)",
    "RC.CC.03": "CONTROL DEL SANCOCHADO DE ALMENDRA EN CASCARA",
    "RC.CC.04": "CONTROL DE INGRESO DE ALMENDRA A CILINDROS",
    "RC.CC.05": "SELECCIONADO DE ALMENDRA PELADA CRUDA",
    "RC.CC.07": "CONTROL DE METALES MEDIANTE IMANES EN EL VACIADO DE ALMENDRA PELADA DESHIDRATADA",
    "RC.CC.08": "CONTROL DE CALIDAD DE ALMENDRA DESHIDRATADA DAÑADAS Y SEVERAMENTE DAÑADAS",
    "RC.CC.09": "CONTROL DE ALMENDRA PELADA DESHIDRATADA",
    "RC.CC.10": "PRODUCTO TERMINADO",
    "RC.CC.11": "EMBALADO DE BROKEN",
    "RC.CC.12": "CONTROL DE PESO - PRODUCTO TERMINADO",
    "RC.CC.13": "CONTROL DE CAJAS PINCHADAS",
    "RC.CC.15": "CONTROL CALIDAD DEL DETECTOR DE METALES",
    "RC.CC.06": "REGISTRO (CERTIFICADO DE ANALISIS COA-INGAMA)",
    "RC.CC.16": "INSPECCION DEL CONTENEDOR PREVIO ACEPTACION"
}

with codecs.open('index.html', 'r', 'utf-8') as f:
    content = f.read()

# Buscamos la definición de RCCC_METADATA
match = re.search(r'(const RCCC_METADATA = \{)(.*?)(\};)', content, re.DOTALL)
if not match:
    print("No se encontró RCCC_METADATA")
    exit(1)

prefix = match.group(1)
body = match.group(2)
suffix = match.group(3)

# Para cada registro en real_titles, buscamos y reemplazamos su campo 'titulo'
for code, real_title in real_titles.items():
    # Buscamos la sección de este código dentro de body
    # Ej: "RC.CC.14": { \n titulo: "...",
    pattern = r'("' + code + r'":\s*\{[^}]*?titulo:\s*")[^"]*(")'
    def replacer(m):
        return m.group(1) + code + " - " + real_title + m.group(2)
    
    body = re.sub(pattern, replacer, body)

new_content = content[:match.start()] + prefix + body + suffix + content[match.end():]

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(new_content)

print("index.html actualizado correctamente con los títulos reales en RCCC_METADATA.")
