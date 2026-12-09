// ═══════════════════════════════════════════════════════════
// 2B) LÓGICA QUIRÚRGICA RC.PD.04 (PRE-LIMPIEZA DIGITAL + ACUMULADO POR CALIBRE)
// ═══════════════════════════════════════════════════════════
function getPd04FormValues() {
  const bLarge = parseInt(document.getElementById('pd04BolLarge').value, 10) || 0;
  const bMed = parseInt(document.getElementById('pd04BolMedium').value, 10) || 0;
  const bMez = parseInt(document.getElementById('pd04BolMezclada').value, 10) || 0;
  const bMid = parseInt(document.getElementById('pd04BolMidget').value, 10) || 0;
  const bTin = parseInt(document.getElementById('pd04BolTiny').value, 10) || 0;
  const kLarge = bLarge * 60, kMed = bMed * 60, kMez = bMez * 60, kMid = bMid * 60, kTin = bTin * 60;
  const totBol = bLarge + bMed + bMez + bMid + bTin;
  const totKg = kLarge + kMed + kMez + kMid + kTin;
  const tierraKg = parseFloat(document.getElementById('pd04TierraKg').value) || 0;
  const humedadKg = parseFloat(document.getElementById('pd04HumedadKg').value) || 0;
  return {
    fecha: document.getElementById('pd04Fecha').value || todayISO(),
    zaranda: parseInt(document.getElementById('pd04Zaranda').value, 10) || 2,
    bLarge, kLarge, bMed, kMed, bMez, kMez, bMid, kMid, bTin, kTin,
    tierraKg, humedadKg, totBol, totKg,
  };
}

function recalcPd04() {
  const v = getPd04FormValues();
  document.getElementById('pd04KgLarge').textContent = `${fmtNum(v.kLarge, 0)} kg`;
  document.getElementById('pd04KgMedium').textContent = `${fmtNum(v.kMed, 0)} kg`;
  document.getElementById('pd04KgMezclada').textContent = `${fmtNum(v.kMez, 0)} kg`;
  document.getElementById('pd04KgMidget').textContent = `${fmtNum(v.kMid, 0)} kg`;
  document.getElementById('pd04KgTiny').textContent = `${fmtNum(v.kTin, 0)} kg`;
  document.getElementById('pd04TotBol').textContent = `${v.totBol} bolsas`;
  document.getElementById('pd04TotKg').textContent = `${fmtNum(v.totKg, 0)} kg`;

  const others = STATE.loteRows.filter(r => r.id !== STATE.editingRowId);
  let acL = v.kLarge, acM = v.kMed, acZ = v.kMez, acD = v.kMid, acT = v.kTin, acTi = v.tierraKg, acH = v.humedadKg;
  others.forEach(r => {
    const dp = r.datos_payload || {};
    acL += Number(dp.kLarge ?? (Number(dp.bLarge)||0)*60) || 0;
    acM += Number(dp.kMed ?? (Number(dp.bMed)||0)*60) || 0;
    acZ += Number(dp.kMez ?? (Number(dp.bMez)||0)*60) || 0;
    acD += Number(dp.kMid ?? (Number(dp.bMid)||0)*60) || 0;
    acT += Number(dp.kTin ?? (Number(dp.bTin)||0)*60) || 0;
    acTi += Number(dp.tierraKg ?? dp.otrosKg) || 0;
    acH += Number(dp.humedadKg) || 0;
  });
  const acTot = acL + acM + acZ + acD + acT + acTi;
  document.getElementById('pd04AcLarge').textContent = `${fmtNum(acL, 0)} kg`;
  document.getElementById('pd04AcMedium').textContent = `${fmtNum(acM, 0)} kg`;
  document.getElementById('pd04AcMezclada').textContent = `${fmtNum(acZ, 0)} kg`;
  document.getElementById('pd04AcMidget').textContent = `${fmtNum(acD, 0)} kg`;
  document.getElementById('pd04AcTiny').textContent = `${fmtNum(acT, 0)} kg`;
  document.getElementById('pd04AcTierra').textContent = `${fmtNum(acTi, 1)} kg`;
  document.getElementById('pd04AcHum').textContent = `${fmtNum(acH, 1)} kg`;
  document.getElementById('pd04AcTotal').textContent = `${fmtNum(acTot, 0)} kg`;
  document.getElementById('pd04TotConTierra').textContent = `${fmtNum(acTot, 1)} kg`;
}

function editPd04(idx) {
  const r = STATE.loteRows[idx];
  if (!r) return;
  const dp = r.datos_payload || {};
  STATE.editingRowId = r.id;
  STATE.editingRowReg = 'RC.PD.04';
  document.getElementById('pd04Fecha').value = dp.fecha || r.fecha_registro || todayISO();
  document.getElementById('pd04Zaranda').value = dp.zaranda ?? 2;
  document.getElementById('pd04BolLarge').value = dp.bLarge || '';
  document.getElementById('pd04BolMedium').value = dp.bMed || '';
  document.getElementById('pd04BolMezclada').value = dp.bMez || '';
  document.getElementById('pd04BolMidget').value = dp.bMid || '';
  document.getElementById('pd04BolTiny').value = dp.bTin || '';
  document.getElementById('pd04TierraKg').value = dp.tierraKg ?? dp.otrosKg ?? 0;
  document.getElementById('pd04HumedadKg').value = dp.humedadKg ?? 0;
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando Día (${r.fecha_registro}) de RC.PD.04`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSavePd04').textContent = '💾 Actualizar Día Digital';
  loadFirmaFromPayload(dp);
  recalcPd04();
  window.scrollTo({ top: 0, behavior: 'smooth' });
  showToast(`✏️ Día ${r.fecha_registro} cargado para editar`);
}

async function guardarPd04() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Ingresa o selecciona el Lote Proveedor arriba', true); toggleSharedHeader(true); return; }
  const v = getPd04FormValues();
  if (v.totBol <= 0 && v.tierraKg <= 0) { showToast('Ingresa al menos bolsas de algún calibre', true); return; }
  if (!requireFirmaBeforeSave()) return;

  const isEditing = Boolean(STATE.editingRowId && STATE.editingRowReg === 'RC.PD.04');
  const payload = { ...hdr, ...v, otrosKg: v.tierraKg, ...buildFirmaMetadata(), version_quirurgica: 1 };
  const rowBodyBase = {
    codigo_registro: 'RC.PD.04',
    fecha_registro: v.fecha,
    planilla: `Z-${v.zaranda}`,
    responsable_control: hdr.responsable_control || STATE.user.nombre,
    responsable_seguimiento: STATE.user.nombre,
    kilos_entrada: v.totKg + v.tierraKg + v.humedadKg,
    kilos_salida: v.totKg,
    merma_kg: v.tierraKg + v.humedadKg,
    datos_payload: payload,
    estado_drive: 'PENDIENTE',
    drive_tab_name: hdr.lote_proveedor,
    origen: 'APP_WEB',
  };

  const btn = document.getElementById('btnSavePd04');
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
    const driveRes = await syncRegToDrive('RC.PD.04', payload, rowId);
    showToast(driveRes.ok ? '✅ Día guardado en RC.PD.04 (Supabase + Drive)!' : '✅ Día guardado en Supabase (Drive pendiente)');
    cancelEditRow(true);
    ['pd04BolLarge', 'pd04BolMedium', 'pd04BolMezclada', 'pd04BolMidget', 'pd04BolTiny'].forEach(id => document.getElementById(id).value = '');
    document.getElementById('pd04TierraKg').value = '0';
    document.getElementById('pd04HumedadKg').value = '0';
    toggleSharedHeader(false);
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    if (!isEditing && (!navigator.onLine || /Failed to fetch|NetworkError|Load failed/i.test(String(err.message)))) {
      enqueueOfflineReg('RC.PD.04', hdr, rowBodyBase, payload);
      showToast('📱 Sin internet: Día RC.PD.04 guardado en el celular. Se enviará al reconectar.');
      ['pd04BolLarge', 'pd04BolMedium', 'pd04BolMezclada', 'pd04BolMidget', 'pd04BolTiny'].forEach(id => document.getElementById(id).value = '');
      clearCurrentFirma();
    } else {
      showToast('Error: ' + err.message, true);
    }
  } finally {
    btn.disabled = false; btn.textContent = (STATE.editingRowId && STATE.editingRowReg === 'RC.PD.04') ? '💾 Actualizar Día Digital' : '💾 Guardar Día Digital';
  }
}

async function importarPd03APd04() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Selecciona primero el Lote Proveedor arriba', true); return; }
  try {
    const rows03 = await sbFetch(`registros_produccion?select=*&codigo_registro=eq.RC.PD.03&drive_tab_name=eq.${encodeURIComponent(hdr.lote_proveedor)}&order=fecha_registro.asc,created_at.asc`);
    if (!rows03 || !rows03.length) { showToast('Este lote aún no tiene días cargados en RC.PD.03', true); return; }
    const existingFechas = new Set(STATE.loteRows.map(r => `${r.fecha_registro}|${r.kilos_salida}`));
    const toAdd = rows03.filter(r => !existingFechas.has(`${r.fecha_registro}|${r.kilos_salida}`));
    if (!toAdd.length) { showToast('Todos los días de RC.PD.03 ya están en RC.PD.04'); return; }
    const loteId = await ensureLoteId(hdr.lote_proveedor, hdr.lote_trazabilidad, hdr.caracteristica, hdr.cantidad_kg_lote);
    let lastRowId = null, lastPayload = null;
    for (const r of toAdd) {
      const dp = r.datos_payload || {};
      const payload = { ...dp, ...hdr, tierraKg: dp.otrosKg ?? 0, version_quirurgica: 1 };
      const inserted = await sbFetch('registros_produccion', {
        method: 'POST',
        headers: { 'Prefer': 'return=representation' },
        body: JSON.stringify({
          lote_id: loteId,
          codigo_registro: 'RC.PD.04',
          fecha_registro: r.fecha_registro,
          planilla: r.planilla,
          responsable_control: r.responsable_control,
          responsable_seguimiento: r.responsable_seguimiento,
          kilos_entrada: r.kilos_entrada,
          kilos_salida: r.kilos_salida,
          merma_kg: r.merma_kg,
          datos_payload: payload,
          estado_drive: 'PENDIENTE',
          drive_tab_name: hdr.lote_proveedor,
          origen: 'APP_WEB',
        }),
      });
      lastRowId = inserted && inserted[0] ? inserted[0].id : null;
      lastPayload = payload;
    }
    if (lastPayload) await syncRegToDrive('RC.PD.04', lastPayload, lastRowId);
    showToast(`✅ ${toAdd.length} día(s) importados desde RC.PD.03 a RC.PD.04!`);
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    showToast('Error importando RC.PD.03: ' + err.message, true);
  }
}

function renderPd04List() {
  document.getElementById('pd04Count').textContent = STATE.loteRows.length;
  const box = document.getElementById('pd04RowsList');
  if (!STATE.loteRows.length) { box.innerHTML = 'Sin días cargados en RC.PD.04 (puedes usar ⚡ Traer días de RC.PD.03).'; return; }
  let acum = 0;
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const kg = Number(dp.totKg ?? r.kilos_salida) || 0;
    const synced = r.estado_drive === 'SINCRONIZADO';
    acum += kg;
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <strong>Día ${i + 1} (${r.fecha_registro})</strong> · Zaranda ${dp.zaranda ?? 2}
          <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
          <div style="font-size:11.5px; color:var(--ink-muted); font-family:'JetBrains Mono',monospace;">
            ${dp.totBol ?? '—'} bol = <b>${fmtNum(kg, 0)} kg</b> · Tierra: ${fmtNum(dp.tierraKg ?? dp.otrosKg, 1)} kg · Acum: ${fmtNum(acum, 0)} kg
          </div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn btn-sm btn-outline" onclick="editPd04(${i})">✏️ Editar</button>
          <button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">${synced ? '🔄 Drive' : '☁️ Drive'}</button>
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}

