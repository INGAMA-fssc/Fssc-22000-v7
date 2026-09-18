import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix PD.10 row mapping (restore to 5 columns without getTipoKg)
content = content.replace(
    "const rows10 = filtered10.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', getTipoKg(r, r.kg || '-', r.total_kg || r._kg_raw || 0)]);",
    "const rows10 = filtered10.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-', r.total_kg || '-']);"
)

# And if there's any other getTipoKg that's breaking things:
# PD.08
content = content.replace(
    "const rA = filtered08a.map(r => [r.fecha || '-', r.plla || '-', getTipoKg(r, r.kg_sancochada || '-', r._kg_raw)]);",
    "const rA = filtered08a.map(r => [r.fecha || '-', r.plla || '-', r.kg_sancochada || '-']);"
)

content = content.replace(
    "const rB = filtered08b.map(r => [r.fecha || '-', r.plla || '-', getTipoKg(r, r.kg_1ra || '-', r._kg_raw)]);",
    "const rB = filtered08b.map(r => [r.fecha || '-', r.plla || '-', r.kg_1ra || '-']);"
)

# PD.09
content = content.replace(
    "const rows09 = filtered09.map(r => [r.fecha || '-', r.plla || '-', getTipoKg(r, r.kg_salida || r.kilos || '-', r._kg_raw)]);",
    "const rows09 = filtered09.map(r => [r.fecha || '-', r.plla || '-', r.kg_salida || r.kilos || '-']);"
)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Kilos layout restored.")
