// ═══════════════════════════════════════════════════════════
// 2) LÓGICA QUIRÚRGICA RC.PD.03 (BOLSAS × 60 = KG + ACUMULADOS + SALDO)
// ═══════════════════════════════════════════════════════════
const PD03_TRANS_CHECKS = { fisicos: true, quimicos: true, biologicos: true, estado_transporte: true, camion_apto: true };
function setPd03Chk(key, val) {
  PD03_TRANS_CHECKS[key] = Boolean(val);
  const grp = document.querySelector(`.yn-group[data-pd03-chk="${key}"]`);
  if (grp) {
    grp.querySelector('.yes').classList.toggle('active', val === true);
    grp.querySelector('.no').classList.toggle('active', val === false);
  }
  if (key === 'camion_apto') {
    const sel = document.getElementById('shCamionApto');
    if (sel) sel.value = val ? 'SI' : 'NO';
  }
}

function getPd03FormValues() {
  const bLarge = parseInt(document.getElementById('pd03BolLarge').value, 10) || 0;
  const bMed = parseInt(document.getElementById('pd03BolMedium').value, 10) || 0;
  const bMez = parseInt(document.getElementById('pd03BolMezclada').value, 10) || 0;
  const bMid = parseInt(document.getElementById('pd03BolMidget').value, 10) || 0;
  const bTin = parseInt(document.getElementById('pd03BolTinny').value, 10) || 0;
  const kLarge = bLarge * 60, kMed = bMed * 60, kMez = bMez * 60, kMid = bMid * 60, kTin = bTin * 60;
  const totBol = bLarge + bMed + bMez + bMid + bTin;
  const totKg = kLarge + kMed + kMez + kMid + kTin;
  const otrosKg = parseFloat(document.getElementById('pd03OtrosKg').value) || 0;
  const humedadKg = parseFloat(document.getElementById('pd03HumedadKg').value) || 0;
  const transObsEl = document.getElementById('pd03TransObs');
  return {
    fecha: document.getElementById('pd03Fecha').value || todayISO(),
    zaranda: parseInt(document.getElementById('pd03Zaranda').value, 10) || 2,
    bLarge, kLarge, bMed, kMed, bMez, kMez, bMid, kMid, bTin, kTin,
    otrosKg, humedadKg, totBol, totKg,
    condiciones_transporte: {
      ...PD03_TRANS_CHECKS,
      observaciones: transObsEl ? transObsEl.value.trim() : '',
    },
  };
}

function recalcPd03() {
  const v = getPd03FormValues();
  document.getElementById('pd03KgLarge').textContent = `${fmtNum(v.kLarge, 0)} kg`;
  document.getElementById('pd03KgMedium').textContent = `${fmtNum(v.kMed, 0)} kg`;
  document.getElementById('pd03KgMezclada').textContent = `${fmtNum(v.kMez, 0)} kg`;
  document.getElementById('pd03KgMidget').textContent = `${fmtNum(v.kMid, 0)} kg`;
  document.getElementById('pd03KgTinny').textContent = `${fmtNum(v.kTin, 0)} kg`;
  document.getElementById('pd03TotBol').textContent = `${v.totBol} bolsas`;
  document.getElementById('pd03TotKg').textContent = `${fmtNum(v.totKg, 2)} kg`;

  const otherRows = STATE.loteRows.filter(r => r.id !== STATE.editingRowId);
  const prevKg = otherRows.reduce((a, r) => a + (Number((r.datos_payload || {}).totKg ?? r.kilos_salida) || 0), 0);
  const prevOtros = otherRows.reduce((a, r) => a + (Number((r.datos_payload || {}).otrosKg) || 0), 0);
  const prevHum = otherRows.reduce((a, r) => a + (Number((r.datos_payload || {}).humedadKg) || 0), 0);
  const acumConHoy = prevKg + v.totKg;
  const acumOtros = prevOtros + v.otrosKg;
  const acumHum = prevHum + v.humedadKg;
  const acumMermas = acumOtros + acumHum;
  document.getElementById('pd03AcumKg').textContent = `${fmtNum(acumConHoy, 2)} kg`;
  const mermasEl = document.getElementById('pd03AcumMermas');
  if (mermasEl) mermasEl.textContent = `${fmtNum(acumMermas, 2)} kg (${fmtNum(acumOtros, 1)} otros + ${fmtNum(acumHum, 1)} hum.)`;

  const cantLote = getSharedHdr().cantidad_kg_lote;
  const cierreEl = document.getElementById('pd03SaldoCierre');
  if (cantLote > 0) {
    const saldo = cantLote - acumConHoy;
    const saldoCierre = Number((saldo - acumMermas).toFixed(2));
    document.getElementById('pd03SaldoKg').textContent = `${fmtNum(saldo, 2)} kg`;
    if (cierreEl) {
      cierreEl.textContent = Math.abs(saldoCierre) < 0.01 ? '0,00 kg ✅ Cuadrado' : `${fmtNum(saldoCierre, 2)} kg`;
    }
  } else {
    document.getElementById('pd03SaldoKg').textContent = 'Selecciona un lote arriba';
    if (cierreEl) cierreEl.textContent = '—';
  }
}

function editPd03(idx) {
  const r = STATE.loteRows[idx];
  if (!r) return;
  const dp = r.datos_payload || {};
  STATE.editingRowId = r.id;
  STATE.editingRowReg = 'RC.PD.03';
  document.getElementById('pd03Fecha').value = dp.fecha || r.fecha_registro || todayISO();
  document.getElementById('pd03Zaranda').value = dp.zaranda ?? 2;
  document.getElementById('pd03BolLarge').value = dp.bLarge || '';
  document.getElementById('pd03BolMedium').value = dp.bMed || '';
  document.getElementById('pd03BolMezclada').value = dp.bMez || '';
  document.getElementById('pd03BolMidget').value = dp.bMid || '';
  document.getElementById('pd03BolTinny').value = dp.bTin || '';
  document.getElementById('pd03OtrosKg').value = dp.otrosKg ?? 0;
  document.getElementById('pd03HumedadKg').value = dp.humedadKg ?? 0;
  const ct = dp.condiciones_transporte || {};
  ['fisicos', 'quimicos', 'biologicos', 'estado_transporte', 'camion_apto'].forEach(k => {
    setPd03Chk(k, ct[k] !== false);
  });
  const transObsEl = document.getElementById('pd03TransObs');
  if (transObsEl) transObsEl.value = ct.observaciones || '';
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando Día (${r.fecha_registro}) de RC.PD.03 — Al guardar se actualizará`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSavePd03').textContent = '💾 Actualizar Día';
  loadFirmaFromPayload(dp);
  recalcPd03();
  window.scrollTo({ top: 0, behavior: 'smooth' });
  showToast(`✏️ Día ${r.fecha_registro} cargado para editar`);
}

async function guardarPd03() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Ingresa el Nº Lote Proveedor arriba', true); toggleSharedHeader(true); return; }
  const v = getPd03FormValues();
  if (v.totBol <= 0 && v.otrosKg <= 0) { showToast('Ingresa al menos bolsas de algún calibre', true); return; }
  if (!requireFirmaBeforeSave()) return;

  const isEditing = Boolean(STATE.editingRowId && STATE.editingRowReg === 'RC.PD.03');
  const payload = { ...hdr, ...v, ...buildFirmaMetadata(), version_quirurgica: 1 };
  const rowBodyBase = {
    codigo_registro: 'RC.PD.03',
    fecha_registro: v.fecha,
    planilla: `Z-${v.zaranda}`,
    responsable_control: hdr.responsable_control || STATE.user.nombre,
    responsable_seguimiento: STATE.user.nombre,
    kilos_entrada: v.totKg + v.otrosKg + v.humedadKg,
    kilos_salida: v.totKg,
    merma_kg: v.otrosKg + v.humedadKg,
    datos_payload: payload,
    estado_drive: 'PENDIENTE',
    drive_tab_name: hdr.lote_proveedor,
    origen: 'APP_WEB',
  };

  const btn = document.getElementById('btnSavePd03');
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

    const driveRes = await syncRegToDrive('RC.PD.03', payload, rowId);
    if (driveRes.ok) {
      showToast(isEditing ? '✅ Día actualizado en Supabase + Drive!' : '✅ Día guardado en Supabase + Drive!');
    } else {
      showToast(isEditing ? '✅ Día actualizado en Supabase (Drive pendiente)' : '✅ Día guardado en Supabase (Drive pendiente)');
    }
    cancelEditRow(true);
    ['pd03BolLarge', 'pd03BolMedium', 'pd03BolMezclada', 'pd03BolMidget', 'pd03BolTinny'].forEach(id => document.getElementById(id).value = '');
    document.getElementById('pd03OtrosKg').value = '0';
    document.getElementById('pd03HumedadKg').value = '0';
    toggleSharedHeader(false);
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    if (!isEditing && (!navigator.onLine || /Failed to fetch|NetworkError|Load failed/i.test(String(err.message)))) {
      enqueueOfflineReg('RC.PD.03', hdr, rowBodyBase, payload);
      showToast('📱 Sin internet: Día RC.PD.03 guardado en el celular. Se enviará al reconectar.');
      ['pd03BolLarge', 'pd03BolMedium', 'pd03BolMezclada', 'pd03BolMidget', 'pd03BolTinny'].forEach(id => document.getElementById(id).value = '');
      document.getElementById('pd03OtrosKg').value = '0';
      document.getElementById('pd03HumedadKg').value = '0';
      clearCurrentFirma();
    } else {
      showToast('Error: ' + err.message, true);
    }
  } finally {
    btn.disabled = false; btn.textContent = (STATE.editingRowId && STATE.editingRowReg === 'RC.PD.03') ? '💾 Actualizar Día' : '💾 Guardar Día';
  }
}

function renderPd03List() {
  document.getElementById('pd03Count').textContent = STATE.loteRows.length;
  const box = document.getElementById('pd03RowsList');
  if (!STATE.loteRows.length) { box.innerHTML = 'Sin días cargados para este lote.'; return; }
  const cantLote = getSharedHdr().cantidad_kg_lote;
  let acum = 0;
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const kg = Number(dp.totKg ?? r.kilos_salida) || 0;
    const synced = r.estado_drive === 'SINCRONIZADO';
    acum += kg;
    const saldoTxt = cantLote > 0 ? ` · Saldo: <b>${fmtNum(cantLote - acum, 2)} kg</b>` : '';
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <strong>Día ${i + 1} (${fmtDateLatam(r.fecha_registro)})</strong> · Zaranda ${dp.zaranda ?? 2}
          <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
          <div style="font-size:11.5px; color:var(--ink-muted); font-family:'JetBrains Mono',monospace;">
            ${dp.totBol ?? '—'} bolsas = <b>${fmtNum(kg, 2)} kg</b> · Acum: <b>${fmtNum(acum, 2)} kg</b>${saldoTxt}
          </div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn btn-sm btn-outline" onclick="editPd03(${i})">✏️ Editar</button>
          ${!synced ? `<button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">☁️ Drive</button>` : ''}
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}

