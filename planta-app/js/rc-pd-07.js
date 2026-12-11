// ═══════════════════════════════════════════════════════════
// 4) LÓGICA QUIRÚRGICA RC.PD.07 (KARDEX DEPÓSITO ↔ SANCOCHADO)
// ═══════════════════════════════════════════════════════════
STATE.pd07Salidas06 = [];
async function loadPd06PickerForPd07() {
  const sel = document.getElementById('pd07FromPd06Picker');
  if (!sel) return;
  const lp = (document.getElementById('shLoteProv').value || '').trim();
  if (!lp) { sel.innerHTML = '<option value="">Selecciona un lote arriba primero</option>'; return; }
  try {
    const rows = await sbFetch(`registros_produccion?select=*&codigo_registro=eq.RC.PD.06&drive_tab_name=eq.${encodeURIComponent(lp)}&order=fecha_registro.asc,created_at.asc`);
    STATE.pd07Salidas06 = rows || [];
    sel.innerHTML = '<option value="">📥 Jalar Ingreso desde RC.PD.06 (opcional)</option>' +
      STATE.pd07Salidas06.map((r, i) => {
        const dp = r.datos_payload || {};
        return `<option value="${i}">Salida #${i + 1} (${fmtDateLatam(dp.fecha_salida || r.fecha_registro)}) · Bueno: ${fmtNum(dp.subBueno ?? r.kilos_salida, 1)} kg</option>`;
      }).join('');
  } catch (_) {}
}
function onPickPd06ToPd07(idxStr) {
  if (idxStr === '') return;
  const r = STATE.pd07Salidas06[Number(idxStr)];
  if (!r) return;
  const dp = r.datos_payload || {};
  setPd07Mode('INGRESO');
  document.getElementById('pd07FechaIn').value = dp.fecha_salida || r.fecha_registro || todayISO();
  document.getElementById('pd07InLarge').value = (dp.large && dp.large.kg) || '';
  document.getElementById('pd07InMedium').value = (dp.medium && dp.medium.kg) || '';
  document.getElementById('pd07InMidget').value = (dp.midget && dp.midget.kg) || '';
  document.getElementById('pd07InTiny').value = (dp.tiny && dp.tiny.kg) || '';
  recalcPd07();
  showToast('✅ Calibres jalados desde RC.PD.06 listos para ingresar a depósito');
}

function buildPd07OutCalibresInputs() {
  document.getElementById('pd07OutCalibres').innerHTML = CALIBRES_4.map(cal => `
    <div class="cal-box">
      <div class="cal-head"><span>${cal.label}</span></div>
      <div class="field" style="margin-bottom:6px;">
        <label>Salida Sancoch. (Kg)</label>
        <input type="number" step="0.1" id="pd07Out_${cal.key}_kg" placeholder="0" oninput="recalcPd07()">
      </div>
      <div class="form-grid" style="grid-template-columns:1fr 1fr 1fr; gap:5px;">
        <div class="field"><label>%H</label><input type="number" step="0.1" id="pd07Out_${cal.key}_h" placeholder="5.8"></div>
        <div class="field"><label>%Corte</label><input type="number" step="0.1" id="pd07Out_${cal.key}_c" placeholder="4.0"></div>
        <div class="field"><label>Caja</label><input type="number" step="0.1" id="pd07Out_${cal.key}_p" value="22"></div>
      </div>
    </div>`).join('');
}

function setPd07Mode(mode) {
  STATE.pd07Mode = mode;
  document.getElementById('btnMovIn').classList.toggle('active', mode === 'INGRESO');
  document.getElementById('btnMovOut').classList.toggle('active', mode === 'SALIDA');
  document.getElementById('pd07FormIn').style.display = mode === 'INGRESO' ? 'block' : 'none';
  document.getElementById('pd07FormOut').style.display = mode === 'SALIDA' ? 'block' : 'none';
  recalcPd07();
}

function computePd07Saldos() {
  const s = { large: 0, medium: 0, midget: 0, tiny: 0 };
  let maxPlla = 0;
  STATE.loteRows.forEach(r => {
    if (STATE.editingRowId && r.id === STATE.editingRowId) return;
    const dp = r.datos_payload || {};
    const ing = dp.ingreso || {};
    const sal = dp.salida || {};
    CALIBRES_4.forEach(c => {
      s[c.key] += (Number(ing[c.key]) || 0) - (Number((sal[c.key] || {}).kg) || 0);
    });
    if (dp.n_plla && Number(dp.n_plla) > maxPlla) maxPlla = Number(dp.n_plla);
  });
  s.total = s.large + s.medium + s.midget + s.tiny;
  return { saldos: s, nextPlla: maxPlla + 1 };
}

function editPd07(idx) {
  const r = STATE.loteRows[idx];
  if (!r) return;
  const dp = r.datos_payload || {};
  const isIn = dp.tipo_mov === 'INGRESO' || (r.kilos_entrada > 0 && !r.kilos_salida);
  STATE.editingRowId = r.id;
  STATE.editingRowReg = 'RC.PD.07';
  setPd07Mode(isIn ? 'INGRESO' : 'SALIDA');
  if (isIn) {
    document.getElementById('pd07FechaIn').value = dp.fecha || r.fecha_registro || todayISO();
    const ing = dp.ingreso || {};
    document.getElementById('pd07InLarge').value = ing.large || '';
    document.getElementById('pd07InMedium').value = ing.medium || '';
    document.getElementById('pd07InMidget').value = ing.midget || '';
    document.getElementById('pd07InTiny').value = ing.tiny || '';
  } else {
    document.getElementById('pd07FechaOut').value = dp.fecha || r.fecha_registro || todayISO();
    document.getElementById('pd07Plla').value = dp.n_plla ?? 1;
    const sal = dp.salida || {};
    CALIBRES_4.forEach(c => {
      const d = sal[c.key] || {};
      document.getElementById(`pd07Out_${c.key}_kg`).value = d.kg || '';
      document.getElementById(`pd07Out_${c.key}_h`).value = d.h ?? '';
      document.getElementById(`pd07Out_${c.key}_c`).value = d.corte ?? '';
      document.getElementById(`pd07Out_${c.key}_p`).value = d.caja ?? 22;
    });
  }
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando ${isIn ? 'Ingreso a Depósito' : `PLLA ${dp.n_plla ?? ''}`} (${r.fecha_registro}) de RC.PD.07`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSavePd07').textContent = '💾 Actualizar Movimiento';
  loadFirmaFromPayload(dp);
  recalcPd07();
  window.scrollTo({ top: 0, behavior: 'smooth' });
  showToast('✏️ Movimiento cargado para editar');
}

function recalcPd07() {
  const { saldos } = computePd07Saldos();
  document.getElementById('sdLarge').textContent = fmtNum(saldos.large, 0);
  document.getElementById('sdMedium').textContent = fmtNum(saldos.medium, 0);
  document.getElementById('sdMidget').textContent = fmtNum(saldos.midget, 0);
  document.getElementById('sdTiny').textContent = fmtNum(saldos.tiny, 0);
  document.getElementById('sdTotal').textContent = `${fmtNum(saldos.total, 0)} kg`;

  if (STATE.pd07Mode === 'INGRESO') {
    const tot = (parseFloat(document.getElementById('pd07InLarge').value) || 0) +
                (parseFloat(document.getElementById('pd07InMedium').value) || 0) +
                (parseFloat(document.getElementById('pd07InMidget').value) || 0) +
                (parseFloat(document.getElementById('pd07InTiny').value) || 0);
    document.getElementById('pd07TotalLbl').textContent = 'TOTAL INGRESO A DEPÓSITO';
    document.getElementById('pd07TotalVal').textContent = `${fmtNum(tot, 1)} kg`;
    document.getElementById('pd07SaldoProy').textContent = `${fmtNum(saldos.total + tot, 1)} kg`;
  } else {
    const tot = CALIBRES_4.reduce((a, c) => a + (parseFloat(document.getElementById(`pd07Out_${c.key}_kg`).value) || 0), 0);
    document.getElementById('pd07TotalLbl').textContent = 'TOTAL SALIDA A SANCOCHADO';
    document.getElementById('pd07TotalVal').textContent = `${fmtNum(tot, 1)} kg`;
    document.getElementById('pd07SaldoProy').textContent = `${fmtNum(saldos.total - tot, 1)} kg`;
  }
}

async function guardarPd07() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Ingresa el Nº Lote Proveedor arriba', true); toggleSharedHeader(true); return; }

  const ingreso = { large: 0, medium: 0, midget: 0, tiny: 0 };
  const salida = { large: {}, medium: {}, midget: {}, tiny: {} };
  let fecha = todayISO(), plla = null, totIn = 0, totOut = 0;

  if (STATE.pd07Mode === 'INGRESO') {
    fecha = document.getElementById('pd07FechaIn').value || todayISO();
    ingreso.large = parseFloat(document.getElementById('pd07InLarge').value) || 0;
    ingreso.medium = parseFloat(document.getElementById('pd07InMedium').value) || 0;
    ingreso.midget = parseFloat(document.getElementById('pd07InMidget').value) || 0;
    ingreso.tiny = parseFloat(document.getElementById('pd07InTiny').value) || 0;
    totIn = ingreso.large + ingreso.medium + ingreso.midget + ingreso.tiny;
    if (totIn <= 0) { showToast('Ingresa kilos en al menos un calibre', true); return; }
  } else {
    fecha = document.getElementById('pd07FechaOut').value || todayISO();
    plla = parseInt(document.getElementById('pd07Plla').value, 10) || 1;
    CALIBRES_4.forEach(c => {
      const kg = parseFloat(document.getElementById(`pd07Out_${c.key}_kg`).value) || 0;
      const h = parseFloat(document.getElementById(`pd07Out_${c.key}_h`).value) || null;
      const corte = parseFloat(document.getElementById(`pd07Out_${c.key}_c`).value) || null;
      const caja = parseFloat(document.getElementById(`pd07Out_${c.key}_p`).value) || null;
      salida[c.key] = { kg, h, corte, caja };
      totOut += kg;
    });
    if (totOut <= 0) { showToast('Ingresa kilos de salida en al menos un calibre', true); return; }
  }
  if (!requireFirmaBeforeSave()) return;

  const isEditing = Boolean(STATE.editingRowId && STATE.editingRowReg === 'RC.PD.07');
  const payload = { ...hdr, tipo_mov: STATE.pd07Mode, n_plla: plla, fecha, ingreso, salida, totIn, totOut, ...buildFirmaMetadata(), version_quirurgica: 1 };
  const rowBodyBase = {
    codigo_registro: 'RC.PD.07',
    fecha_registro: fecha,
    planilla: plla ? `PLLA ${plla}` : 'ING-DEP',
    responsable_control: hdr.responsable_control || STATE.user.nombre,
    responsable_seguimiento: STATE.user.nombre,
    kilos_entrada: totIn || null,
    kilos_salida: totOut || null,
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
      showToast(isEditing ? '✅ Movimiento actualizado en Supabase + Drive!' : '✅ Movimiento guardado en Supabase + Drive!');
    } else {
      showToast(isEditing ? '✅ Movimiento actualizado en Supabase (Drive pendiente)' : '✅ Movimiento guardado en Supabase (Drive pendiente)');
    }
    cancelEditRow(true);
    ['pd07InLarge', 'pd07InMedium', 'pd07InMidget', 'pd07InTiny'].forEach(id => document.getElementById(id).value = '');
    CALIBRES_4.forEach(c => { document.getElementById(`pd07Out_${c.key}_kg`).value = ''; });
    toggleSharedHeader(false);
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    if (!isEditing && (!navigator.onLine || /Failed to fetch|NetworkError|Load failed/i.test(String(err.message)))) {
      enqueueOfflineReg('RC.PD.07', hdr, rowBodyBase, payload);
      showToast('📱 Sin internet: Movimiento RC.PD.07 guardado en el celular. Se enviará al reconectar.');
      ['pd07InLarge', 'pd07InMedium', 'pd07InMidget', 'pd07InTiny'].forEach(id => document.getElementById(id).value = '');
      CALIBRES_4.forEach(c => { document.getElementById(`pd07Out_${c.key}_kg`).value = ''; });
      clearCurrentFirma();
    } else {
      showToast('Error: ' + err.message, true);
    }
  } finally {
    btn.disabled = false; btn.textContent = (STATE.editingRowId && STATE.editingRowReg === 'RC.PD.07') ? '💾 Actualizar Movimiento' : '💾 Guardar Movimiento';
  }
}

function renderPd07List() {
  const { nextPlla } = computePd07Saldos();
  if (!(STATE.editingRowId && STATE.editingRowReg === 'RC.PD.07')) {
    document.getElementById('pd07Plla').value = nextPlla;
  }
  document.getElementById('pd07Count').textContent = STATE.loteRows.length;
  const box = document.getElementById('pd07RowsList');
  if (!STATE.loteRows.length) { box.innerHTML = 'Sin movimientos cargados para este lote.'; return; }
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const isIn = dp.tipo_mov === 'INGRESO' || (r.kilos_entrada > 0 && !r.kilos_salida);
    const synced = r.estado_drive === 'SINCRONIZADO';
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <span class="chip ${isIn ? 'green' : ''}">${isIn ? '📥 INGRESO DEP.' : `📤 PLLA ${dp.n_plla ?? ''}`}</span>
          · <strong>${r.fecha_registro}</strong>
          <span style="font-family:'JetBrains Mono',monospace; font-size:12px; margin-left:6px;">
            <b>${fmtNum(isIn ? r.kilos_entrada : r.kilos_salida, 0)} kg</b>
          </span>
          <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn btn-sm btn-outline" onclick="editPd07(${i})">✏️ Editar</button>
          ${!synced ? `<button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">☁️ Drive</button>` : ''}
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}

