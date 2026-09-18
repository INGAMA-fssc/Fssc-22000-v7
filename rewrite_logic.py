import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update the injected logic block at the beginning of renderTrazTabContent
old_logic_block = """  // -- Lgica de Filtrado por Tipo (MEDIUM/MIDGET) --
  const currentTipo = (typeof window.currentTrazTipo !== 'undefined') ? window.currentTrazTipo.toUpperCase() : 'TODOS';
  const isMedium = currentTipo === 'MEDIUM';
  const isMidget = currentTipo === 'MIDGET';
  
  // Buscar quǸ PLLAs tienen el tipo seleccionado en RC.PD.07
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
  
  function getFilteredTotal(filteredRows, defaultTotalStr) {
    if (isMedium) {
      const sum = filteredRows.reduce((acc, r) => acc + (r.medium_kg || 0), 0);
      return sum > 0 ? sum.toLocaleString('en-US') : defaultTotalStr;
    }
    if (isMidget) {
      const sum = filteredRows.reduce((acc, r) => acc + (r.midget_kg || 0), 0);
      return sum > 0 ? sum.toLocaleString('en-US') : defaultTotalStr;
    }
    return defaultTotalStr;
  }

  
  function getTipoKg(r, defaultKg) {
    if (isMedium && r.medium_kg !== undefined) return r.medium_kg.toLocaleString('en-US');
    if (isMidget && r.midget_kg !== undefined) return r.midget_kg.toLocaleString('en-US');
    return defaultKg;
  }"""

# Wait, `getFilteredTotal` is not in old_logic_block in the exact same format because I appended it later.
# Let's just use regex to remove everything from `// -- Lgica` up to `function getTipoKg`
