import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# I want to inject the filtering logic at the beginning of the Production rendering block,
# right after getting the currentTrazLote.

# Let's find: `const L = getCurrentLotObject();` inside renderProduccion.

NEW_LOGIC = """
  const L = getCurrentLotObject();
  
  // -- Lógica de Filtrado por Tipo (MEDIUM/MIDGET) --
  const currentTipo = (typeof window.currentTrazTipo !== 'undefined') ? window.currentTrazTipo.toUpperCase() : 'TODOS';
  const isMedium = currentTipo === 'MEDIUM';
  const isMidget = currentTipo === 'MIDGET';
  
  // Buscar qué PLLAs tienen el tipo seleccionado en RC.PD.07
  let validPllas = null; // null = sin filtro
  if (isMedium || isMidget) {
    validPllas = new Set();
    const pd07Data = getTabData('RC.PD.07', currentTrazLote);
    if (pd07Data && pd07Data.tabla_rows) {
      pd07Data.tabla_rows.forEach(r => {
        if (isMedium && r.medium_kg && r.medium_kg > 0) validPllas.add(r.plla.toString());
        if (isMidget && r.midget_kg && r.midget_kg > 0) validPllas.add(r.plla.toString());
      });
    }
  }

  function filterPllas(rowsArr) {
    if (!validPllas) return rowsArr;
    return rowsArr.filter(r => r.plla && validPllas.has(r.plla.toString()));
  }
  
  function getTipoKg(r, defaultKg) {
    if (isMedium && r.medium_kg !== undefined) return r.medium_kg.toLocaleString('en-US');
    if (isMidget && r.midget_kg !== undefined) return r.midget_kg.toLocaleString('en-US');
    return defaultKg;
  }
"""

content = content.replace("  const L = getCurrentLotObject();", NEW_LOGIC, 1)


# RC.PD.07
old_07 = """    if (pd07 && pd07.tabla_rows && pd07.tabla_rows.length) {
      const rows07 = pd07.tabla_rows.map(r => [r.fecha, r.plla, r.kg]);
      const tot07 = pd07.tabla_total ? [pd07.tabla_total.fecha, pd07.tabla_total.plla, pd07.tabla_total.kg] : null;"""

new_07 = """    if (pd07 && pd07.tabla_rows && pd07.tabla_rows.length) {
      const filtered07 = filterPllas(pd07.tabla_rows);
      const rows07 = filtered07.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg)]);
      const tot07 = pd07.tabla_total ? [pd07.tabla_total.fecha, pd07.tabla_total.plla, pd07.tabla_total.kg] : null;"""
content = content.replace(old_07, new_07, 1)

# RC.PD.08 a
old_08a = """    if (pd08 && pd08.tabla_quebrado && pd08.tabla_quebrado.length) {
      const rows08a = pd08.tabla_quebrado.map(r => [r.fecha, r.plla, r.kg_sancochada]);"""
new_08a = """    if (pd08 && pd08.tabla_quebrado && pd08.tabla_quebrado.length) {
      const filtered08a = filterPllas(pd08.tabla_quebrado);
      const rows08a = filtered08a.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_sancochada)]);"""
content = content.replace(old_08a, new_08a, 1)

# RC.PD.08 b
old_08b = """    if (pd08 && pd08.tabla_clasificada && pd08.tabla_clasificada.length) {
      const rows08b = pd08.tabla_clasificada.map(r => [r.fecha, r.plla, r.kg_clasificada]);"""
new_08b = """    if (pd08 && pd08.tabla_clasificada && pd08.tabla_clasificada.length) {
      const filtered08b = filterPllas(pd08.tabla_clasificada);
      const rows08b = filtered08b.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_clasificada)]);"""
content = content.replace(old_08b, new_08b, 1)

# RC.PD.09
old_09 = """    if (pd09 && pd09.tabla_rows && pd09.tabla_rows.length) {
      const rows09 = pd09.tabla_rows.map(r => [r.fecha || '-', r.plla || '-', r.kg_salida || r.kilos || '-']);"""
new_09 = """    if (pd09 && pd09.tabla_rows && pd09.tabla_rows.length) {
      const filtered09 = filterPllas(pd09.tabla_rows);
      const rows09 = filtered09.map(r => [r.fecha || '-', r.plla || '-', r.kg_salida || r.kilos || '-']);"""
content = content.replace(old_09, new_09, 1)

# RC.PD.10
old_10 = """    if (pd10 && pd10.tabla_rows && pd10.tabla_rows.length) {
      const rows10 = pd10.tabla_rows.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-']);"""
new_10 = """    if (pd10 && pd10.tabla_rows && pd10.tabla_rows.length) {
      const filtered10 = filterPllas(pd10.tabla_rows);
      const rows10 = filtered10.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-']);"""
content = content.replace(old_10, new_10, 1)

# RC.PD.11
old_11 = """    if (pd11 && pd11.tabla_rows && pd11.tabla_rows.length) {
      const rows11 = pd11.tabla_rows.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-']);"""
new_11 = """    if (pd11 && pd11.tabla_rows && pd11.tabla_rows.length) {
      const filtered11 = filterPllas(pd11.tabla_rows);
      const rows11 = filtered11.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-']);"""
content = content.replace(old_11, new_11, 1)

# RC.PD.12
old_12 = """    if (pd12 && pd12.tabla_rows && pd12.tabla_rows.length) {
      const rows12 = pd12.tabla_rows.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-']);"""
new_12 = """    if (pd12 && pd12.tabla_rows && pd12.tabla_rows.length) {
      const filtered12 = filterPllas(pd12.tabla_rows);
      const rows12 = filtered12.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-']);"""
content = content.replace(old_12, new_12, 1)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Done patching.")
