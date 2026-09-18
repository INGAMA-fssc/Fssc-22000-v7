import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    c = f.read()

# PD.09
c = c.replace(
    "const tot09 = pd09.tabla_total ? [pd09.tabla_total.fecha || 'TOTAL', pd09.tabla_total.plla || '', pd09.tabla_total.kg_salida || pd09.tabla_total.kilos || '—'] : null;",
    "const tot09 = pd09.tabla_total ? [pd09.tabla_total.fecha || 'TOTAL', pd09.tabla_total.plla || '', (isMedium||isMidget) ? getFilteredTotal(filtered09, rx => (rx._kg_raw || 0) * (isMedium ? (pllaRatios[rx.plla]?.medium||0) : (pllaRatios[rx.plla]?.midget||0))) : (pd09.tabla_total.kg_salida || pd09.tabla_total.kilos || '—')] : null;"
)

# PD.10 (it has `tot10` and `calcMermaKg` logic...)
c = c.replace(
    "const tot10 = pd10.tabla_total ? [pd10.tabla_total.fecha,'',pd10.tabla_total.cajas,pd10.tabla_total.kilos,pd10.tabla_total.total_kg] : null;",
    "const tot10 = pd10.tabla_total ? [pd10.tabla_total.fecha,'',pd10.tabla_total.cajas,pd10.tabla_total.kilos,(isMedium||isMidget) ? getFilteredTotal(filtered10, rx => (rx.total_kg || rx._kg_raw || 0) * (isMedium ? (pllaRatios[rx.plla]?.medium||0) : (pllaRatios[rx.plla]?.midget||0))) : pd10.tabla_total.total_kg] : null;"
)

# PD.11
c = c.replace(
    "const tot11 = pd11.tabla_total ? [pd11.tabla_total.fecha, pd11.tabla_total.plla, pd11.tabla_total.lote, cajasStr, kilosStr] : null;",
    "const tot11 = pd11.tabla_total ? [pd11.tabla_total.fecha, pd11.tabla_total.plla, pd11.tabla_total.lote, cajasStr, (isMedium||isMidget) ? getFilteredTotal(filtered11, rx => (rx._kilos_raw || 0) * (isMedium ? (pllaRatios[rx.plla]?.medium||0) : (pllaRatios[rx.plla]?.midget||0))) + ' kg' : kilosStr] : null;"
)

# Save
with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(c)
