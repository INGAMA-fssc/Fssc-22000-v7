// ═══════════════════════════════════════════════════════════
// 3B) LÓGICA QUIRÚRGICA RC.PD.06 (SALIDA DE CILINDROS → DEPÓSITOS D-01..D-09)
// ═══════════════════════════════════════════════════════════
STATE.pd06Corridas05 = [];
STATE.pd06LinkedPd05Id = null;
STATE.pd06LinkedProcNum = null;

async function loadPd06CorridasPicker() {
  const sel = document.getElementById('pd06CorridaPicker');
  if (!sel) return;
  const lp = (document.getElementById('shLoteProv').value || '').trim();
  if (!lp) { sel.innerHTML = '<option value="">Selecciona un lote arriba primero</option>'; return; }
  try {
    const rows = await sbFetch(`registros_produccion?select=*&codigo_registro=eq.RC.PD.05&drive_tab_name=eq.${encodeURIComponent(lp)}&order=created_at.asc`);
    STATE.pd06Corridas05 = (rows || []).sort((a, b) => (Number((a.datos_payload || {}).proceso_numero) || 999) - (Number((b.datos_payload || {}).proceso_numero) || 999));
    sel.innerHTML = '<option value="">— Vincular con corrida de RC.PD.05 (auto-refleja salidas y mermas) —</option>' +
      STATE.pd06Corridas05.map((r, i) => {
        const dp = r.datos_payload || {};
        const procN = dp.proceso_numero ?? (i + 1);
        const yaTieneSal = (Number(r.kilos_salida) || 0) > 0;
        return `<option value="${i}">Corrida #${procN} (${fmtDateLatam(dp.fecha_salida || r.fecha_registro)}) · Ing: ${fmtNum(r.kilos_entrada, 0)} kg · ${yaTieneSal ? `Bueno: ${fmtNum(r.kilos_salida, 0)} kg ✅` : 'Pendiente salida'}</option>`;
      }).join('');
    if (STATE.pd06LinkedPd05Id) {
      const idx = STATE.pd06Corridas05.findIndex(r => r.id === STATE.pd06LinkedPd05Id);
      if (idx >= 0) sel.value = String(idx);
    }
  } catch (_) {}
}

function onPickPd06Corrida(idxStr) {
  if (idxStr === '') {
    STATE.pd06LinkedPd05Id = null;
    STATE.pd06LinkedProcNum = null;
    return;
  }
  const r = STATE.pd06Corridas05[Number(idxStr)];
  if (!r) return;
  const dp = r.datos_payload || {};
  const m = dp.metricas || {};
  STATE.pd06LinkedPd05Id = r.id;
  STATE.pd06LinkedProcNum = dp.proceso_numero ?? (Number(idxStr) + 1);
  document.getElementById('pd06FechaIn').value = dp.fecha_salida || r.fecha_registro || todayISO();
  document.getElementById('pd06FechaSal').value = dp.fecha_salida || r.fecha_registro || todayISO();
  document.getElementById('pd06IngresoRef').value = Number(r.kilos_entrada) || 0;
  if (m.negra) document.getElementById('pd06Podrida').value = m.negra;
  if (m.humedadKg) document.getElementById('pd06MermaHum').value = m.humedadKg;
  recalcPd06();
  showToast(`✅ Corrida #${STATE.pd06LinkedProcNum} vinculada (al guardar se reflejará en RC.PD.05)`);
}

function getPd06FormValues() {
  const g = (id) => document.getElementById(id);
  const f = (id) => parseFloat((g(id) || {}).value) || 0;
  const s = (id) => ((g(id) || {}).value || '').trim();
  const large = { kg: f('pd06LargeKg'), h: f('pd06LargeH'), dep: s('pd06LargeDep') || 'D-01' };
  const medium = { kg: f('pd06MediumKg'), h: f('pd06MediumH'), dep: s('pd06MediumDep') || 'D-02' };
  const midget = { kg: f('pd06MidgetKg'), h: f('pd06MidgetH'), dep: s('pd06MidgetDep') || 'D-03' };
  const tiny = { kg: f('pd06TinyKg'), h: f('pd06TinyH'), dep: s('pd06TinyDep') || 'D-04' };
  const podrida = f('pd06Podrida');
  const tierraOmbl = f('pd06TierraOmbl');
  const tierraCil = f('pd06TierraCil');
  const mermaHum = f('pd06MermaHum');
  const ingresoRef = f('pd06IngresoRef');
  const subBueno = Number((large.kg + medium.kg + midget.kg + tiny.kg).toFixed(2));
  const totMermas = Number((podrida + tierraOmbl + tierraCil + mermaHum).toFixed(2));
  const totalKg = Number((subBueno + totMermas).toFixed(2));
  return {
    fecha_ingreso: s('pd06FechaIn') || todayISO(),
    fecha_salida: s('pd06FechaSal') || todayISO(),
    hora_salida: s('pd06HoraSal') || '',
    ingreso_ref: ingresoRef,
    large, medium, midget, tiny,
    podrida, tierraOmbl, tierraCil, mermaHum,
    subBueno, totMermas, totalKg,
  };
}

function autoCalcHumedadPd06() {
  const v = getPd06FormValues();
  if (v.ingreso_ref <= 0) { showToast('Ingresa o vincula el Ingreso Cilindro (Kg) arriba', true); return; }
  const hum = Math.max(0, Number((v.ingreso_ref - v.subBueno - v.podrida - v.tierraOmbl - v.tierraCil).toFixed(2)));
  document.getElementById('pd06MermaHum').value = hum;
  recalcPd06();
}

function recalcPd06() {
  const v = getPd06FormValues();
  document.getElementById('pd06SubBueno').textContent = `${fmtNum(v.subBueno, 2)} kg`;
  document.getElementById('pd06TotMermas').textContent = `${fmtNum(v.totMermas, 2)} kg`;
  document.getElementById('pd06TotalKg').textContent = `${fmtNum(v.totalKg, 2)} kg`;
  const diffEl = document.getElementById('pd06DiffRef');
  if (diffEl) {
    if (v.ingreso_ref > 0) {
      const diff = Number((v.ingreso_ref - v.totalKg).toFixed(2));
      diffEl.textContent = Math.abs(diff) < 0.01 ? '0,00 kg ✅ Cuadrado con RC.PD.05' : `${fmtNum(diff, 2)} kg`;
    } else {
      diffEl.textContent = '—';
    }
  }
}

function editPd06(idx) {
  const r = STATE.loteRows[idx];
  if (!r) return;
  const dp = r.datos_payload || {};
  STATE.editingRowId = r.id;
  STATE.editingRowReg = 'RC.PD.06';
  STATE.pd06LinkedPd05Id = dp.pd05_row_id || null;
  STATE.pd06LinkedProcNum = dp.proceso_numero || null;
  const picker = document.getElementById('pd06CorridaPicker');
  if (picker && STATE.pd06LinkedPd05Id) {
    const pIdx = STATE.pd06Corridas05.findIndex(c => c.id === STATE.pd06LinkedPd05Id);
    if (pIdx >= 0) picker.value = String(pIdx);
  }
  document.getElementById('pd06FechaIn').value = dp.fecha_ingreso || r.fecha_registro || todayISO();
  document.getElementById('pd06FechaSal').value = dp.fecha_salida || r.fecha_registro || todayISO();
  document.getElementById('pd06HoraSal').value = dp.hora_salida || '';
  document.getElementById('pd06IngresoRef').value = dp.ingreso_ref || '';
  document.getElementById('pd06LargeKg').value = (dp.large && dp.large.kg) || '';
  document.getElementById('pd06LargeH').value = (dp.large && dp.large.h) ?? 12;
  document.getElementById('pd06LargeDep').value = (dp.large && dp.large.dep) || 'D-01';
  document.getElementById('pd06MediumKg').value = (dp.medium && dp.medium.kg) || '';
  document.getElementById('pd06MediumH').value = (dp.medium && dp.medium.h) ?? 12;
  document.getElementById('pd06MediumDep').value = (dp.medium && dp.medium.dep) || 'D-02';
  document.getElementById('pd06MidgetKg').value = (dp.midget && dp.midget.kg) || '';
  document.getElementById('pd06MidgetH').value = (dp.midget && dp.midget.h) ?? 12;
  document.getElementById('pd06MidgetDep').value = (dp.midget && dp.midget.dep) || 'D-03';
  document.getElementById('pd06TinyKg').value = (dp.tiny && dp.tiny.kg) || '';
  document.getElementById('pd06TinyH').value = (dp.tiny && dp.tiny.h) ?? 12;
  document.getElementById('pd06TinyDep').value = (dp.tiny && dp.tiny.dep) || 'D-04';
  document.getElementById('pd06Podrida').value = (dp.podrida && Number(dp.podrida) > 0) ? dp.podrida : '';
  document.getElementById('pd06TierraOmbl').value = (dp.tierraOmbl && Number(dp.tierraOmbl) > 0) ? dp.tierraOmbl : '';
  document.getElementById('pd06TierraCil').value = (dp.tierraCil && Number(dp.tierraCil) > 0) ? dp.tierraCil : '';
  document.getElementById('pd06MermaHum').value = (dp.mermaHum && Number(dp.mermaHum) > 0) ? dp.mermaHum : '';
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando Salida (${fmtDateLatam(dp.fecha_salida || r.fecha_registro)}) de RC.PD.06`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSavePd06').textContent = '💾 Actualizar Salida';
  loadFirmaFromPayload(dp);
  recalcPd06();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function resolveTargetPd05ForPd06(v, isEditing) {
  const list = STATE.pd06Corridas05 || [];
  if (!list.length) return null;
  if (STATE.pd06LinkedPd05Id) {
    const exact = list.find(r => r.id === STATE.pd06LinkedPd05Id);
    if (exact) return exact;
  }
  if (v.ingreso_ref > 0) {
    const byKg = list.find(r => Math.abs((Number(r.kilos_entrada) || 0) - v.ingreso_ref) < 0.5 && (Number(r.kilos_salida) || 0) <= 0);
    if (byKg) return byKg;
  }
  const slotIdx = isEditing
    ? STATE.loteRows.findIndex(r => r.id === STATE.editingRowId)
    : STATE.loteRows.length;
  if (slotIdx >= 0 && list[slotIdx]) return list[slotIdx];
  return null;
}

async function syncPd06OutputsBackToPd05(pd05Row, v) {
  if (!pd05Row || !pd05Row.id) return { ok: false };
  const oldDp = pd05Row.datos_payload || {};
  const oldM = oldDp.metricas || {};
  const totIngreso = Number(pd05Row.kilos_entrada) || Number(oldM.totIngreso) || v.totalKg || 0;
  const pesoBueno = Number(v.subBueno) || 0;
  const negra = Number(v.podrida) || 0;
  const impurezas = Number(((Number(v.tierraOmbl) || 0) + (Number(v.tierraCil) || 0)).toFixed(2));
  const humedadKg = Number(v.mermaHum) || 0;
  const mermaKg = Number((negra + impurezas + humedadKg).toFixed(2));
  const totBalance = Number((pesoBueno + mermaKg).toFixed(2));
  const mermaPct = totIngreso > 0 ? Number(((mermaKg * 100) / totIngreso).toFixed(2)) : 0;
  const pctNegra = totIngreso > 0 ? Number(((negra * 100) / totIngreso).toFixed(2)) : 0;
  const pctImp = totIngreso > 0 ? Number(((impurezas * 100) / totIngreso).toFixed(2)) : 0;
  const pctHum = totIngreso > 0 ? Number(((humedadKg * 100) / totIngreso).toFixed(2)) : 0;
  const faltante = Number((totIngreso - totBalance).toFixed(2));

  const updatedPayload = {
    ...oldDp,
    metricas: {
      ...oldM,
      totIngreso,
      pesoBueno,
      negra,
      impurezas,
      humedadKg,
      mermaKg,
      totBalance,
      mermaPct,
      pctNegra,
      pctImp,
      pctHum,
      faltante,
    },
    synced_from_pd06: true,
  };

  await sbFetch(`registros_produccion?id=eq.${encodeURIComponent(pd05Row.id)}`, {
    method: 'PATCH',
    body: JSON.stringify({
      kilos_salida: pesoBueno,
      merma_kg: mermaKg,
      merma_pct: mermaPct,
      datos_payload: updatedPayload,
      estado_drive: 'PENDIENTE',
    }),
  });

  const driveRes = await syncRegToDrive('RC.PD.05', updatedPayload, pd05Row.id);
  return { ok: true, driveOk: driveRes.ok, procNum: oldDp.proceso_numero || '' };
}

async function guardarPd06() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Selecciona el Lote Proveedor arriba', true); toggleSharedHeader(true); return; }
  const v = getPd06FormValues();
  if (v.subBueno <= 0) { showToast('Ingresa los kilos de al menos un calibre', true); return; }
  if (!requireFirmaBeforeSave()) return;

  const isEditing = Boolean(STATE.editingRowId && STATE.editingRowReg === 'RC.PD.06');
  const targetPd05 = resolveTargetPd05ForPd06(v, isEditing);
  const linkedProcNum = targetPd05 ? ((targetPd05.datos_payload || {}).proceso_numero || null) : (STATE.pd06LinkedProcNum || null);
  const payload = {
    ...hdr,
    ...v,
    pd05_row_id: targetPd05 ? targetPd05.id : (STATE.pd06LinkedPd05Id || null),
    proceso_numero: linkedProcNum,
    ...buildFirmaMetadata(),
    version_quirurgica: 1,
  };
  const existingRow = isEditing ? STATE.loteRows.find(r => r.id === STATE.editingRowId) : null;
  const rowBodyBase = {
    codigo_registro: 'RC.PD.06',
    fecha_registro: v.fecha_salida,
    planilla: (existingRow && existingRow.planilla) ? existingRow.planilla : `SAL-${STATE.loteRows.length + 1}`,
    responsable_control: hdr.responsable_control || STATE.user.nombre,
    responsable_seguimiento: STATE.user.nombre,
    kilos_entrada: v.totalKg,
    kilos_salida: v.subBueno,
    merma_kg: v.totMermas,
    merma_pct: v.totalKg > 0 ? Number(((v.totMermas * 100) / v.totalKg).toFixed(2)) : 0,
    datos_payload: payload,
    estado_drive: 'PENDIENTE',
    drive_tab_name: hdr.lote_proveedor,
    origen: 'APP_WEB',
  };

  const btn = document.getElementById('btnSavePd06');
  btn.disabled = true; btn.textContent = isEditing ? '⏳ Actualizando...' : '⏳ Guardando...';
  try {
    const loteId = await ensureLoteId(hdr.lote_proveedor, hdr.lote_trazabilidad, hdr.caracteristica, hdr.cantidad_kg_lote);
    let rowId = STATE.editingRowId;
    if (isEditing) {
      await sbFetch(`registros_produccion?id=eq.${encodeURIComponent(rowId)}`, {
        method: 'PATCH',
        body: JSON.stringify({ ...rowBodyBase, lote_id: loteId }),
      });
    } else {
      const inserted = await sbFetch('registros_produccion', {
        method: 'POST',
        headers: { 'Prefer': 'return=representation' },
        body: JSON.stringify({ ...rowBodyBase, lote_id: loteId }),
      });
      rowId = inserted && inserted[0] ? inserted[0].id : null;
    }
    const driveRes = await syncRegToDrive('RC.PD.06', payload, rowId);

    // Reflejar automáticamente Salidas y Mermas en la corrida vinculada de RC.PD.05 (Supabase + Drive)
    let pd05SyncMsg = '';
    if (targetPd05) {
      try {
        const res05 = await syncPd06OutputsBackToPd05(targetPd05, v);
        if (res05.ok) {
          pd05SyncMsg = res05.driveOk
            ? ` + RC.PD.05 #${res05.procNum}`
            : ` + RC.PD.05 (Drive 05 pend.)`;
        }
      } catch (_) {
        pd05SyncMsg = ' (aviso: no se pudo actualizar RC.PD.05)';
      }
    }

    // Reflejar automáticamente el ingreso en la Parte 1 de RC.PD.07 en Google Drive
    try {
      const res07 = await syncRegToDrive('RC.PD.07', { ...hdr, ...buildFirmaMetadata() }, null);
      if (res07 && res07.ok) pd05SyncMsg += ' + RC.PD.07';
    } catch (_) {}

    showToast(driveRes.ok ? `✅ RC.PD.06 guardado en Supabase + Drive${pd05SyncMsg}!` : `✅ Guardado en Supabase${pd05SyncMsg} (Drive 06 pendiente)`);
    cancelEditRow(true);
    STATE.pd06LinkedPd05Id = null;
    STATE.pd06LinkedProcNum = null;
    const picker = document.getElementById('pd06CorridaPicker');
    if (picker) picker.value = '';
    ['pd06LargeKg', 'pd06MediumKg', 'pd06MidgetKg', 'pd06TinyKg', 'pd06IngresoRef'].forEach(id => document.getElementById(id).value = '');
    ['pd06Podrida', 'pd06TierraOmbl', 'pd06TierraCil', 'pd06MermaHum'].forEach(id => document.getElementById(id).value = '');
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    showToast('Error guardando RC.PD.06: ' + err.message, true);
  } finally {
    btn.disabled = false; btn.textContent = (STATE.editingRowId && STATE.editingRowReg === 'RC.PD.06') ? '💾 Actualizar Salida' : '💾 Guardar Salida de Cilindro';
  }
}

function renderPd06List() {
  const cnt = document.getElementById('pd06Count');
  if (cnt) cnt.textContent = STATE.loteRows.length;
  const box = document.getElementById('pd06RowsList');
  const totCard = document.getElementById('pd06LotTotalCard');
  const totBody = document.getElementById('pd06LotTotalBody');
  const totCnt = document.getElementById('pd06LotTotalCount');
  if (!box) return;
  if (!STATE.loteRows.length) {
    box.innerHTML = 'Sin salidas de cilindros cargadas para este lote.';
    if (totCard) totCard.style.display = 'none';
    return;
  }

  // Calcular totales acumulados de todo el lote
  const sumCal = { large: 0, medium: 0, midget: 0, tiny: 0 };
  const sumDep = {};
  let sumPodrida = 0, sumTO = 0, sumHum = 0, sumBueno = 0, sumTotal = 0;

  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const synced = r.estado_drive === 'SINCRONIZADO';
    const linkBadge = dp.proceso_numero
      ? `<span class="chip" style="margin-left:4px; background:#DBEAFE; color:#1E40AF;">🔗 RC.PD.05 #${dp.proceso_numero}</span>`
      : '';

    const kL = Number((dp.large || {}).kg) || 0;
    const kM = Number((dp.medium || {}).kg) || 0;
    const kD = Number((dp.midget || {}).kg) || 0;
    const kT = Number((dp.tiny || {}).kg) || 0;
    sumCal.large += kL; sumCal.medium += kM; sumCal.midget += kD; sumCal.tiny += kT;
    [
      { dep: (dp.large || {}).dep || 'D-01', kg: kL },
      { dep: (dp.medium || {}).dep || 'D-02', kg: kM },
      { dep: (dp.midget || {}).dep || 'D-03', kg: kD },
      { dep: (dp.tiny || {}).dep || 'D-04', kg: kT },
    ].forEach(it => { if (it.kg > 0) sumDep[it.dep] = (sumDep[it.dep] || 0) + it.kg; });

    const pod = Number(dp.podrida) || 0;
    const to = (Number(dp.tierraOmbl) || 0) + (Number(dp.tierraCil) || 0);
    const hum = Number(dp.mermaHum) || 0;
    const b = Number(dp.subBueno ?? r.kilos_salida) || (kL + kM + kD + kT);
    const t = Number(dp.totalKg ?? r.kilos_entrada) || (b + pod + to + hum);
    sumPodrida += pod; sumTO += to; sumHum += hum; sumBueno += b; sumTotal += t;

    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <strong>Salida #${i + 1} (${fmtDateLatam(dp.fecha_salida || r.fecha_registro)})</strong>
          <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>${linkBadge}
          <div style="font-size:11.5px; color:var(--ink-muted); font-family:'JetBrains Mono',monospace;">
            Bueno: <b>${fmtNum(b, 1)} kg</b> · Mermas: <b>${fmtNum(dp.totMermas ?? r.merma_kg, 1)} kg</b> · Total: <b>${fmtNum(t, 1)} kg</b>
          </div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn btn-sm btn-outline" onclick="editPd06(${i})">✏️ Editar</button>
          ${!synced ? `<button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">☁️ Drive</button>` : ''}
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');

  if (totCard && totBody) {
    totCard.style.display = 'block';
    if (totCnt) totCnt.textContent = `${STATE.loteRows.length} salida${STATE.loteRows.length === 1 ? '' : 's'}`;
    const depsHtml = Object.keys(sumDep).sort().map(dep =>
      `<span class="chip" style="background:#DCFCE7; color:#166534; font-family:'JetBrains Mono',monospace;">${dep}: <b>${fmtNum(sumDep[dep], 0)} kg</b></span>`
    ).join(' ');
    totBody.innerHTML = `
      <div style="display:grid; grid-template-columns:repeat(4,1fr); gap:6px; margin-bottom:8px; text-align:center;">
        <div style="background:var(--bg-soft); border:1px solid var(--border); border-radius:8px; padding:6px;">
          <div style="font-size:10px; color:var(--ink-muted); font-weight:700;">LARGE</div>
          <div style="font-size:13.5px; font-weight:800; font-family:'JetBrains Mono',monospace;">${fmtNum(sumCal.large, 0)} kg</div>
        </div>
        <div style="background:var(--bg-soft); border:1px solid var(--border); border-radius:8px; padding:6px;">
          <div style="font-size:10px; color:var(--ink-muted); font-weight:700;">MEDIUM</div>
          <div style="font-size:13.5px; font-weight:800; font-family:'JetBrains Mono',monospace;">${fmtNum(sumCal.medium, 0)} kg</div>
        </div>
        <div style="background:var(--bg-soft); border:1px solid var(--border); border-radius:8px; padding:6px;">
          <div style="font-size:10px; color:var(--ink-muted); font-weight:700;">MIDGET</div>
          <div style="font-size:13.5px; font-weight:800; font-family:'JetBrains Mono',monospace;">${fmtNum(sumCal.midget, 0)} kg</div>
        </div>
        <div style="background:var(--bg-soft); border:1px solid var(--border); border-radius:8px; padding:6px;">
          <div style="font-size:10px; color:var(--ink-muted); font-weight:700;">TINY</div>
          <div style="font-size:13.5px; font-weight:800; font-family:'JetBrains Mono',monospace;">${fmtNum(sumCal.tiny, 0)} kg</div>
        </div>
      </div>
      ${depsHtml ? `<div style="display:flex; flex-wrap:wrap; gap:5px; margin-bottom:8px;">${depsHtml}</div>` : ''}
      <div class="resumen-box" style="margin-top:4px;">
        <div class="res-line"><span>Total Almendra Buena (MPS)</span><span class="val" style="color:#86EFAC;">${fmtNum(sumBueno, 0)} kg</span></div>
        <div class="res-line"><span>Podrida (D-Po) · Tierra/Omb.+Cil. (D-TO) · Humedad</span><span class="val">${fmtNum(sumPodrida, 1)} · ${fmtNum(sumTO, 1)} · ${fmtNum(sumHum, 1)} kg</span></div>
        <div class="res-line highlight"><span>TOTAL ACUMULADO DEL LOTE</span><span class="val">${fmtNum(sumTotal, 0)} kg</span></div>
      </div>`;
  }
}
