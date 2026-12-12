// ═══════════════════════════════════════════════════════════
// 4) LÓGICA QUIRÚRGICA RC.PD.07 (3 PARTES: INGRESO AUTO 06 → SALIDA SANCOCHADO → SALDOS)
// ═══════════════════════════════════════════════════════════
STATE.pd07Ingresos06 = [];

async function loadPd07IngresosFrom06() {
  const lp = (document.getElementById('shLoteProv').value || '').trim();
  if (!lp) {
    STATE.pd07Ingresos06 = [];
    renderPd07IngresosTable();
    recalcPd07();
    return;
  }
  try {
    const rows = await sbFetch(`registros_produccion?select=id,fecha_registro,datos_payload&codigo_registro=eq.RC.PD.06&drive_tab_name=eq.${encodeURIComponent(lp)}&order=created_at.asc`);
    STATE.pd07Ingresos06 = (rows || []).map(r => {
      const dp = r.datos_payload || {};
      const large = Number((dp.large || {}).kg) || 0;
      const medium = Number((dp.medium || {}).kg) || 0;
      const midget = Number((dp.midget || {}).kg) || 0;
      const tiny = Number((dp.tiny || {}).kg) || 0;
      return {
        fecha: dp.fecha_salida || r.fecha_registro || '',
        large, medium, midget, tiny,
        total: large + medium + midget + tiny,
      };
    });
  } catch (_) {
    STATE.pd07Ingresos06 = [];
  }
  renderPd07IngresosTable();
  recalcPd07();
}

function renderPd07IngresosTable() {
  const box = document.getElementById('pd07IngresosTableBox');
  const cnt = document.getElementById('pd07IngCount');
  if (cnt) cnt.textContent = `${STATE.pd07Ingresos06.length} ingreso${STATE.pd07Ingresos06.length === 1 ? '' : 's'}`;
  if (!box) return;
  if (!STATE.pd07Ingresos06.length) {
    box.innerHTML = '<div style="font-size:12.5px; color:var(--ink-muted); padding:6px 0;">Aún no hay salidas registradas en <b>RC.PD.06</b> para este lote. Cuando guardes en RC.PD.06 aparecerán aquí automáticamente.</div>';
    return;
  }
  let sL = 0, sM = 0, sD = 0, sT = 0, sTot = 0;
  const rowsHtml = STATE.pd07Ingresos06.map(r => {
    sL += r.large; sM += r.medium; sD += r.midget; sT += r.tiny; sTot += r.total;
    return `<tr>
      <td style="text-align:center;">${fmtDateLatam(r.fecha)}</td>
      <td style="text-align:right; font-family:'JetBrains Mono',monospace;">${r.large ? fmtNum(r.large, 0) : '—'}</td>
      <td style="text-align:right; font-family:'JetBrains Mono',monospace;">${r.medium ? fmtNum(r.medium, 0) : '—'}</td>
      <td style="text-align:right; font-family:'JetBrains Mono',monospace;">${r.midget ? fmtNum(r.midget, 0) : '—'}</td>
      <td style="text-align:right; font-family:'JetBrains Mono',monospace;">${r.tiny ? fmtNum(r.tiny, 0) : '—'}</td>
      <td style="text-align:right; font-family:'JetBrains Mono',monospace; font-weight:800;">${fmtNum(r.total, 0)}</td>
    </tr>`;
  }).join('');

  box.innerHTML = `
    <div style="overflow-x:auto;">
      <table style="width:100%; border-collapse:collapse; font-size:12px;">
        <thead>
          <tr style="background:var(--bg-soft); border-bottom:1.5px solid var(--border-strong);">
            <th style="padding:6px 5px; text-align:center;">Fecha Ing.</th>
            <th style="padding:6px 5px; text-align:right;">LARGE</th>
            <th style="padding:6px 5px; text-align:right;">MEDIUM</th>
            <th style="padding:6px 5px; text-align:right;">MIDGET</th>
            <th style="padding:6px 5px; text-align:right;">TINY</th>
            <th style="padding:6px 5px; text-align:right;">TOTAL Kg</th>
          </tr>
        </thead>
        <tbody>
          ${rowsHtml}
          <tr style="background:var(--primary-soft); border-top:2px solid var(--primary); font-weight:800;">
            <td style="padding:6px 5px; text-align:center;">TOTAL 06</td>
            <td style="padding:6px 5px; text-align:right; font-family:'JetBrains Mono',monospace;">${fmtNum(sL, 0)}</td>
            <td style="padding:6px 5px; text-align:right; font-family:'JetBrains Mono',monospace;">${fmtNum(sM, 0)}</td>
            <td style="padding:6px 5px; text-align:right; font-family:'JetBrains Mono',monospace;">${fmtNum(sD, 0)}</td>
            <td style="padding:6px 5px; text-align:right; font-family:'JetBrains Mono',monospace;">${fmtNum(sT, 0)}</td>
            <td style="padding:6px 5px; text-align:right; font-family:'JetBrains Mono',monospace; color:var(--primary);">${fmtNum(sTot, 0)}</td>
          </tr>
        </tbody>
      </table>
    </div>`;
}

function buildPd07OutCalibresInputs() {
  const box = document.getElementById('pd07OutCalibres');
  if (!box) return;
  box.innerHTML = CALIBRES_4.map(cal => `
    <div class="cal-box">
      <div class="cal-head">
        <span>${cal.label}</span>
        <span class="cal-calc" id="pd07Disp_${cal.key}" title="Saldo disponible en depósito">Disp: 0 kg</span>
      </div>
      <div class="field" style="margin-bottom:6px;">
        <label>Salida Sancoch. (Kg)</label>
        <input type="number" step="0.1" id="pd07Out_${cal.key}_kg" placeholder="0" oninput="recalcPd07()">
      </div>
      <div class="form-grid" style="grid-template-columns:1fr 1fr 1fr; gap:5px;">
        <div class="field"><label>%H</label><input type="number" step="0.1" id="pd07Out_${cal.key}_h" placeholder="5.8"></div>
        <div class="field"><label>%Corte</label><input type="number" step="0.1" id="pd07Out_${cal.key}_c" placeholder="4.0"></div>
        <div class="field"><label>Peso de Caja</label><input type="number" step="0.1" id="pd07Out_${cal.key}_p" placeholder="22"></div>
      </div>
    </div>`).join('');
}

function computePd07Saldos() {
  const ingSum = { large: 0, medium: 0, midget: 0, tiny: 0, total: 0 };
  const outSum = { large: 0, medium: 0, midget: 0, tiny: 0, total: 0 };
  let maxPlla = 0;

  // Parte 1: Ingresos automáticos desde RC.PD.06
  (STATE.pd07Ingresos06 || []).forEach(r => {
    ingSum.large += Number(r.large) || 0;
    ingSum.medium += Number(r.medium) || 0;
    ingSum.midget += Number(r.midget) || 0;
    ingSum.tiny += Number(r.tiny) || 0;
  });
  ingSum.total = ingSum.large + ingSum.medium + ingSum.midget + ingSum.tiny;

  // Parte 2: Salidas a Sancochado ya registradas en RC.PD.07
  (STATE.loteRows || []).forEach(r => {
    const dp = r.datos_payload || {};
    if (dp.tipo_mov === 'INGRESO') return; // ignorar legados manuales para no duplicar con 06
    if (dp.n_plla && Number(dp.n_plla) > maxPlla) maxPlla = Number(dp.n_plla);
    if (STATE.editingRowId && r.id === STATE.editingRowId) return;
    const sal = dp.salida || {};
    CALIBRES_4.forEach(c => {
      outSum[c.key] += Number((sal[c.key] || {}).kg) || 0;
    });
  });
  outSum.total = outSum.large + outSum.medium + outSum.midget + outSum.tiny;

  const saldos = {
    large: ingSum.large - outSum.large,
    medium: ingSum.medium - outSum.medium,
    midget: ingSum.midget - outSum.midget,
    tiny: ingSum.tiny - outSum.tiny,
    total: ingSum.total - outSum.total,
  };
  return { ingSum, outSum, saldos, nextPlla: maxPlla + 1 };
}

function editPd07(idx) {
  const r = STATE.loteRows[idx];
  if (!r) return;
  const dp = r.datos_payload || {};
  STATE.editingRowId = r.id;
  STATE.editingRowReg = 'RC.PD.07';
  document.getElementById('pd07FechaOut').value = dp.fecha || r.fecha_registro || todayISO();
  document.getElementById('pd07Plla').value = dp.n_plla ?? 1;
  const sal = dp.salida || {};
  CALIBRES_4.forEach(c => {
    const d = sal[c.key] || {};
    document.getElementById(`pd07Out_${c.key}_kg`).value = (d.kg && Number(d.kg) > 0) ? d.kg : '';
    document.getElementById(`pd07Out_${c.key}_h`).value = d.h ?? '';
    document.getElementById(`pd07Out_${c.key}_c`).value = d.corte ?? '';
    document.getElementById(`pd07Out_${c.key}_p`).value = d.caja ?? '';
  });
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando Planilla #${dp.n_plla ?? ''} (${fmtDateLatam(dp.fecha || r.fecha_registro)}) de RC.PD.07`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSavePd07').textContent = '💾 Actualizar Planilla';
  loadFirmaFromPayload(dp);
  recalcPd07();
  window.scrollTo({ top: 0, behavior: 'smooth' });
  showToast(`✏️ Planilla #${dp.n_plla ?? ''} cargada para editar`);
}

function recalcPd07() {
  const { ingSum, saldos } = computePd07Saldos();

  // Tira superior de Parte 3 (Saldos actuales en depósito)
  const setTxt = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
  setTxt('sdLarge', fmtNum(saldos.large, 0));
  setTxt('sdMedium', fmtNum(saldos.medium, 0));
  setTxt('sdMidget', fmtNum(saldos.midget, 0));
  setTxt('sdTiny', fmtNum(saldos.tiny, 0));
  setTxt('sdTotal', `${fmtNum(saldos.total, 0)} kg`);

  // Disponible en vivo por cada calibre descontando lo que se está escribiendo ahora
  let totNow = 0;
  CALIBRES_4.forEach(c => {
    const inp = document.getElementById(`pd07Out_${c.key}_kg`);
    const kg = parseFloat(inp && inp.value) || 0;
    totNow += kg;
    const dispEl = document.getElementById(`pd07Disp_${c.key}`);
    if (dispEl) {
      const rem = saldos[c.key] - kg;
      dispEl.textContent = `Disp: ${fmtNum(rem, 0)} kg`;
      dispEl.style.color = rem < -0.01 ? '#DC2626' : (rem === 0 ? '#059669' : 'var(--primary)');
    }
  });

  const saldoProy = saldos.total - totNow;
  const mermaPct = ingSum.total > 0 ? ((saldoProy * 100) / ingSum.total) : 0;
  setTxt('pd07TotalLbl', 'TOTAL SALIDA A SANCOCHADO (ESTA PLANILLA)');
  setTxt('pd07TotalVal', `${fmtNum(totNow, 1)} kg`);
  setTxt('pd07SaldoProy', `${fmtNum(saldoProy, 1)} kg (${fmtNum(mermaPct, 2)}% del ingreso)`);
}

async function guardarPd07() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Selecciona el Lote Proveedor arriba', true); toggleSharedHeader(true); return; }

  const fecha = document.getElementById('pd07FechaOut').value || todayISO();
  const plla = parseInt(document.getElementById('pd07Plla').value, 10) || 1;
  const salida = { large: {}, medium: {}, midget: {}, tiny: {} };
  let totOut = 0;
  CALIBRES_4.forEach(c => {
    const kg = parseFloat(document.getElementById(`pd07Out_${c.key}_kg`).value) || 0;
    const h = parseFloat(document.getElementById(`pd07Out_${c.key}_h`).value) || null;
    const corte = parseFloat(document.getElementById(`pd07Out_${c.key}_c`).value) || null;
    const cajaRaw = parseFloat(document.getElementById(`pd07Out_${c.key}_p`).value);
    const caja = !Number.isNaN(cajaRaw) && cajaRaw > 0 ? cajaRaw : (kg > 0 ? 22 : null);
    salida[c.key] = { kg, h, corte, caja };
    totOut += kg;
  });
  if (totOut <= 0) { showToast('Ingresa kilos de salida a sancochado en al menos un calibre', true); return; }
  if (!requireFirmaBeforeSave()) return;

  const isEditing = Boolean(STATE.editingRowId && STATE.editingRowReg === 'RC.PD.07');
  const payload = {
    ...hdr,
    tipo_mov: 'SALIDA',
    n_plla: plla,
    fecha,
    ingreso: { large: 0, medium: 0, midget: 0, tiny: 0 },
    salida,
    totIn: 0,
    totOut,
    ...buildFirmaMetadata(),
    version_quirurgica: 2,
  };
  const rowBodyBase = {
    codigo_registro: 'RC.PD.07',
    fecha_registro: fecha,
    planilla: `PLLA ${plla}`,
    responsable_control: hdr.responsable_control || STATE.user.nombre,
    responsable_seguimiento: STATE.user.nombre,
    kilos_entrada: null,
    kilos_salida: totOut,
    datos_payload: payload,
    estado_drive: 'PENDIENTE',
    drive_tab_name: hdr.lote_proveedor,
    origen: 'APP_WEB',
  };

  const btn = document.getElementById('btnSavePd07');
  btn.disabled = true; btn.textContent = isEditing ? '⏳ Actualizando...' : '⏳ Guardando...';
  try {
    const loteId = await ensureLoteId(hdr.lote_proveedor, hdr.lote_trazabilidad, hdr.caracteristica, null);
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
    const driveRes = await syncRegToDrive('RC.PD.07', payload, rowId);
    if (driveRes.ok) {
      showToast(isEditing ? `✅ PLLA ${plla} actualizada en Supabase + Drive!` : `✅ PLLA ${plla} guardada en Supabase + Drive!`);
    } else {
      showToast(isEditing ? `✅ PLLA ${plla} actualizada en Supabase (Drive pendiente)` : `✅ PLLA ${plla} guardada en Supabase (Drive pendiente)`);
    }
    cancelEditRow(true);
    CALIBRES_4.forEach(c => {
      document.getElementById(`pd07Out_${c.key}_kg`).value = '';
      document.getElementById(`pd07Out_${c.key}_h`).value = '';
      document.getElementById(`pd07Out_${c.key}_c`).value = '';
      document.getElementById(`pd07Out_${c.key}_p`).value = '';
    });
    toggleSharedHeader(false);
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    if (!isEditing && (!navigator.onLine || /Failed to fetch|NetworkError|Load failed/i.test(String(err.message)))) {
      enqueueOfflineReg('RC.PD.07', hdr, rowBodyBase, payload);
      showToast(`📱 Sin internet: PLLA ${plla} RC.PD.07 guardada en el celular.`);
      CALIBRES_4.forEach(c => { document.getElementById(`pd07Out_${c.key}_kg`).value = ''; });
      clearCurrentFirma();
    } else {
      showToast('Error: ' + err.message, true);
    }
  } finally {
    btn.disabled = false; btn.textContent = (STATE.editingRowId && STATE.editingRowReg === 'RC.PD.07') ? '💾 Actualizar Planilla' : '💾 Guardar Planilla a Sancochado';
  }
}

function renderPd07List() {
  const { nextPlla } = computePd07Saldos();
  if (!(STATE.editingRowId && STATE.editingRowReg === 'RC.PD.07')) {
    const pEl = document.getElementById('pd07Plla');
    if (pEl) pEl.value = nextPlla;
  }
  const salidasOnly = (STATE.loteRows || []).filter(r => (r.datos_payload || {}).tipo_mov !== 'INGRESO');
  document.getElementById('pd07Count').textContent = salidasOnly.length;
  const box = document.getElementById('pd07RowsList');
  if (!salidasOnly.length) { box.innerHTML = 'Sin planillas de sancochado registradas para este lote.'; return; }
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    if (dp.tipo_mov === 'INGRESO') return '';
    const synced = r.estado_drive === 'SINCRONIZADO';
    const sal = dp.salida || {};
    const detalle = CALIBRES_4
      .map(c => ({ lbl: c.label, kg: Number((sal[c.key] || {}).kg) || 0 }))
      .filter(x => x.kg > 0)
      .map(x => `${x.lbl}: ${fmtNum(x.kg, 0)}`)
      .join(' · ');
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <span class="chip" style="background:#DBEAFE; color:#1E40AF;">📤 PLLA ${dp.n_plla ?? ''}</span>
          · <strong>${fmtDateLatam(dp.fecha || r.fecha_registro)}</strong>
          <span style="font-family:'JetBrains Mono',monospace; font-size:12px; margin-left:6px;">
            <b>${fmtNum(r.kilos_salida, 0)} kg</b>
          </span>
          <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
          ${detalle ? `<div style="font-size:11px; color:var(--ink-muted); margin-top:2px; font-family:'JetBrains Mono',monospace;">${detalle}</div>` : ''}
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn btn-sm btn-outline" onclick="editPd07(${i})">✏️ Editar</button>
          ${!synced ? `<button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">☁️ Drive</button>` : ''}
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}
