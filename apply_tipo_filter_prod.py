import codecs, sys

sys.stdout.reconfigure(encoding='utf-8')

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read().replace('\r\n', '\n')

results = []

# ================================================================
# STEP 1: filterPllas (Aplica para PD.07 a PD.12)
# ================================================================
OLD_FILTER = """  function filterPllas(rowsArr) {
    if (!validPllas) return rowsArr;
    return rowsArr.filter(r => r.plla && validPllas.has(r.plla.toString()));
  }"""

NEW_FILTER = """  function filterPllas(rowsArr) {
    let filtered = rowsArr;
    if (validPllas) {
      filtered = filtered.filter(r => r.plla && validPllas.has(r.plla.toString()));
    }
    // Filtro por tipo (desde PD.07 en adelante, leyendo r.tipo directamente)
    if (currentTrazTipo !== 'TODOS') {
      filtered = filtered.filter(r => {
        if (!r.tipo) return false;
        const t = String(r.tipo).toLowerCase();
        if (currentTrazTipo === 'MEDIUM') return t.includes('medium');
        if (currentTrazTipo === 'MIDGET') return t.includes('midget');
        return true;
      });
    }
    return filtered;
  }"""

if OLD_FILTER.replace('\r\n', '\n') in content:
    content = content.replace(OLD_FILTER.replace('\r\n', '\n'), NEW_FILTER.replace('\r\n', '\n'), 1)
    results.append('OK Step 1: filterPllas updated with currentTrazTipo')
else:
    results.append('FAIL Step 1: filterPllas pattern not found')


# ================================================================
# STEP 2: PD.10 mini_tabla (Respetar currentTrazTipo)
# ================================================================
OLD_PD10_MINI = """        let mini_tabla_render = [...pd10.mini_tabla]; if (currentTrazLote === "RG 01-CV") { mini_tabla_render.push({tipo: "Plla # 9 IA-002", kg: "1,020.00"}); } mini_tabla_render.forEach(mt => {"""

NEW_PD10_MINI = """        let mini_tabla_render = [...pd10.mini_tabla]; 
        if (currentTrazLote === "RG 01-CV") { mini_tabla_render.push({tipo: "Plla # 9 IA-002", kg: "1,020.00"}); }
        if (currentTrazTipo !== 'TODOS') {
            const _filtMini = mini_tabla_render.filter(mt => (mt.tipo||"").toLowerCase().includes(currentTrazTipo.toLowerCase()));
            if (_filtMini.length > 0) mini_tabla_render = _filtMini;
        }
        mini_tabla_render.forEach(mt => {"""

if OLD_PD10_MINI.replace('\r\n', '\n') in content:
    content = content.replace(OLD_PD10_MINI.replace('\r\n', '\n'), NEW_PD10_MINI.replace('\r\n', '\n'), 1)
    results.append('OK Step 2: PD.10 mini_tabla filtered')
else:
    results.append('FAIL Step 2: PD.10 mini_tabla pattern not found')


# ================================================================
# STEP 3: PD.11 recalcular el total con las filas filtradas
# ================================================================
OLD_PD11_TOT = """      // Fila total: suma simple
      let totalCajas = 0, totalKilos = 0;
      pd11.tabla_rows.forEach(r => { 
        totalCajas += (r._cajas_raw || 0); 
        totalKilos += (r._kilos_raw || 0); 
      });"""

NEW_PD11_TOT = """      // Fila total: suma de filas filtradas
      let totalCajas = 0, totalKilos = 0;
      filtered11.forEach(r => { 
        totalCajas += (r._cajas_raw || 0); 
        totalKilos += (r._kilos_raw || 0); 
      });"""

if OLD_PD11_TOT.replace('\r\n', '\n') in content:
    content = content.replace(OLD_PD11_TOT.replace('\r\n', '\n'), NEW_PD11_TOT.replace('\r\n', '\n'), 1)
    results.append('OK Step 3: PD.11 total uses filtered11')
else:
    results.append('FAIL Step 3: PD.11 total pattern not found')


# ================================================================
# STEP 4: PD.13 filter respects currentTrazTipo
# ================================================================
OLD_PD13 = """      const filteredPd13Rows = pd13.tabla_rows.filter(r => {
        if (!r.tipo) return false;
        const t = r.tipo.toLowerCase();
        return t.includes('medium') || t.includes('midget');
      });"""

NEW_PD13 = """      const filteredPd13Rows = pd13.tabla_rows.filter(r => {
        if (!r.tipo) return false;
        const t = r.tipo.toLowerCase();
        if (currentTrazTipo === 'MEDIUM') return t.includes('medium');
        if (currentTrazTipo === 'MIDGET') return t.includes('midget');
        return t.includes('medium') || t.includes('midget'); // TODOS: ambos
      });"""

if OLD_PD13.replace('\r\n', '\n') in content:
    content = content.replace(OLD_PD13.replace('\r\n', '\n'), NEW_PD13.replace('\r\n', '\n'), 1)
    results.append('OK Step 4: PD.13 respects currentTrazTipo')
else:
    results.append('FAIL Step 4: PD.13 pattern not found')


# ── Guardar ──────────────────────────────────────────────────────────────────
with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print()
for r in results:
    print(r)

all_ok = all(r.startswith('OK') for r in results)
print()
print('=== ALL OK ===' if all_ok else '=== SOME STEPS FAILED ===')
