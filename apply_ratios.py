import codecs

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
        if (tot > 0) {
          pllaRatios[r.plla.toString()] = {
            medium: med / tot,
            midget: mid / tot
          };
        }
        if (isMedium && med > 0) validPllas.add(r.plla.toString());
        if (isMidget && mid > 0) validPllas.add(r.plla.toString());
      });
    }
  }

  function filterPllas(rowsArr) {
    // Para que el usuario vea TODAS las PLLAs y note si están vacías, no filtramos.
    // Devolvemos el array intacto. getTipoKg se encargará de mostrar '—' si es 0.
    return rowsArr;
  }

  function getFilteredTotal(filteredRows, rowValFn) {
    if (!isMedium && !isMidget) return null; // Fallback al total original
    const sum = filteredRows.reduce((acc, r) => acc + (rowValFn(r) || 0), 0);
    return sum > 0 ? sum.toLocaleString('en-US', {maximumFractionDigits:2}) : '—';
  }

  function getTipoKg(r, defaultKgStr, rawKgVal) {
    if (!isMedium && !isMidget) return defaultKgStr;
    
    // Si la fila tiene el valor exacto (PD.07)
    if (r.medium_kg !== undefined && r.midget_kg !== undefined) {
      const val = isMedium ? r.medium_kg : r.midget_kg;
      return val > 0 ? val.toLocaleString('en-US', {maximumFractionDigits:2}) : '—';
    }
    
    // Si es otro registro (PD.08-PD.12), calculamos usando el ratio de PD.07
    const pllaStr = r.plla ? r.plla.toString() : '';
    const ratioObj = pllaRatios[pllaStr];
    if (!ratioObj || !rawKgVal) return '—';
    
    const ratio = isMedium ? ratioObj.medium : ratioObj.midget;
    if (ratio === 0) return '—';
    
    const calcVal = rawKgVal * ratio;
    return calcVal > 0 ? calcVal.toLocaleString('en-US', {maximumFractionDigits:2}) : '—';
  }
"""

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    c = f.read()

idx1 = c.find('// -- L')
idx2 = c.find('const panel = document.getElementById')

if idx1 != -1 and idx2 != -1:
    c = c[:idx1] + new_logic + "\n  " + c[idx2:]
    
    # Update totals in tables to pass the correct rawVal function
    c = c.replace(
        "const tot07 = pd07.tabla_total ? [pd07.tabla_total.fecha, pd07.tabla_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered07, pd07.tabla_total.kg) : pd07.tabla_total.kg] : null;",
        "const tot07 = pd07.tabla_total ? [pd07.tabla_total.fecha, pd07.tabla_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered07, rx => isMedium ? rx.medium_kg : rx.midget_kg) : pd07.tabla_total.kg] : null;"
    )

    c = c.replace(
        "const tot08a = pd08.tabla_quebrado_total ? [pd08.tabla_quebrado_total.fecha, pd08.tabla_quebrado_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered08a, pd08.tabla_quebrado_total.kg_sancochada) : pd08.tabla_quebrado_total.kg_sancochada] : null;",
        "const tot08a = pd08.tabla_quebrado_total ? [pd08.tabla_quebrado_total.fecha, pd08.tabla_quebrado_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered08a, rx => (rx._kg_raw || 0) * (isMedium ? (pllaRatios[rx.plla]?.medium||0) : (pllaRatios[rx.plla]?.midget||0))) : pd08.tabla_quebrado_total.kg_sancochada] : null;"
    )

    c = c.replace(
        "const tot08b = pd08.tabla_clasificada_total ? [pd08.tabla_clasificada_total.fecha, pd08.tabla_clasificada_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered08b, pd08.tabla_clasificada_total.kg_clasificada) : pd08.tabla_clasificada_total.kg_clasificada] : null;",
        "const tot08b = pd08.tabla_clasificada_total ? [pd08.tabla_clasificada_total.fecha, pd08.tabla_clasificada_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered08b, rx => (rx._kg_raw || 0) * (isMedium ? (pllaRatios[rx.plla]?.medium||0) : (pllaRatios[rx.plla]?.midget||0))) : pd08.tabla_clasificada_total.kg_clasificada] : null;"
    )

    # Now update the rows to pass the _kg_raw
    c = c.replace(
        "const rows07 = filtered07.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg)]);",
        "const rows07 = filtered07.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg, r._kg_raw)]);"
    )

    c = c.replace(
        "const rA = filtered08a.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_sancochada)]);",
        "const rA = filtered08a.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_sancochada, r._kg_raw)]);"
    )

    c = c.replace(
        "const rB = filtered08b.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_clasificada)]);",
        "const rB = filtered08b.map(r => [r.fecha, r.plla, getTipoKg(r, r.kg_clasificada, r._kg_raw)]);"
    )
    
    c = c.replace(
        "const rows09 = filtered09.map(r => [r.fecha || '-', r.plla || '-', r.kg_salida || r.kilos || '-']);",
        "const rows09 = filtered09.map(r => [r.fecha || '-', r.plla || '-', getTipoKg(r, r.kg_salida || r.kilos || '-', r._kg_raw || 0)]);"
    )

    c = c.replace(
        "const rows10 = filtered10.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-']);",
        "const rows10 = filtered10.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', getTipoKg(r, r.kg || '-', r.total_kg || r._kg_raw || 0)]);"
    )

    c = c.replace(
        "const kilosStr = (r._kilos_raw !== undefined && r._kilos_raw !== null && r._kilos_raw !== 0) ? Number(r._kilos_raw).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' kg' : '—';",
        "const kilosStr = (r._kilos_raw !== undefined && r._kilos_raw !== null && r._kilos_raw !== 0) ? getTipoKg(r, Number(r._kilos_raw).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' kg', r._kilos_raw) : '—';"
    )
    
    # Wait, the exact string for PD.11 might differ, I will use regex or find

    with codecs.open('index.html', 'w', encoding='utf-8') as f:
        f.write(c)
    print("Done")
else:
    print("Not found")
