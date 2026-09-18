import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update the logic block at the beginning of renderTrazTabContent
old_logic_pattern = r'// -- Lgica de Filtrado por Tipo \(MEDIUM/MIDGET\) --.*?function getTipoKg\(r, defaultKg\) \{.*?return defaultKg;\s*\}'
new_logic = """// -- Lógica de Filtrado por Tipo (MEDIUM/MIDGET) --
  const currentTipo = (typeof currentTrazTipo !== 'undefined') ? currentTrazTipo.toUpperCase() : 'TODOS';
  const isMedium = currentTipo === 'MEDIUM';
  const isMidget = currentTipo === 'MIDGET';
  
  // Buscar qué PLLAs tienen el tipo seleccionado en RC.PD.07 y calcular sus ratios
  let validPllas = null; // null = sin filtro
  const pllaRatios = {};
  if (isMedium || isMidget) {
    validPllas = new Set();
    const pd07Data = getTabData('RC.PD.07', currentTrazLote);
    if (pd07Data && pd07Data.tabla_rows) {
      pd07Data.tabla_rows.forEach(r => {
        const med = r.medium_kg || 0;
        const mid = r.midget_kg || 0;
        const tot = med + mid;
        const pllaStr = r.plla ? r.plla.toString() : '';
        if (tot > 0 && pllaStr) {
          pllaRatios[pllaStr] = {
            medium: med / tot,
            midget: mid / tot
          };
        }
        if (isMedium && med > 0) validPllas.add(pllaStr);
        if (isMidget && mid > 0) validPllas.add(pllaStr);
      });
    }
  }

  function filterPllas(rowsArr) {
    // Si el usuario filtra, retornamos TODAS las filas que pertenecen a validPllas
    // Si la fila pertenece a un PLLA valido, la mostramos. Si no tiene el tipo, se mostrara vacio (-).
    if (!validPllas) return rowsArr;
    return rowsArr.filter(r => r.plla && validPllas.has(r.plla.toString()));
  }

  function getFilteredTotal(filteredRows, rowValFn) {
    if (!isMedium && !isMidget) return null; // Fallback al total original
    const sum = filteredRows.reduce((acc, r) => acc + (rowValFn(r) || 0), 0);
    return sum > 0 ? sum.toLocaleString('en-US', {maximumFractionDigits:2}) : '—';
  }

  function getTipoKg(r, defaultKgStr, rawKgVal) {
    if (!isMedium && !isMidget) return defaultKgStr;
    
    // Si la fila tiene el valor exacto del extractor (e.g. PD.07 o PD.08 clasificada)
    if (r.medium_kg !== undefined && r.midget_kg !== undefined) {
      const val = isMedium ? r.medium_kg : r.midget_kg;
      return val > 0 ? val.toLocaleString('en-US', {maximumFractionDigits:2}) : '—';
    }
    
    // Si no tiene valor exacto (PD.08-PD.12), calculamos usando la proporcion de PD.07
    const pllaStr = r.plla ? r.plla.toString() : '';
    const ratioObj = pllaRatios[pllaStr];
    if (!ratioObj || !rawKgVal) return '—';
    
    const ratio = isMedium ? ratioObj.medium : ratioObj.midget;
    if (ratio === 0) return '—';
    
    const calcVal = rawKgVal * ratio;
    return calcVal > 0 ? calcVal.toLocaleString('en-US', {maximumFractionDigits:2}) : '—';
  }"""

content = re.sub(old_logic_pattern, new_logic, content, flags=re.DOTALL)

# Now, we need to update all the getTipoKg calls and getFilteredTotal calls.
# I will use robust manual replaces.

replaces = {
    # PD.07
    "const rows07 = filtered07.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg)]);": 
    "const rows07 = filtered07.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg, r._kg_raw)]);",
    
    "const tot07 = pd07.tabla_total ? [pd07.tabla_total.fecha, pd07.tabla_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered07, pd07.tabla_total.kg) : pd07.tabla_total.kg] : null;":
    "const tot07 = pd07.tabla_total ? [pd07.tabla_total.fecha, pd07.tabla_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered07, rx => isMedium ? rx.medium_kg : rx.midget_kg) : pd07.tabla_total.kg] : null;",
    
    # PD.08 a
    "const rA = filtered08a.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_sancochada)]);":
    "const rA = filtered08a.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_sancochada, r._kg_raw)]);",
    
    "const tA = pd08.tabla_quebrado_total ? [pd08.tabla_quebrado_total.fecha, pd08.tabla_quebrado_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered08a, pd08.tabla_quebrado_total.kg_sancochada) : pd08.tabla_quebrado_total.kg_sancochada] : null;":
    "const tA = pd08.tabla_quebrado_total ? [pd08.tabla_quebrado_total.fecha, pd08.tabla_quebrado_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered08a, rx => (rx._kg_raw || 0) * (isMedium ? (pllaRatios[rx.plla]?.medium||0) : (pllaRatios[rx.plla]?.midget||0))) : pd08.tabla_quebrado_total.kg_sancochada] : null;",
    
    # PD.08 b
    "const rB = filtered08b.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_clasificada)]);":
    "const rB = filtered08b.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_clasificada, r._kg_raw)]);",
    
    "const tB = pd08.tabla_clasificada_total ? [pd08.tabla_clasificada_total.fecha, pd08.tabla_clasificada_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered08b, pd08.tabla_clasificada_total.kg_clasificada) : pd08.tabla_clasificada_total.kg_clasificada] : null;":
    "const tB = pd08.tabla_clasificada_total ? [pd08.tabla_clasificada_total.fecha, pd08.tabla_clasificada_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered08b, rx => isMedium ? rx.medium_kg : rx.midget_kg) : pd08.tabla_clasificada_total.kg_clasificada] : null;",
    
    # PD.09
    "const rows09 = filtered09.map(r => [r.fecha || '-', r.plla || '-', r.kg_salida || r.kilos || '-']);":
    "const rows09 = filtered09.map(r => [r.fecha || '-', r.plla || '-', getTipoKg(r, r.kg_salida || r.kilos || '-', r._kg_raw || 0)]);",
    
    # PD.10
    "const rows10 = filtered10.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-']);":
    "const rows10 = filtered10.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', getTipoKg(r, r.kg || '-', r.total_kg || r._kg_raw || 0)]);",
}

for old_str, new_str in replaces.items():
    if old_str in content:
        content = content.replace(old_str, new_str)
    else:
        print(f"Warning: Could not find '{old_str}'")

# PD.11
content = re.sub(
    r"const kilosStr = \(r\._kilos_raw !== undefined && r\._kilos_raw !== null && r\._kilos_raw !== 0\) \? Number\(r\._kilos_raw\)\.toLocaleString\('en-US', \{minimumFractionDigits: 2, maximumFractionDigits: 2\}\) \+ ' kg' : '—';",
    r"const kilosStr = (r._kilos_raw !== undefined && r._kilos_raw !== null && r._kilos_raw !== 0) ? getTipoKg(r, Number(r._kilos_raw).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' kg', r._kilos_raw) + ' kg' : '—';",
    content
)

# PD.12
# PD.12 doesn't have a direct kg column in rows12 output, it outputs cajasIng, cajasSal, saldo.
# But wait, PD.12 has `r.kg`? Let's check `rows12` map.
# `const rows12 = filtered12.map(r => {` ... `return [r.fecha || '-', r.plla || '-', cajasIng, cajasSal, saldo, r.lotes || ''];`
# PD.12 doesn't display kilos! It displays cajas and saldo (which is cajas).
# We can skip filtering values in PD.12 because they are cajas, not Kilos. (Wait, is saldo in kg or cajas? It's in cajas!)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
