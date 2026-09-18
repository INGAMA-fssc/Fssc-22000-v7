import re
import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# RC.PD.07
content = re.sub(
    r'(if \(pd07 && pd07\.tabla_rows && pd07\.tabla_rows\.length\) \{\s*)const rows07 = pd07\.tabla_rows\.map\(r => \[r\.fecha, r\.plla, r\.kg\]\);',
    r'\1const filtered07 = filterPllas(pd07.tabla_rows);\n      const rows07 = filtered07.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg)]);',
    content
)

# RC.PD.08a
content = re.sub(
    r'(if \(pd08 && pd08\.tabla_quebrado && pd08\.tabla_quebrado\.length\) \{\s*)const rows08a = pd08\.tabla_quebrado\.map\(r => \[r\.fecha, r\.plla, r\.kg_sancochada\]\);',
    r'\1const filtered08a = filterPllas(pd08.tabla_quebrado);\n      const rows08a = filtered08a.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_sancochada)]);',
    content
)

# RC.PD.08b
content = re.sub(
    r'(if \(pd08 && pd08\.tabla_clasificada && pd08\.tabla_clasificada\.length\) \{\s*)const rows08b = pd08\.tabla_clasificada\.map\(r => \[r\.fecha, r\.plla, r\.kg_clasificada\]\);',
    r'\1const filtered08b = filterPllas(pd08.tabla_clasificada);\n      const rows08b = filtered08b.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_clasificada)]);',
    content
)

# RC.PD.09
content = re.sub(
    r'(if \(pd09 && pd09\.tabla_rows && pd09\.tabla_rows\.length\) \{\s*)const rows09 = pd09\.tabla_rows\.map\(r => \[r\.fecha \|\| \'-\', r\.plla \|\| \'-\', r\.kg_salida \|\| r\.kilos \|\| \'-\'\]\);',
    r'\1const filtered09 = filterPllas(pd09.tabla_rows);\n      const rows09 = filtered09.map(r => [r.fecha || \'-\', r.plla || \'-\', r.kg_salida || r.kilos || \'-\']);',
    content
)

# RC.PD.10
content = re.sub(
    r'(if \(pd10 && pd10\.tabla_rows && pd10\.tabla_rows\.length\) \{\s*)const rows10 = pd10\.tabla_rows\.map\(r => \[r\.fecha \|\| \'-\', r\.plla \|\| \'-\', r\.cajas \|\| \'-\', r\.kg \|\| \'-\'\]\);',
    r'\1const filtered10 = filterPllas(pd10.tabla_rows);\n      const rows10 = filtered10.map(r => [r.fecha || \'-\', r.plla || \'-\', r.cajas || \'-\', r.kg || \'-\']);',
    content
)

# RC.PD.11
content = re.sub(
    r'(if \(pd11 && pd11\.tabla_rows && pd11\.tabla_rows\.length\) \{\s*)const rows11 = pd11\.tabla_rows\.map\(r => \[r\.fecha \|\| \'-\', r\.plla \|\| \'-\', r\.cajas \|\| \'-\', r\.kg \|\| \'-\'\]\);',
    r'\1const filtered11 = filterPllas(pd11.tabla_rows);\n      const rows11 = filtered11.map(r => [r.fecha || \'-\', r.plla || \'-\', r.cajas || \'-\', r.kg || \'-\']);',
    content
)

# RC.PD.12
content = re.sub(
    r'(if \(pd12 && pd12\.tabla_rows && pd12\.tabla_rows\.length\) \{\s*)const rows12 = pd12\.tabla_rows\.map\(r => \[r\.fecha \|\| \'-\', r\.plla \|\| \'-\', r\.cajas \|\| \'-\', r\.kg \|\| \'-\'\]\);',
    r'\1const filtered12 = filterPllas(pd12.tabla_rows);\n      const rows12 = filtered12.map(r => [r.fecha || \'-\', r.plla || \'-\', r.cajas || \'-\', r.kg || \'-\']);',
    content
)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
