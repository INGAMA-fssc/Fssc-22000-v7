import codecs, sys

sys.stdout.reconfigure(encoding='utf-8')

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read().replace('\r\n', '\n')

results = []

# ================================================================
# STEP 1: getRCCCValForLot (Intercept % Danadas, % Sev. Danadas, % Chipped, % Pedazos)
# ================================================================
OLD_GETRCCC = """  if (!matchedKey) return null;
  const ctrl = recordData.controles[matchedKey];
  return ctrl ? ctrl.valor : null;
}"""

NEW_GETRCCC = """  if (!matchedKey) return null;

  // --- FILTRO DINAMICO RC.CC.05 ---
  if (code === 'RC.CC.05' && typeof currentTrazTipo !== 'undefined' && currentTrazTipo !== 'TODOS') {
    const mkUp = String(matchedKey).toUpperCase();
    if (mkUp === '% DANADAS' || mkUp === '% SEV. DANADAS' || mkUp === '% CHIPPED' || mkUp === '% PEDAZOS') {
      const allMuestras = (recordData.controles['muestras_detalle'] && recordData.controles['muestras_detalle'].valor) ? recordData.controles['muestras_detalle'].valor : [];
      const filtered = allMuestras.filter(s => {
        const t = String(s.tipo || '').toUpperCase();
        if (currentTrazTipo === 'MEDIUM') return t.includes('MEDIUM');
        if (currentTrazTipo === 'MIDGET') return t.includes('MIDGET');
        return true;
      });
      if (filtered.length === 0) return null;
      let sum = 0, count = 0;
      filtered.forEach(s => {
        let val = null;
        if (mkUp === '% DANADAS') val = s.pct_dan;
        else if (mkUp === '% SEV. DANADAS') val = s.pct_sev;
        else if (mkUp === '% CHIPPED') val = s.pct_chipped;
        else if (mkUp === '% PEDAZOS') val = s.pct_pedazos;
        if (val !== null && val !== undefined) { sum += val; count++; }
      });
      return count > 0 ? (sum / count) : null;
    }
  }
  // --------------------------------

  const ctrl = recordData.controles[matchedKey];
  return ctrl ? ctrl.valor : null;
}"""

if OLD_GETRCCC in content:
    content = content.replace(OLD_GETRCCC, NEW_GETRCCC, 1)
    results.append('OK Step 1: getRCCCValForLot updated')
else:
    results.append('FAIL Step 1: getRCCCValForLot not found')


# ================================================================
# STEP 2: cc05_reprocess_panel (Filter samples)
# ================================================================
OLD_CC05_LOOP = """        const samples = (lotCC05 && lotCC05.controles && lotCC05.controles.muestras_detalle && lotCC05.controles.muestras_detalle.valor) ? lotCC05.controles.muestras_detalle.valor : [];
        
        let sumDan = 0, countDan = 0;"""

NEW_CC05_LOOP = """        let samples = (lotCC05 && lotCC05.controles && lotCC05.controles.muestras_detalle && lotCC05.controles.muestras_detalle.valor) ? lotCC05.controles.muestras_detalle.valor : [];
        
        // --- FILTRO DINAMICO RC.CC.05 ---
        if (typeof currentTrazTipo !== 'undefined' && currentTrazTipo !== 'TODOS') {
          samples = samples.filter(s => {
            const t = String(s.tipo || '').toUpperCase();
            if (currentTrazTipo === 'MEDIUM') return t.includes('MEDIUM');
            if (currentTrazTipo === 'MIDGET') return t.includes('MIDGET');
            return true;
          });
        }
        // --------------------------------

        let sumDan = 0, countDan = 0;"""

if OLD_CC05_LOOP in content:
    content = content.replace(OLD_CC05_LOOP, NEW_CC05_LOOP, 1)
    results.append('OK Step 2: cc05 samples filtered')
else:
    results.append('FAIL Step 2: cc05 samples pattern not found')


# ================================================================
# STEP 3: update onTrazTipoChange
# ================================================================
OLD_ON_TRAZ = """function onTrazTipoChange(tipo) {
  currentTrazTipo = tipo;
  const sel = document.getElementById('trazTipoSelect');
  if (sel) sel.value = tipo;
  renderTrazTabContent();
}"""

NEW_ON_TRAZ = """function onTrazTipoChange(tipo) {
  currentTrazTipo = tipo;
  const sel = document.getElementById('trazTipoSelect');
  if (sel) sel.value = tipo;
  const selCal = document.getElementById('calidadTipoSelect');
  if (selCal) selCal.value = tipo;
  if (typeof renderTrazTabContent === 'function') renderTrazTabContent();
  if (typeof renderCalidadTabContent === 'function') renderCalidadTabContent();
}"""

if OLD_ON_TRAZ in content:
    content = content.replace(OLD_ON_TRAZ, NEW_ON_TRAZ, 1)
    results.append('OK Step 3: onTrazTipoChange updated')
else:
    results.append('FAIL Step 3: onTrazTipoChange not found')


# ================================================================
# STEP 4: Inject UI in Calidad Header
# ================================================================
OLD_CALIDAD_HEADER = """    <div class="sub-tab-bar">
      <button class="sub-tab active" onclick="switchCalidadSubview('panel')" id="subtab-btn-panel">"""

NEW_CALIDAD_HEADER = """    <div style="display:flex; justify-content:flex-end; margin-bottom:10px; margin-right:15px; margin-top:-20px;">
      <div style="display:flex; align-items:center; gap:10px; background:rgba(15,23,42,0.6); padding:6px 12px; border-radius:8px; border:1px solid var(--border-soft);">
        <span style="font-size:12px; font-weight:700; color:var(--ink-600);">TIPO (Filtro Calidad RC.CC.05):</span>
        <select id="calidadTipoSelect" onchange="onTrazTipoChange(this.value)" style="padding:6px 12px; border-radius:6px; background:rgba(15,23,42,0.8); color:var(--ink-900); border:1px solid var(--accent); font-weight:700; font-size:12px; cursor:pointer;">
          <option value="TODOS">📦 Todos</option>
          <option value="MEDIUM">🟢 Solo Medium</option>
          <option value="MIDGET">🟡 Solo Midget</option>
        </select>
      </div>
    </div>
    <div class="sub-tab-bar">
      <button class="sub-tab active" onclick="switchCalidadSubview('panel')" id="subtab-btn-panel">"""

if OLD_CALIDAD_HEADER in content:
    content = content.replace(OLD_CALIDAD_HEADER, NEW_CALIDAD_HEADER, 1)
    results.append('OK Step 4: Calidad UI injected')
else:
    results.append('FAIL Step 4: Calidad UI not found')

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

for r in results:
    print(r)
