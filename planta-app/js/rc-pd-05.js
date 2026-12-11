// ═══════════════════════════════════════════════════════════
// 3) LÓGICA QUIRÚRGICA RC.PD.05 (MULTI-CILINDRO POR CALIBRE + SALDOS RC.PD.04)
// ═══════════════════════════════════════════════════════════
STATE.pd05CalCils = { large: [1], medium: [1], mezclada: [1], midget: [1], tiny: [1] };
STATE.pd05AvailBase = { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0 };
STATE.pd05PreservedOutputs = null;

function resetPd05CalCils() {
  STATE.pd05CalCils = { large: [1], medium: [1], mezclada: [1], midget: [1], tiny: [1] };
  STATE.pd05PreservedOutputs = null;
}

function toggleCalibreCilindro(calKey, cilNum) {
  const n = Number(cilNum) || 1;
  const cur = Array.isArray(STATE.pd05CalCils[calKey]) ? [...STATE.pd05CalCils[calKey]] : [1];
  const idx = cur.indexOf(n);
  if (idx >= 0) {
    if (cur.length === 1) {
      showToast('Activa otro cilindro primero si deseas cambiarlo', false);
      return;
    }
    cur.splice(idx, 1);
    STATE.cilData[n][calKey] = { peso: '', h_in: '', h_out: '' };
  } else {
    cur.push(n);
    cur.sort((a, b) => a - b);
  }
  STATE.pd05CalCils[calKey] = cur;
  renderCilInputs();
}

async function refreshPd05AvailableSaldos() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor || typeof computePd04BalancesForLot !== 'function') return;
  try {
    const b = await computePd04BalancesForLot(hdr.lote_proveedor);
    // Si estamos editando una corrida, sumamos de vuelta sus pesos para ver el disponible real
    const base = { ...b.saldos };
    if (STATE.editingRowId && STATE.editingRowReg === 'RC.PD.05') {
      const ed = STATE.loteRows.find(r => r.id === STATE.editingRowId);
      const cils = (ed && ed.datos_payload && ed.datos_payload.cilindros) || {};
      [1, 2, 3].forEach(c => {
        CALIBRES_5.forEach(cal => {
          base[cal.key] += Number((cils[c] && cils[c][cal.key] && cils[c][cal.key].peso) || 0);
        });
      });
    }
    STATE.pd05AvailBase = base;
    renderCilInputs();
  } catch (_) {}
}

function renderCilInputs() {
  const body = document.getElementById('pd05CilBody');
  if (!body) return;
  const rom = { 1: 'I', 2: 'II', 3: 'III' };
  body.innerHTML = CALIBRES_5.map(cal => {
    const activeCils = (Array.isArray(STATE.pd05CalCils[cal.key]) && STATE.pd05CalCils[cal.key].length)
      ? STATE.pd05CalCils[cal.key]
      : [1];
    const usedNow = [1, 2, 3].reduce((a, c) => a + (parseFloat(STATE.cilData[c][cal.key].peso) || 0), 0);
    const disp = (STATE.pd05AvailBase[cal.key] || 0) - usedNow;
    const dispColor = disp < -0.01 ? '#DC2626' : (disp === 0 ? '#059669' : 'var(--primary)');

    const pillsHtml = [1, 2, 3].map(c => {
      const on = activeCils.includes(c);
      return `<button type="button" onclick="toggleCalibreCilindro('${cal.key}', ${c})"
        style="flex:1; padding:5px 4px; font-size:11px; font-weight:800; border-radius:7px; cursor:pointer; border:1.5px solid ${on ? 'var(--primary)' : 'var(--border-strong)'}; background:${on ? 'var(--primary)' : 'var(--bg-soft)'}; color:${on ? '#FFFFFF' : 'var(--ink-muted)'}; transition:all .15s;">
        ${on ? '✓ ' : ''}Cil.${rom[c]}
      </button>`;
    }).join('');

    const cilBlocksHtml = activeCils.map((c, bIdx) => {
      const d = (STATE.cilData[c] && STATE.cilData[c][cal.key]) || { peso: '', h_in: '', h_out: '' };
      const multiHeader = activeCils.length > 1
        ? `<div style="font-size:10.5px; font-weight:800; color:var(--primary); margin:${bIdx > 0 ? '8px' : '2px'} 0 4px; padding-top:${bIdx > 0 ? '7px' : '0'}; border-top:${bIdx > 0 ? '1px dashed var(--border-strong)' : 'none'};">Cilindro ${c} (${rom[c]})</div>`
        : '';
      return `
        ${multiHeader}
        <div class="field" style="margin-bottom:5px;">
          <label>Peso Cil.${rom[c]} (Kg)</label>
          <input type="number" step="0.1" value="${d.peso}" placeholder="0"
                 oninput="onCilInput(${c}, '${cal.key}', 'peso', this.value)">
        </div>
        <div class="form-grid">
          <div class="field">
            <label>%H Ing.</label>
            <input type="number" step="0.1" value="${d.h_in}" placeholder="22"
                   oninput="onCilInput(${c}, '${cal.key}', 'h_in', this.value)">
          </div>
          <div class="field">
            <label>%H Sal.</label>
            <input type="number" step="0.1" value="${d.h_out}" placeholder="15"
                   oninput="onCilInput(${c}, '${cal.key}', 'h_out', this.value)">
          </div>
        </div>`;
    }).join('');

    return `
      <div class="cal-box">
        <div class="cal-head">
          <span>${cal.label}</span>
          <span class="cal-calc" id="pd05Disp_${cal.key}" style="color:${dispColor};" title="Saldo restante de RC.PD.03 después de esta carga">Disp: ${fmtNum(disp, 0)} kg</span>
        </div>
        <div style="display:flex; gap:4px; margin-bottom:7px;">${pillsHtml}</div>
        ${cilBlocksHtml}
      </div>`;
  }).join('');
  recalcPd05();
}

function onCilInput(cil, calKey, field, val) {
  STATE.cilData[cil][calKey][field] = val;
  const dispEl = document.getElementById(`pd05Disp_${calKey}`);
  if (dispEl) {
    const usedNow = [1, 2, 3].reduce((a, c) => a + (parseFloat(STATE.cilData[c][calKey].peso) || 0), 0);
    const disp = (STATE.pd05AvailBase[calKey] || 0) - usedNow;
    dispEl.textContent = `Disp: ${fmtNum(disp, 0)} kg`;
    dispEl.style.color = disp < -0.01 ? '#DC2626' : (disp === 0 ? '#059669' : 'var(--primary)');
  }
  recalcPd05();
}

function calcPd05Metrics() {
  const cilSums = { 1: 0, 2: 0, 3: 0 };
  let outOfRange = false;
  [1, 2, 3].forEach(c => {
    CALIBRES_5.forEach(cal => {
      const d = STATE.cilData[c][cal.key];
      const p = parseFloat(d.peso) || 0;
      cilSums[c] += p;
      if (d.h_out !== '' && d.h_out !== null) {
        const ho = parseFloat(d.h_out);
        if (!Number.isNaN(ho) && (ho < 12.0 || ho > 18.0)) outOfRange = true;
      }
    });
  });
  const totIngreso = cilSums[1] + cilSums[2] + cilSums[3];
  const prev = STATE.pd05PreservedOutputs || { pesoBueno: 0, negra: 0, impurezas: 0, humedadKg: 0 };
  const pesoBueno = Number(prev.pesoBueno) || 0;
  const negra = Number(prev.negra) || 0;
  const impurezas = Number(prev.impurezas) || 0;
  const humedadKg = Number(prev.humedadKg) || 0;
  const mermaKg = Number((negra + impurezas + humedadKg).toFixed(2));
  const totBalance = Number((pesoBueno + mermaKg).toFixed(2));
  const mermaPct = totIngreso > 0 ? Number(((mermaKg * 100) / totIngreso).toFixed(2)) : 0;
  const pctNegra = totIngreso > 0 ? Number(((negra * 100) / totIngreso).toFixed(2)) : 0;
  const pctImp = totIngreso > 0 ? Number(((impurezas * 100) / totIngreso).toFixed(2)) : 0;
  const pctHum = totIngreso > 0 ? Number(((humedadKg * 100) / totIngreso).toFixed(2)) : 0;
  const faltante = Number((totIngreso - totBalance).toFixed(2));
  return { cilSums, totIngreso, pesoBueno, negra, impurezas, humedadKg, mermaKg, totBalance, mermaPct, pctNegra, pctImp, pctHum, faltante, outOfRange };
}

function recalcPd05() {
  const m = calcPd05Metrics();
  [1, 2, 3].forEach(c => {
    const el = document.getElementById(`cilSum${c}`);
    if (el) el.textContent = `${fmtNum(m.cilSums[c], 0)} kg`;
  });
  const al = document.getElementById('pd05Alert');
  if (al) al.classList.toggle('show', m.outOfRange);
  const totIn = document.getElementById('pd05TotIn');
  if (totIn) totIn.textContent = `${fmtNum(m.totIngreso, 2)} kg`;
  const syncRow = document.getElementById('pd05SyncedOutRow');
  const mermaEl = document.getElementById('pd05TotMerma');
  if (syncRow && mermaEl) {
    if (m.pesoBueno > 0 || m.mermaKg > 0) {
      syncRow.style.display = 'flex';
      mermaEl.textContent = `Bueno: ${fmtNum(m.pesoBueno, 0)} kg · Merma: ${fmtNum(m.mermaKg, 1)} kg (${fmtNum(m.mermaPct, 2)}%)`;
    } else {
      syncRow.style.display = 'none';
    }
  }
}

function editPd05(idx) {
  const r = STATE.loteRows[idx];
  if (!r) return;
  const dp = r.datos_payload || {};
  const m = dp.metricas || {};
  STATE.editingRowId = r.id;
  STATE.editingRowReg = 'RC.PD.05';
  document.getElementById('pd05Proceso').value = dp.proceso_numero ?? (idx + 1);
  document.getElementById('pd05FechaIn').value = dp.fecha_ingreso || r.fecha_registro || todayISO();
  document.getElementById('pd05FechaOut').value = dp.fecha_salida || r.fecha_registro || todayISO();
  document.getElementById('pd05Caldero').value = dp.presion_caldero || '8-9';
  resetCilData();
  resetPd05CalCils();
  if (dp.cilindros) {
    CALIBRES_5.forEach(cal => {
      const usedCils = [];
      [1, 2, 3].forEach(c => {
        if (dp.cilindros[c] && dp.cilindros[c][cal.key]) {
          STATE.cilData[c][cal.key] = { ...dp.cilindros[c][cal.key] };
          const d = dp.cilindros[c][cal.key];
          if ((parseFloat(d.peso) || 0) > 0 || d.h_in !== '' || d.h_out !== '') {
            usedCils.push(c);
          }
        }
      });
      STATE.pd05CalCils[cal.key] = usedCils.length ? usedCils : [1];
    });
  }
  STATE.pd05PreservedOutputs = {
    pesoBueno: Number(m.pesoBueno ?? r.kilos_salida) || 0,
    negra: Number(m.negra) || 0,
    impurezas: Number(m.impurezas) || 0,
    humedadKg: Number(m.humedadKg) || 0,
  };
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando Corrida #${dp.proceso_numero ?? (idx + 1)} de RC.PD.05 — Al guardar se actualizará`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSavePd05').textContent = '💾 Actualizar Corrida';
  loadFirmaFromPayload(dp);
  refreshPd05AvailableSaldos();
  renderCilInputs();
  window.scrollTo({ top: 0, behavior: 'smooth' });
  showToast(`✏️ Corrida #${dp.proceso_numero ?? (idx + 1)} cargada para editar`);
}

async function guardarPd05() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Ingresa el Nº Lote Proveedor arriba', true); toggleSharedHeader(true); return; }
  const m = calcPd05Metrics();
  if (m.totIngreso <= 0) { showToast('Ingresa peso en al menos un cilindro', true); return; }
  if (!requireFirmaBeforeSave()) return;

  const isEditing = Boolean(STATE.editingRowId && STATE.editingRowReg === 'RC.PD.05');
  const procNum = parseInt(document.getElementById('pd05Proceso').value, 10) || 1;
  const fechaIn = document.getElementById('pd05FechaIn').value || todayISO();
  const fechaOut = document.getElementById('pd05FechaOut').value || fechaIn;
  const caldero = document.getElementById('pd05Caldero').value.trim();
  const payload = {
    ...hdr,
    proceso_numero: procNum,
    fecha_ingreso: fechaIn,
    fecha_salida: fechaOut,
    presion_caldero: caldero,
    cilindros: JSON.parse(JSON.stringify(STATE.cilData)),
    metricas: m,
    ...buildFirmaMetadata(),
    version_quirurgica: 1,
  };
  const rowBodyBase = {
    codigo_registro: 'RC.PD.05',
    fecha_registro: fechaOut,
    planilla: `PROC-${procNum}`,
    responsable_control: hdr.responsable_control || STATE.user.nombre,
    responsable_seguimiento: STATE.user.nombre,
    kilos_entrada: m.totIngreso,
    kilos_salida: m.pesoBueno,
    merma_kg: m.mermaKg,
    merma_pct: m.mermaPct,
    cumple_norma: !m.outOfRange,
    alertas_desvios: m.outOfRange ? ['PPRO-03: % Humedad de Salida fuera de 12-18%'] : [],
    datos_payload: payload,
    estado_drive: 'PENDIENTE',
    drive_tab_name: hdr.lote_proveedor,
    origen: 'APP_WEB',
  };

  const btn = document.getElementById('btnSavePd05');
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

    const driveRes = await syncRegToDrive('RC.PD.05', payload, rowId);
    if (driveRes.ok) {
      showToast(isEditing ? `✅ Corrida #${procNum} actualizada en Supabase + Drive!` : `✅ Corrida #${procNum} guardada en Supabase + Drive!`);
    } else {
      showToast(isEditing ? `✅ Corrida #${procNum} actualizada en Supabase (Drive pendiente)` : `✅ Corrida #${procNum} guardada en Supabase (Drive pendiente)`);
    }
    cancelEditRow(true);
    if (!isEditing) document.getElementById('pd05Proceso').value = procNum + 1;
    resetCilData();
    resetPd05CalCils();
    renderCilInputs();
    toggleSharedHeader(false);
    await loadLoteRowsForCurrentReg();
    await refreshPd05AvailableSaldos();
  } catch (err) {
    if (!isEditing && (!navigator.onLine || /Failed to fetch|NetworkError|Load failed/i.test(String(err.message)))) {
      enqueueOfflineReg('RC.PD.05', hdr, rowBodyBase, payload);
      showToast(`📱 Sin internet: Corrida #${procNum} RC.PD.05 guardada en el celular.`);
      document.getElementById('pd05Proceso').value = procNum + 1;
      resetCilData();
      resetPd05CalCils();
      clearCurrentFirma();
      renderCilInputs();
    } else {
      showToast('Error: ' + err.message, true);
    }
  } finally {
    btn.disabled = false; btn.textContent = (STATE.editingRowId && STATE.editingRowReg === 'RC.PD.05') ? '💾 Actualizar Corrida' : '💾 Guardar Corrida y Siguiente';
  }
}

function renderPd05List() {
  document.getElementById('pd05Count').textContent = STATE.loteRows.length;
  const box = document.getElementById('pd05RowsList');
  if (!STATE.loteRows.length) {
    box.innerHTML = 'Sin corridas cargadas para este lote.';
    document.getElementById('pd05Proceso').value = 1;
    return;
  }
  const maxProc = Math.max(...STATE.loteRows.map(r => Number((r.datos_payload || {}).proceso_numero) || 0), STATE.loteRows.length);
  document.getElementById('pd05Proceso').value = maxProc + 1;
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const m = dp.metricas || {};
    const synced = r.estado_drive === 'SINCRONIZADO';
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <strong>Corrida #${dp.proceso_numero ?? (i + 1)}</strong> (${fmtDateLatam(dp.fecha_ingreso || r.fecha_registro)} → ${fmtDateLatam(dp.fecha_salida || r.fecha_registro)})
          <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
          <div style="font-size:11.5px; color:var(--ink-muted); font-family:'JetBrains Mono',monospace;">
            Ing: <b>${fmtNum(r.kilos_entrada, 1)} kg</b> · Bueno: <b>${fmtNum(r.kilos_salida, 1)} kg</b> · Merma: <b>${fmtNum(m.mermaPct ?? r.merma_pct, 2)}%</b>
          </div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn btn-sm btn-outline" onclick="editPd05(${i})">✏️ Editar</button>
          ${!synced ? `<button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">☁️ Drive</button>` : ''}
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}
