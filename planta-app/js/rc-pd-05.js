// ═══════════════════════════════════════════════════════════
// 3) LÓGICA QUIRÚRGICA RC.PD.05 (CILINDROS 1, 2, 3 — PPRO-03)
// ═══════════════════════════════════════════════════════════
function selectCilTab(n) {
  STATE.activeCil = n;
  [1, 2, 3].forEach(c => document.getElementById(`cilTab${c}`).classList.toggle('active', c === n));
  renderCilInputs();
}

function renderCilInputs() {
  const c = STATE.activeCil;
  document.getElementById('pd05CilBody').innerHTML = CALIBRES_5.map(cal => {
    const d = STATE.cilData[c][cal.key];
    return `
      <div class="cal-box">
        <div class="cal-head"><span>${cal.label} (Cil. ${c})</span></div>
        <div class="field" style="margin-bottom:6px;">
          <label>Peso Ingreso (Kg)</label>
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
        </div>
      </div>`;
  }).join('');
  recalcPd05();
}

function onCilInput(cil, calKey, field, val) {
  STATE.cilData[cil][calKey][field] = val;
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
  const pesoBueno = parseFloat(document.getElementById('pd05PesoBueno').value) || 0;
  const negra = parseFloat(document.getElementById('pd05Negra').value) || 0;
  const impurezas = parseFloat(document.getElementById('pd05Impurezas').value) || 0;
  const humedadKg = parseFloat(document.getElementById('pd05HumedadKg').value) || 0;
  const mermaKg = Number((negra + impurezas + humedadKg).toFixed(2));
  const totBalance = Number((pesoBueno + mermaKg).toFixed(2));
  const mermaPct = totIngreso > 0 ? Number(((mermaKg * 100) / totIngreso).toFixed(2)) : 0;
  const pctNegra = totIngreso > 0 ? Number(((negra * 100) / totIngreso).toFixed(2)) : 0;
  const pctImp = totIngreso > 0 ? Number(((impurezas * 100) / totIngreso).toFixed(2)) : 0;
  const pctHum = totIngreso > 0 ? Number(((humedadKg * 100) / totIngreso).toFixed(2)) : 0;
  const faltante = Number((totIngreso - totBalance).toFixed(2));
  return { cilSums, totIngreso, pesoBueno, negra, impurezas, humedadKg, mermaKg, totBalance, mermaPct, pctNegra, pctImp, pctHum, faltante, outOfRange };
}

function autoCalcHumedadPd05() {
  const m = calcPd05Metrics();
  const hum = Math.max(0, Number((m.totIngreso - m.pesoBueno - m.negra - m.impurezas).toFixed(2)));
  document.getElementById('pd05HumedadKg').value = hum;
  recalcPd05();
}

function recalcPd05() {
  const m = calcPd05Metrics();
  [1, 2, 3].forEach(c => {
    const el = document.getElementById(`cilSum${c}`);
    if (el) el.textContent = `${fmtNum(m.cilSums[c], 0)} kg`;
  });
  document.getElementById('pd05Alert').classList.toggle('show', m.outOfRange);
  document.getElementById('pd05TotIn').textContent = `${fmtNum(m.totIngreso, 2)} kg`;
  document.getElementById('pd05TotBalance').textContent = `${fmtNum(m.totBalance, 2)} kg`;
  document.getElementById('pd05TotMerma').textContent = `${fmtNum(m.mermaKg, 2)} kg (${fmtNum(m.mermaPct, 2)}%)`;
  document.getElementById('pd05DesglosePct').textContent = `${m.pctNegra}% / ${m.pctImp}% / ${m.pctHum}%`;
  document.getElementById('pd05Faltante').textContent = `${fmtNum(m.faltante, 2)} kg`;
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
  if (dp.cilindros) {
    [1, 2, 3].forEach(c => {
      CALIBRES_5.forEach(cal => {
        if (dp.cilindros[c] && dp.cilindros[c][cal.key]) {
          STATE.cilData[c][cal.key] = { ...dp.cilindros[c][cal.key] };
        }
      });
    });
  }
  document.getElementById('pd05PesoBueno').value = m.pesoBueno ?? r.kilos_salida ?? '';
  document.getElementById('pd05Negra').value = m.negra ?? 0;
  document.getElementById('pd05Impurezas').value = m.impurezas ?? 0;
  document.getElementById('pd05HumedadKg').value = m.humedadKg ?? 0;
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando Corrida #${dp.proceso_numero ?? (idx + 1)} de RC.PD.05 — Al guardar se actualizará`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSavePd05').textContent = '💾 Actualizar Corrida';
  loadFirmaFromPayload(dp);
  selectCilTab(1);
  recalcPd05();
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
    fecha_registro: fechaIn,
    planilla: `CIL-${procNum}`,
    responsable_control: hdr.responsable_control || STATE.user.nombre,
    responsable_seguimiento: STATE.user.nombre,
    kilos_entrada: m.totIngreso,
    kilos_salida: m.pesoBueno,
    merma_kg: m.mermaKg,
    merma_pct: m.mermaPct,
    datos_payload: payload,
    cumple_norma: !m.outOfRange,
    alertas_desvios: m.outOfRange ? ['%H Salida fuera de 12%-18% (PPRO-03)'] : [],
    estado_drive: 'PENDIENTE',
    drive_tab_name: hdr.lote_proveedor,
    origen: 'APP_WEB',
  };

  const btn = document.getElementById('btnSavePd05');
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

    const driveRes = await syncRegToDrive('RC.PD.05', payload, rowId);
    if (driveRes.ok) {
      showToast(isEditing ? `✅ Corrida #${procNum} actualizada en Supabase + Drive!` : `✅ Corrida #${procNum} guardada en Supabase + Drive!`);
    } else {
      showToast(isEditing ? `✅ Corrida #${procNum} actualizada en Supabase (Drive pendiente)` : `✅ Corrida #${procNum} guardada en Supabase (Drive pendiente)`);
    }
    cancelEditRow(true);
    document.getElementById('pd05Proceso').value = procNum + 1;
    resetCilData();
    document.getElementById('pd05PesoBueno').value = '';
    document.getElementById('pd05Negra').value = '0';
    document.getElementById('pd05Impurezas').value = '0';
    document.getElementById('pd05HumedadKg').value = '0';
    selectCilTab(1);
    toggleSharedHeader(false);
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    if (!isEditing && (!navigator.onLine || /Failed to fetch|NetworkError|Load failed/i.test(String(err.message)))) {
      enqueueOfflineReg('RC.PD.05', hdr, rowBodyBase, payload);
      showToast(`📱 Sin internet: Corrida #${procNum} guardada en el celular. Se enviará al reconectar.`);
      document.getElementById('pd05Proceso').value = procNum + 1;
      resetCilData();
      document.getElementById('pd05PesoBueno').value = '';
      document.getElementById('pd05Negra').value = '0';
      document.getElementById('pd05Impurezas').value = '0';
      document.getElementById('pd05HumedadKg').value = '0';
      clearCurrentFirma();
      selectCilTab(1);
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
  if (!STATE.loteRows.length) { box.innerHTML = 'Sin corridas cargadas para este lote.'; return; }
  if (!(STATE.editingRowId && STATE.editingRowReg === 'RC.PD.05')) {
    document.getElementById('pd05Proceso').value = STATE.loteRows.length + 1;
  }
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const synced = r.estado_drive === 'SINCRONIZADO';
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <strong>Corrida #${dp.proceso_numero ?? (i + 1)}</strong> (${r.fecha_registro})
          <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
          ${r.cumple_norma === false ? '<span class="chip danger">DESVÍO PPRO-03</span>' : ''}
          <div style="font-size:11.5px; color:var(--ink-muted); font-family:'JetBrains Mono',monospace;">
            Ing: ${fmtNum(r.kilos_entrada, 0)} kg → Bueno: <b>${fmtNum(r.kilos_salida, 0)} kg</b> · Merma: ${fmtNum(r.merma_kg, 0)} kg (${fmtNum(r.merma_pct, 1)}%)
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

