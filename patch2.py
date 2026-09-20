import codecs, sys

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Step 1
S1 = "  if (!matchedKey) return null;\n\n  const ctrl = recordData.controles[matchedKey];\n"
R1 = """  if (!matchedKey) return null;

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
"""
if S1 in content:
    content = content.replace(S1, R1, 1)
    print("Step 1 OK")
else:
    print("Step 1 FAIL")


# Step 2
S2 = "        const samples = (lotCC05 && lotCC05.controles && lotCC05.controles.muestras_detalle && lotCC05.controles.muestras_detalle.valor) ? lotCC05.controles.muestras_detalle.valor : [];\n\n        \n\n        let sumDan = 0, countDan = 0;\n"
R2 = """        let samples = (lotCC05 && lotCC05.controles && lotCC05.controles.muestras_detalle && lotCC05.controles.muestras_detalle.valor) ? lotCC05.controles.muestras_detalle.valor : [];
        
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

        let sumDan = 0, countDan = 0;
"""
if S2 in content:
    content = content.replace(S2, R2, 1)
    print("Step 2 OK")
else:
    print("Step 2 FAIL")


# Step 4
S4 = "    <div class=\"sub-tab-bar\">\n\n      <button class=\"sub-tab active\" onclick=\"switchCalidadSubview('panel')\" id=\"subtab-btn-panel\">\n"
R4 = """    <div style="display:flex; justify-content:flex-end; margin-bottom:10px; margin-right:15px; margin-top:-20px;">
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
      <button class="sub-tab active" onclick="switchCalidadSubview('panel')" id="subtab-btn-panel">
"""
if S4 in content:
    content = content.replace(S4, R4, 1)
    print("Step 4 OK")
else:
    print("Step 4 FAIL")

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
