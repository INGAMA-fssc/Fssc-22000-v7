// ═══════════════════════════════════════════════════════════
// 7) LÓGICA QUIRÚRGICA CALIDAD ELMO: RC.CC.1.1, RC.CC.14 Y RC.CC.17
// ═══════════════════════════════════════════════════════════
function initCc11Defaults() {
  const f = document.getElementById('cc11Fecha');
  if (f && !f.value) f.value = todayISO();
}
async function loadCc11LotCpsPicker() {
  const sel = document.getElementById('cc11CpPicker');
  if (!sel) return;
  const lp = (document.getElementById('shLoteProv').value || '').trim();
  try {
    const all = await sbFetch('registros_produccion?select=id,planilla,fecha_registro,datos_payload&codigo_registro=eq.RC.PD.01&order=planilla.asc,created_at.asc&limit=200');
    STATE.cc11LotCps = (all || []).filter(r => {
      if (!lp) return true;
      const rlp = String((r.datos_payload && r.datos_payload.lote_proveedor) || '').trim();
      return rlp === lp || (!rlp && lp === 'POR DEFINIR');
    });
    sel.innerHTML = '<option value="">— Elegir CP recibido en RC.PD.01 (o llenar manual) —</option>' +
      STATE.cc11LotCps.map((r, i) => {
        const dp = r.datos_payload || {};
        const m = dp.resumen || {};
        return `<option value="${i}">CP ${dp.cp_numero || r.planilla} · ${fmtDateLatam(dp.fecha_recepcion || r.fecha_registro)} · ${m.totalSacos || 0} bolsas · ${dp.proveedor || '—'}</option>`;
      }).join('');
  } catch (_) {}
}
function onPickCc11Cp(idxStr) {
  if (idxStr === '') return;
  const r = STATE.cc11LotCps[Number(idxStr)];
  if (!r) return;
  const dp = r.datos_payload || {};
  const m = dp.resumen || {};
  const bolsas = Number(m.totalSacos) || 0;
  document.getElementById('cc11Fecha').value = dp.fecha_recepcion || r.fecha_registro || todayISO();
  document.getElementById('cc11CpNum').value = dp.cp_numero || r.planilla || '';
  document.getElementById('cc11Bolsas').value = bolsas || '';
  document.getElementById('cc11BolsasMuestra').value = bolsas > 0 ? Math.max(1, Math.round(bolsas * 0.10)) : '';
  document.getElementById('cc11Proveedor').value = dp.proveedor || '';
}
function onCc11BolsasInput() {
  const b = parseInt(document.getElementById('cc11Bolsas').value, 10) || 0;
  if (b > 0) document.getElementById('cc11BolsasMuestra').value = Math.max(1, Math.round(b * 0.10));
}
function recalcCc11() {
  const m1 = parseFloat(document.getElementById('cc11M1').value) || 0;
  const m2 = parseFloat(document.getElementById('cc11M2').value) || 0;
  const m3 = parseFloat(document.getElementById('cc11M3').value) || 0;
  const m4 = parseFloat(document.getElementById('cc11M4').value) || 0;
  const tot = m1 + m2 + m3 + m4;
  const tol = tot - 10;
  document.getElementById('cc11TotPct').textContent = `${fmtNum(tot, 1)} %`;
  const tolEl = document.getElementById('cc11TolVal');
  tolEl.textContent = `${tol > 0 ? '+' : ''}${fmtNum(tol, 1)} (${tot < 10 ? '✅ Conforme <10%' : '⚠️ Exceso ≥10%'})`;
  tolEl.style.color = tot < 10 ? '#059669' : '#DC2626';
  const al = document.getElementById('cc11Alert');
  if (al) al.style.display = tot >= 10 ? 'block' : 'none';

  const rows = STATE.loteRows || [];
  if (rows.length) {
    const avg = rows.reduce((a, r) => a + (Number(r.datos_payload && r.datos_payload.total_pct) || 0), 0) / rows.length;
    document.getElementById('cc11AvgLote').textContent = `${fmtNum(avg, 2)} % (${rows.length} CPs)`;
  } else {
    document.getElementById('cc11AvgLote').textContent = '—';
  }
  return { m1, m2, m3, m4, tot, tol };
}
function renderCc11List() {
  const box = document.getElementById('cc11RowsList');
  const cnt = document.getElementById('cc11Count');
  if (!box) return;
  if (cnt) cnt.textContent = STATE.loteRows.length;
  if (!STATE.loteRows.length) { box.innerHTML = 'Sin muestreos en RC.CC.1.1 para este lote.'; return; }
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const synced = r.estado_drive === 'SINCRONIZADO';
    const ok = (Number(dp.total_pct) || 0) < 10;
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:9px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <strong style="color:var(--primary); font-family:'JetBrains Mono',monospace;">CP ${dp.cp_numero || r.planilla}</strong> · ${fmtDateLatam(dp.fecha || r.fecha_registro)}
          <span class="chip ${ok ? 'green' : 'danger'}">${fmtNum(dp.total_pct, 1)}% Corte</span>
          <span class="chip ${synced ? 'green' : 'warn'}">${synced ? '✅ Drive' : '⏳ Pend.'}</span>
          <div style="font-size:11.5px; color:var(--ink-muted);">Bolsas: ${dp.bolsas || 0} (Muestra: ${dp.bolsas_muestra || 0}) · M1-M4: [${dp.m1||0}, ${dp.m2||0}, ${dp.m3||0}, ${dp.m4||0}] · ${dp.proveedor || ''}</div>
        </div>
        <div style="display:flex; gap:6px;">
          <button type="button" class="btn btn-sm btn-outline" onclick="editCc11Row(${i})">✏️</button>
          <button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">${synced ? '🔄' : '☁️'}</button>
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}
function editCc11Row(idx) {
  const r = STATE.loteRows[idx];
  if (!r || !r.datos_payload) return;
  const dp = r.datos_payload;
  STATE.editingRowId = r.id;
  STATE.editingRowReg = 'RC.CC.1.1';
  document.getElementById('cc11Fecha').value = dp.fecha || r.fecha_registro || todayISO();
  document.getElementById('cc11CpNum').value = dp.cp_numero || r.planilla || '';
  document.getElementById('cc11Bolsas').value = dp.bolsas ?? '';
  document.getElementById('cc11BolsasMuestra').value = dp.bolsas_muestra ?? '';
  document.getElementById('cc11Proveedor').value = dp.proveedor || '';
  document.getElementById('cc11M1').value = dp.m1 ?? 0;
  document.getElementById('cc11M2').value = dp.m2 ?? 0;
  document.getElementById('cc11M3').value = dp.m3 ?? 0;
  document.getElementById('cc11M4').value = dp.m4 ?? 0;
  document.getElementById('cc11Obs').value = dp.observaciones || '';
  recalcCc11();
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando RC.CC.1.1 — CP ${dp.cp_numero || r.planilla}`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSaveCc11').textContent = '💾 Actualizar Muestreo';
  renderBottomNav();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
async function guardarCc11() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Selecciona o escribe primero el Lote Proveedor arriba', true); toggleSharedHeader(true); return; }
  const cpNum = (document.getElementById('cc11CpNum').value || '').trim();
  if (!cpNum) { showToast('Ingresa o selecciona el Nº CP', true); return; }
  const c = recalcCc11();
  const fecha = document.getElementById('cc11Fecha').value || todayISO();
  const isEditing = Boolean(STATE.editingRowId && STATE.editingRowReg === 'RC.CC.1.1');
  const payload = {
    ...hdr,
    responsable_control: STATE.user ? STATE.user.nombre : 'Elmo F. Espinoza Trujillo',
    fecha,
    cp_numero: cpNum,
    bolsas: parseInt(document.getElementById('cc11Bolsas').value, 10) || 0,
    bolsas_muestra: parseInt(document.getElementById('cc11BolsasMuestra').value, 10) || 0,
    proveedor: (document.getElementById('cc11Proveedor').value || '').trim(),
    m1: c.m1, m2: c.m2, m3: c.m3, m4: c.m4,
    total_pct: c.tot,
    tolerancia_diff: c.tol,
    observaciones: (document.getElementById('cc11Obs').value || '').trim(),
    version_quirurgica: 1,
  };
  const rowBodyBase = {
    codigo_registro: 'RC.CC.1.1',
    fecha_registro: fecha,
    planilla: cpNum,
    responsable_control: payload.responsable_control,
    responsable_seguimiento: '',
    kilos_entrada: payload.bolsas,
    kilos_salida: payload.bolsas_muestra,
    merma_pct: c.tot,
    cumple_norma: c.tot < 10,
    datos_payload: payload,
    estado_drive: 'PENDIENTE',
    drive_tab_name: hdr.lote_proveedor,
    origen: 'APP_WEB',
  };
  const btn = document.getElementById('btnSaveCc11');
  btn.disabled = true; btn.textContent = '⏳ Guardando...';
  try {
    const loteId = await ensureLoteId(hdr.lote_proveedor, hdr.lote_trazabilidad, hdr.caracteristica);
    let rowId = isEditing ? STATE.editingRowId : null;
    if (isEditing) {
      await sbFetch(`registros_produccion?id=eq.${encodeURIComponent(rowId)}`, { method: 'PATCH', body: JSON.stringify({ ...rowBodyBase, lote_id: loteId }) });
    } else {
      const ins = await sbFetch('registros_produccion', { method: 'POST', headers: { 'Prefer': 'return=representation' }, body: JSON.stringify({ ...rowBodyBase, lote_id: loteId }) });
      rowId = ins && ins[0] ? ins[0].id : null;
    }
    const dRes = await syncRegToDrive('RC.CC.1.1', payload, rowId);
    showToast(dRes.ok ? `✅ RC.CC.1.1 (CP ${cpNum}) guardado en Supabase + Drive!` : '✅ Guardado en Supabase (Drive pendiente)');
    ['cc11CpNum','cc11Bolsas','cc11BolsasMuestra','cc11M1','cc11M2','cc11M3','cc11M4','cc11Obs'].forEach(id => { document.getElementById(id).value = ''; });
    cancelEditRow(true);
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    if (!navigator.onLine || /Failed to fetch|NetworkError/i.test(String(err.message))) {
      enqueueOfflineReg('RC.CC.1.1', hdr, rowBodyBase, payload);
      showToast('📱 Sin internet: RC.CC.1.1 guardado en celular para auto-envío.');
    } else showToast('Error guardando RC.CC.1.1: ' + err.message, true);
  } finally {
    btn.disabled = false; btn.textContent = '💾 Guardar Muestreo'; renderBottomNav();
  }
}
function buildCc11ExcelHtml() {
  const hdr = getSharedHdr();
  const rows = STATE.loteRows || [];
  let sumBol = 0, sumMue = 0, sumPct = 0;
  const body = rows.map(r => {
    const dp = r.datos_payload || {};
    const b = Number(dp.bolsas)||0, bm = Number(dp.bolsas_muestra)||0, tp = Number(dp.total_pct)||0, tl = tp - 10;
    sumBol += b; sumMue += bm; sumPct += tp;
    return `<tr>
      <td>${fmtDateLatam(dp.fecha || r.fecha_registro)}</td>
      <td class="num"><b>${dp.cp_numero || r.planilla}</b></td>
      <td class="num">${b}</td><td class="num">${bm}</td>
      <td class="num">${dp.m1||0}</td><td class="num">${dp.m2||0}</td><td class="num">${dp.m3||0}</td><td class="num">${dp.m4||0}</td>
      <td class="num"><b>${fmtNum(tp,1)}</b></td><td class="num">${fmtNum(tl,1)}</td>
      <td>${dp.proveedor || ''}</td><td>${dp.responsable_control || 'Elmo F. Espinoza Trujillo'}</td><td>${dp.observaciones || ''}</td>
    </tr>`;
  }).join('');
  const avg = rows.length ? (sumPct / rows.length) : 0;
  return `<table class="cp-sheet">
    <tr><th colspan="3">BENEFICIADORA INGAMA</th><th colspan="7">CONTROL DE CALIDAD % CORTE (CHÍAS) — PPRO-01</th><th colspan="3">RC.CC.1.1 · Rev. 01</th></tr>
    <tr><td colspan="6"><b>Lote Prov.:</b> ${hdr.lote_proveedor || '—'}</td><td colspan="7"><b>Lote Traz.:</b> ${hdr.lote_trazabilidad || '—'} · Tolerancia &lt; 10%</td></tr>
    <tr class="subhead"><th>Fecha</th><th>Nº CP</th><th>Nº Bolsas</th><th>Muestra (10%)</th><th>M1</th><th>M2</th><th>M3</th><th>M4</th><th>Total %</th><th>Tol. &lt;10%</th><th>Proveedor</th><th>Responsable</th><th>Observaciones</th></tr>
    ${body || '<tr><td colspan="13" style="text-align:center; padding:16px;">Sin muestreos cargados</td></tr>'}
    <tr class="tot"><td colspan="2">PROMEDIO / TOTAL (${rows.length})</td><td class="num">${sumBol}</td><td class="num">${sumMue}</td><td colspan="4"></td><td class="num">${fmtNum(avg,2)}%</td><td class="num">${fmtNum(avg-10,2)}</td><td colspan="3"></td></tr>
  </table>`;
}

// ── RC.CC.14 (HUMEDAD MPH ALMACENADA ≤ 25%) ──
function initCc14Defaults() {
  const f = document.getElementById('cc14Fecha');
  if (f && !f.value) f.value = todayISO();
}
function setCc14Mode(m) {
  STATE.cc14Mode = m;
  document.getElementById('btnCc14Rec').classList.toggle('active', m === 'RECEPCION');
  document.getElementById('btnCc14Alm').classList.toggle('active', m === 'ALMACEN');
  document.getElementById('cc14FechaLbl').textContent = m === 'RECEPCION' ? 'Fecha de Recepción' : 'Fecha de Control';
  document.getElementById('cc14FechaSalBox').style.display = m === 'ALMACEN' ? 'block' : 'none';
}
function recalcCc14() {
  const raw = document.getElementById('cc14Humedad').value;
  const h = parseFloat(raw);
  const dic = document.getElementById('cc14Dictamen');
  const al = document.getElementById('cc14Alert');
  if (Number.isFinite(h) && raw !== '') {
    const ok = h <= 25.0;
    dic.textContent = ok ? `✅ ${fmtNum(h, 2)}% — CONFORME (≤ 25.0%)` : `⚠️ ${fmtNum(h, 2)}% — FUERA DE LÍMITE (> 25.0%)`;
    dic.style.color = ok ? '#059669' : '#DC2626';
    if (al) al.style.display = ok ? 'none' : 'block';
  } else {
    dic.textContent = 'Ingresa % Humedad';
    dic.style.color = '';
    if (al) al.style.display = 'none';
  }
  const rows = STATE.loteRows || [];
  const recs = rows.filter(r => ((r.datos_payload && r.datos_payload.modo) || 'RECEPCION') === 'RECEPCION');
  const alms = rows.filter(r => (r.datos_payload && r.datos_payload.modo) === 'ALMACEN');
  const avgR = recs.length ? recs.reduce((a, r) => a + (Number(r.datos_payload.humedad_pct)||0), 0) / recs.length : null;
  const avgA = alms.length ? alms.reduce((a, r) => a + (Number(r.datos_payload.humedad_pct)||0), 0) / alms.length : null;
  const lastSal = [...alms].reverse().find(r => r.datos_payload && r.datos_payload.fecha_salida);
  document.getElementById('cc14AvgRec').textContent = avgR !== null ? `${fmtNum(avgR, 2)}%` : '—';
  document.getElementById('cc14AvgAlm').textContent = avgA !== null ? `${fmtNum(avgA, 2)}%` : '—';
  document.getElementById('cc14LastSal').textContent = lastSal ? `${fmtNum(lastSal.datos_payload.humedad_pct, 1)}%` : '—';
  return Number.isFinite(h) ? h : null;
}
function renderCc14List() {
  const box = document.getElementById('cc14RowsList');
  const cnt = document.getElementById('cc14Count');
  if (!box) return;
  if (cnt) cnt.textContent = STATE.loteRows.length;
  if (!STATE.loteRows.length) { box.innerHTML = 'Sin controles de humedad en este lote.'; return; }
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const synced = r.estado_drive === 'SINCRONIZADO';
    const h = Number(dp.humedad_pct) || 0;
    const ok = h <= 25;
    const isRec = (dp.modo || 'RECEPCION') === 'RECEPCION';
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:9px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <span class="chip ${isRec ? 'green' : 'warn'}">${isRec ? '📥 Recepción' : '🌡️ Almacén'}</span>
          <strong>${fmtDateLatam(dp.fecha || r.fecha_registro)}</strong>
          <span class="chip ${ok ? 'green' : 'danger'}">${fmtNum(h, 2)}% H</span>
          <span class="chip ${synced ? 'green' : 'warn'}">${synced ? '✅ Drive' : '⏳ Pend.'}</span>
          <div style="font-size:11.5px; color:var(--ink-muted);">Dep. ${dp.no_deposito || '2'} · ${dp.proveedor || hdrLoteFallback()} ${dp.fecha_salida ? `· Salida: ${fmtDateLatam(dp.fecha_salida)}` : ''} ${dp.observaciones ? `· ${dp.observaciones}` : ''}</div>
        </div>
        <div style="display:flex; gap:6px;">
          <button type="button" class="btn btn-sm btn-outline" onclick="editCc14Row(${i})">✏️</button>
          <button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">${synced ? '🔄' : '☁️'}</button>
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}
function hdrLoteFallback() { return (document.getElementById('shLoteProv').value || '').trim(); }
function editCc14Row(idx) {
  const r = STATE.loteRows[idx];
  if (!r || !r.datos_payload) return;
  const dp = r.datos_payload;
  STATE.editingRowId = r.id;
  STATE.editingRowReg = 'RC.CC.14';
  setCc14Mode(dp.modo || 'RECEPCION');
  document.getElementById('cc14Fecha').value = dp.fecha || r.fecha_registro || todayISO();
  document.getElementById('cc14FechaSalida').value = dp.fecha_salida || '';
  document.getElementById('cc14Humedad').value = dp.humedad_pct ?? '';
  document.getElementById('cc14Deposito').value = dp.no_deposito || '2';
  document.getElementById('cc14Proveedor').value = dp.proveedor || '';
  document.getElementById('cc14Obs').value = dp.observaciones || '';
  loadFirmaFromPayload(dp);
  recalcCc14();
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando RC.CC.14 (${fmtDateLatam(dp.fecha || r.fecha_registro)})`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSaveCc14').textContent = '💾 Actualizar Humedad';
  renderBottomNav();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
async function guardarCc14() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Selecciona o escribe primero el Lote Proveedor arriba', true); toggleSharedHeader(true); return; }
  const h = recalcCc14();
  if (h === null) { showToast('Ingresa el % de Humedad medido', true); return; }
  if (!requireFirmaBeforeSave()) return;
  const fecha = document.getElementById('cc14Fecha').value || todayISO();
  const isEditing = Boolean(STATE.editingRowId && STATE.editingRowReg === 'RC.CC.14');
  const payload = {
    ...hdr,
    responsable_control: STATE.user ? STATE.user.nombre : 'Elmo F. Espinoza Trujillo',
    modo: STATE.cc14Mode,
    fecha,
    fecha_recepcion: STATE.cc14Mode === 'RECEPCION' ? fecha : '',
    fecha_control: STATE.cc14Mode === 'ALMACEN' ? fecha : '',
    fecha_salida: STATE.cc14Mode === 'ALMACEN' ? (document.getElementById('cc14FechaSalida').value || '') : '',
    humedad_pct: h,
    no_deposito: document.getElementById('cc14Deposito').value || '2',
    proveedor: (document.getElementById('cc14Proveedor').value || '').trim() || hdr.lote_proveedor,
    observaciones: (document.getElementById('cc14Obs').value || '').trim(),
    ...buildFirmaMetadata(),
    version_quirurgica: 1,
  };
  const rowBodyBase = {
    codigo_registro: 'RC.CC.14',
    fecha_registro: fecha,
    planilla: STATE.cc14Mode === 'RECEPCION' ? 'HUM-REC' : 'HUM-ALM',
    responsable_control: payload.responsable_control,
    responsable_seguimiento: payload.firma_seguimiento_por || '',
    merma_pct: h,
    cumple_norma: h <= 25.0,
    datos_payload: payload,
    estado_drive: 'PENDIENTE',
    drive_tab_name: hdr.lote_proveedor,
    origen: 'APP_WEB',
  };
  const btn = document.getElementById('btnSaveCc14');
  btn.disabled = true; btn.textContent = '⏳ Guardando...';
  try {
    const loteId = await ensureLoteId(hdr.lote_proveedor, hdr.lote_trazabilidad, hdr.caracteristica);
    let rowId = isEditing ? STATE.editingRowId : null;
    if (isEditing) {
      await sbFetch(`registros_produccion?id=eq.${encodeURIComponent(rowId)}`, { method: 'PATCH', body: JSON.stringify({ ...rowBodyBase, lote_id: loteId }) });
    } else {
      const ins = await sbFetch('registros_produccion', { method: 'POST', headers: { 'Prefer': 'return=representation' }, body: JSON.stringify({ ...rowBodyBase, lote_id: loteId }) });
      rowId = ins && ins[0] ? ins[0].id : null;
    }
    const dRes = await syncRegToDrive('RC.CC.14', payload, rowId);
    showToast(dRes.ok ? `✅ Humedad ${fmtNum(h,2)}% guardada en Supabase + Drive!` : '✅ Guardado en Supabase (Drive pendiente)');
    document.getElementById('cc14Humedad').value = '';
    document.getElementById('cc14Obs').value = '';
    cancelEditRow(true);
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    if (!navigator.onLine || /Failed to fetch|NetworkError/i.test(String(err.message))) {
      enqueueOfflineReg('RC.CC.14', hdr, rowBodyBase, payload);
      showToast('📱 Sin internet: RC.CC.14 guardado en celular.');
    } else showToast('Error guardando RC.CC.14: ' + err.message, true);
  } finally {
    btn.disabled = false; btn.textContent = '💾 Guardar Humedad'; renderBottomNav();
  }
}
function buildCc14ExcelHtml() {
  const hdr = getSharedHdr();
  const rows = STATE.loteRows || [];
  const body = rows.map(r => {
    const dp = r.datos_payload || {};
    const isRec = (dp.modo || 'RECEPCION') === 'RECEPCION';
    const car = String(dp.caracteristica || hdr.caracteristica || 'CON').toUpperCase();
    const h = Number(dp.humedad_pct) || 0;
    return `<tr>
      <td>${isRec ? fmtDateLatam(dp.fecha || r.fecha_registro) : ''}</td>
      <td class="num">${isRec ? fmtNum(h,2) + '%' : ''}</td>
      <td>${dp.proveedor || hdr.lote_proveedor || ''}</td>
      <td class="num">${car === 'ORG' ? 'X' : '0'}</td><td class="num">${car === 'CON' ? 'X' : '0'}</td><td class="num">${car === 'FT' ? 'X' : '0'}</td>
      <td class="num">${dp.no_deposito || '2'}</td>
      <td>${!isRec ? fmtDateLatam(dp.fecha || r.fecha_registro) : ''}</td>
      <td>${!isRec && dp.fecha_salida ? fmtDateLatam(dp.fecha_salida) : ''}</td>
      <td class="num">${!isRec ? fmtNum(h,2) + '%' : ''}</td>
      <td><b>${h <= 25 ? 'CONFORME' : 'ALERTA >25%'}</b></td>
      <td>${dp.observaciones || ''}</td>
    </tr>`;
  }).join('');
  return `<table class="cp-sheet">
    <tr><th colspan="3">BENEFICIADORA INGAMA</th><th colspan="6">CONTROL % DE HUMEDAD DE LA MPH ALMACENADA (PPRO-02 ≤ 25%)</th><th colspan="3">RC.CC.14 · Rev. 02</th></tr>
    <tr><td colspan="6"><b>Resp. Control:</b> ${STATE.user ? STATE.user.nombre : 'Elmo F. Espinoza Trujillo'} ${renderFirmaImgHtml(STATE.currentFirma, '')}</td><td colspan="6"><b>Lote:</b> ${hdr.lote_proveedor || '—'} (${hdr.lote_trazabilidad || '—'})</td></tr>
    <tr class="subhead"><th>Fecha Recep.</th><th>%H Recep.</th><th>Proveedor / Lote</th><th>ORG</th><th>CONV</th><th>FT</th><th>Nº Dep.</th><th>Fecha Control</th><th>Fecha Salida</th><th>%H Control</th><th>Dictamen</th><th>Observaciones</th></tr>
    ${body || '<tr><td colspan="12" style="text-align:center; padding:16px;">Sin controles cargados</td></tr>'}
  </table>`;
}

// ── RC.CC.17 (SANCOCHADO EN AUTOCLAVE — 16 COLUMNAS) ──
function initCc17Defaults() {
  const f = document.getElementById('cc17Fecha');
  if (f && !f.value) f.value = todayISO();
  const h = document.getElementById('cc17Hora');
  if (h && !h.value) {
    const now = new Date();
    h.value = `${String(now.getHours()).padStart(2,'0')}:${String(now.getMinutes()).padStart(2,'0')}`;
  }
  recalcCc17();
}
function recalcCc17() {
  const kgB = parseFloat(document.getElementById('cc17KgBolsa').value) || 0;
  const bIn = parseInt(document.getElementById('cc17BolIn').value, 10) || 0;
  const bOut = parseInt(document.getElementById('cc17BolOut').value, 10) || 0;
  const kgCarga = Math.round(kgB * bIn);
  document.getElementById('cc17KgCarga').value = kgCarga;
  document.getElementById('cc17ResumenCarga').textContent = `${fmtNum(kgCarga, 0)} kg (${bIn} bolsas ing. → ${bOut} sal.)`;
  const acum = (STATE.loteRows || []).reduce((a, r) => a + (Number(r.datos_payload && r.datos_payload.kg_carga) || 0), 0);
  document.getElementById('cc17AcumLote').textContent = `${fmtNum(acum + (STATE.editingRowId ? 0 : kgCarga), 0)} kg`;
  return { kgB, bIn, bOut, kgCarga };
}
function renderCc17List() {
  const box = document.getElementById('cc17RowsList');
  const cnt = document.getElementById('cc17Count');
  if (!box) return;
  if (cnt) cnt.textContent = STATE.loteRows.length;
  if (!STATE.loteRows.length) { box.innerHTML = 'Sin cargas de autoclave en este lote.'; return; }
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const synced = r.estado_drive === 'SINCRONIZADO';
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:9px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <strong style="color:var(--primary);">Plla ${dp.planilla_num || r.planilla}</strong> · ${fmtDateLatam(dp.fecha || r.fecha_registro)} · <b>${dp.hora || ''}</b>
          <span class="chip green">${dp.tipo_almendra || '—'} · ${dp.kg_carga || 0} kg</span>
          <span class="chip ${synced ? 'green' : 'warn'}">${synced ? '✅ Drive' : '⏳ Pend.'}</span>
          <div style="font-size:11.5px; color:var(--ink-muted); font-family:'JetBrains Mono',monospace;">${dp.manometro_dist || '7 bar'} / ${dp.manometro_auto || '4 bar'} · Purga ${dp.num_purga ?? 2} · T: ${dp.tiempo || '—'} · Bolsas ${dp.bolsas_ingreso||0}→${dp.bolsas_salida||0}</div>
        </div>
        <div style="display:flex; gap:6px;">
          <button type="button" class="btn btn-sm btn-outline" onclick="editCc17Row(${i})">✏️</button>
          <button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">${synced ? '🔄' : '☁️'}</button>
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}
function editCc17Row(idx) {
  const r = STATE.loteRows[idx];
  if (!r || !r.datos_payload) return;
  const dp = r.datos_payload;
  STATE.editingRowId = r.id;
  STATE.editingRowReg = 'RC.CC.17';
  document.getElementById('cc17Fecha').value = dp.fecha || r.fecha_registro || todayISO();
  document.getElementById('cc17Plla').value = dp.planilla_num || 1;
  document.getElementById('cc17Hora').value = dp.hora || '';
  document.getElementById('cc17Tipo').value = dp.tipo_almendra || '';
  document.getElementById('cc17KilosPlla').value = dp.kilos_planilla ?? '';
  document.getElementById('cc17HumIn').value = dp.humedad_ingreso ?? '';
  document.getElementById('cc17Corte').value = dp.corte_pct ?? '';
  document.getElementById('cc17ManDist').value = dp.manometro_dist || '7 bar';
  document.getElementById('cc17ManAuto').value = dp.manometro_auto || '4 bar';
  document.getElementById('cc17Purga').value = dp.num_purga ?? 2;
  document.getElementById('cc17Tiempo').value = dp.tiempo || '2:05';
  document.getElementById('cc17KgBolsa').value = dp.kg_por_bolsa ?? 50;
  document.getElementById('cc17BolIn').value = dp.bolsas_ingreso ?? 8;
  document.getElementById('cc17BolOut').value = dp.bolsas_salida ?? 6;
  document.getElementById('cc17Obs').value = dp.observaciones || '';
  loadFirmaFromPayload(dp);
  recalcCc17();
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando RC.CC.17 — Plla ${dp.planilla_num} (${dp.hora || ''})`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSaveCc17').textContent = '💾 Actualizar Carga';
  renderBottomNav();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
async function guardarCc17() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Selecciona o escribe primero el Lote Proveedor arriba', true); toggleSharedHeader(true); return; }
  if (!requireFirmaBeforeSave()) return;
  const c = recalcCc17();
  const fecha = document.getElementById('cc17Fecha').value || todayISO();
  const plla = String(document.getElementById('cc17Plla').value || '1').trim();
  const isEditing = Boolean(STATE.editingRowId && STATE.editingRowReg === 'RC.CC.17');
  const payload = {
    ...hdr,
    responsable_control: STATE.user ? STATE.user.nombre : 'Elmo F. Espinoza Trujillo',
    fecha,
    planilla_num: plla,
    hora: document.getElementById('cc17Hora').value || '',
    tipo_almendra: (document.getElementById('cc17Tipo').value || '').trim(),
    kilos_planilla: parseFloat(document.getElementById('cc17KilosPlla').value) || 0,
    humedad_ingreso: parseFloat(document.getElementById('cc17HumIn').value) || 0,
    corte_pct: parseFloat(document.getElementById('cc17Corte').value) || 0,
    manometro_dist: (document.getElementById('cc17ManDist').value || '7 bar').trim(),
    manometro_auto: (document.getElementById('cc17ManAuto').value || '4 bar').trim(),
    num_purga: parseInt(document.getElementById('cc17Purga').value, 10) || 2,
    tiempo: (document.getElementById('cc17Tiempo').value || '').trim(),
    kg_por_bolsa: c.kgB,
    bolsas_ingreso: c.bIn,
    kg_carga: c.kgCarga,
    bolsas_salida: c.bOut,
    observaciones: (document.getElementById('cc17Obs').value || '').trim(),
    ...buildFirmaMetadata(),
    version_quirurgica: 1,
  };
  const rowBodyBase = {
    codigo_registro: 'RC.CC.17',
    fecha_registro: fecha,
    planilla: `PLLA-${plla}`,
    responsable_control: payload.responsable_control,
    responsable_seguimiento: payload.firma_seguimiento_por || '',
    kilos_entrada: c.kgCarga,
    kilos_salida: c.kgCarga,
    cumple_norma: true,
    datos_payload: payload,
    estado_drive: 'PENDIENTE',
    drive_tab_name: hdr.lote_proveedor,
    origen: 'APP_WEB',
  };
  const btn = document.getElementById('btnSaveCc17');
  btn.disabled = true; btn.textContent = '⏳ Guardando...';
  try {
    const loteId = await ensureLoteId(hdr.lote_proveedor, hdr.lote_trazabilidad, hdr.caracteristica);
    let rowId = isEditing ? STATE.editingRowId : null;
    if (isEditing) {
      await sbFetch(`registros_produccion?id=eq.${encodeURIComponent(rowId)}`, { method: 'PATCH', body: JSON.stringify({ ...rowBodyBase, lote_id: loteId }) });
    } else {
      const ins = await sbFetch('registros_produccion', { method: 'POST', headers: { 'Prefer': 'return=representation' }, body: JSON.stringify({ ...rowBodyBase, lote_id: loteId }) });
      rowId = ins && ins[0] ? ins[0].id : null;
    }
    const dRes = await syncRegToDrive('RC.CC.17', payload, rowId);
    showToast(dRes.ok ? `✅ Carga Autoclave (${c.kgCarga} kg) guardada en Supabase + Drive!` : '✅ Guardada en Supabase (Drive pendiente)');
    const now = new Date();
    document.getElementById('cc17Hora').value = `${String(now.getHours()).padStart(2,'0')}:${String(now.getMinutes()).padStart(2,'0')}`;
    document.getElementById('cc17Obs').value = '';
    cancelEditRow(true);
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    if (!navigator.onLine || /Failed to fetch|NetworkError/i.test(String(err.message))) {
      enqueueOfflineReg('RC.CC.17', hdr, rowBodyBase, payload);
      showToast('📱 Sin internet: Carga RC.CC.17 guardada en celular.');
    } else showToast('Error guardando RC.CC.17: ' + err.message, true);
  } finally {
    btn.disabled = false; btn.textContent = '💾 Guardar Carga Autoclave'; renderBottomNav();
  }
}
function buildCc17ExcelHtml() {
  const hdr = getSharedHdr();
  const rows = STATE.loteRows || [];
  let sumKg = 0, sumIn = 0, sumOut = 0;
  const body = rows.map(r => {
    const dp = r.datos_payload || {};
    sumKg += Number(dp.kg_carga)||0; sumIn += Number(dp.bolsas_ingreso)||0; sumOut += Number(dp.bolsas_salida)||0;
    return `<tr>
      <td>${fmtDateLatam(dp.fecha || r.fecha_registro)}</td>
      <td class="num">${dp.planilla_num || ''}</td>
      <td class="num">${dp.hora || ''}</td>
      <td>${dp.tipo_almendra || ''}</td>
      <td class="num">${fmtNum(dp.kilos_planilla||0,0)}</td>
      <td class="num">${fmtNum(dp.humedad_ingreso||0,2)}%</td>
      <td class="num">${fmtNum(dp.corte_pct||0,1)}%</td>
      <td>${dp.manometro_dist || '7 bar'}</td>
      <td>${dp.manometro_auto || '4 bar'}</td>
      <td class="num">${dp.num_purga ?? 2}</td>
      <td class="num">${dp.tiempo || ''}</td>
      <td class="num">${dp.kg_por_bolsa || 50}</td>
      <td class="num"><b>${dp.kg_carga || 0}</b></td>
      <td class="num">${dp.bolsas_ingreso || 0}</td>
      <td class="num">${dp.bolsas_salida || 0}</td>
      <td>${dp.observaciones || ''}</td>
    </tr>`;
  }).join('');
  return `<table class="cp-sheet">
    <tr><th colspan="4">BENEFICIADORA INGAMA</th><th colspan="9">CONTROL DEL SANCOCHADO DE ALMENDRA EN CÁSCARA (AUTOCLAVE)</th><th colspan="3">RC.CC.17 · Rev. 02</th></tr>
    <tr><td colspan="8"><b>Resp. Control:</b> ${STATE.user ? STATE.user.nombre : 'Elmo F. Espinoza Trujillo'} ${renderFirmaImgHtml(STATE.currentFirma, '')}</td><td colspan="8"><b>Lote:</b> ${hdr.lote_proveedor || '—'} (${hdr.lote_trazabilidad || '—'})</td></tr>
    <tr class="subhead"><th>FECHA</th><th>Plla</th><th>Hora</th><th>Tipo</th><th>Kilos</th><th>%H Ing.</th><th>% Corte</th><th>Man. Dist.</th><th>Man. Auto.</th><th>Purga</th><th>Tiempo</th><th>Kg/Bolsa</th><th>Kg Carga</th><th>Bol. Ing.</th><th>Bol. Sal.</th><th>Obs.</th></tr>
    ${body || '<tr><td colspan="16" style="text-align:center; padding:16px;">Sin cargas registradas</td></tr>'}
    <tr class="tot"><td colspan="12">TOTAL CARGAS (${rows.length})</td><td class="num">${fmtNum(sumKg,0)}</td><td class="num">${sumIn}</td><td class="num">${sumOut}</td><td></td></tr>
  </table>`;
}

function downloadCurrentExcel() {
  const doc = `
    <html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:x="urn:schemas-microsoft-com:office:excel" xmlns="http://www.w3.org/TR/REC-html40">
    <head><meta charset="UTF-8"><!--[if gte mso 9]><xml><x:ExcelWorkbook><x:ExcelWorksheets><x:ExcelWorksheet><x:Name>${STATE.excelExportSheetName}</x:Name><x:WorksheetOptions><x:DisplayGridlines/></x:WorksheetOptions></x:ExcelWorksheet></x:ExcelWorksheets></x:ExcelWorkbook></xml><![endif]--></head>
    <body>${STATE.excelExportHtml}</body></html>`;
  const blob = new Blob([doc], { type: 'application/vnd.ms-excel;charset=utf-8;' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = STATE.excelExportFilename;
  a.click();
}

// ── PWA: Service Worker + Botón de Instalación en Celular / PC ──
let deferredInstallPrompt = null;
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(() => {});
  });
}
window.addEventListener('beforeinstallprompt', (e) => {
  e.preventDefault();
  deferredInstallPrompt = e;
  const btn = document.getElementById('btnInstallPwa');
  if (btn) btn.style.display = 'inline-flex';
});
async function installPwaApp() {
  if (!deferredInstallPrompt) {
    showToast('Usa el menú del navegador → "Agregar a pantalla de inicio"');
    return;
  }
  deferredInstallPrompt.prompt();
  const { outcome } = await deferredInstallPrompt.userChoice;
  if (outcome === 'accepted') {
    showToast('✅ INGAMA Planta instalada en tu celular');
    const btn = document.getElementById('btnInstallPwa');
    if (btn) btn.style.display = 'none';
  }
  deferredInstallPrompt = null;
}

// Restaurar sesión activa
const saved = localStorage.getItem(SESSION_KEY);
if (saved) {
  try {
    STATE.user = JSON.parse(saved);
    if (STATE.user && STATE.user.ok) enterApp();
  } catch (_) {}
}
