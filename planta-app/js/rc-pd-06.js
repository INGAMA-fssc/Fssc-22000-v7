// ═══════════════════════════════════════════════════════════
// 3B) LÓGICA QUIRÚRGICA RC.PD.06 (SALIDA DE CILINDROS → DEPÓSITOS D-01..D-09)
// ═══════════════════════════════════════════════════════════
STATE.pd06Corridas05 = [];

async function loadPd06CorridasPicker() {
  const sel = document.getElementById('pd06CorridaPicker');
  if (!sel) return;
  const lp = (document.getElementById('shLoteProv').value || '').trim();
  if (!lp) { sel.innerHTML = '<option value="">Selecciona un lote arriba primero</option>'; return; }
  try {
    const rows = await sbFetch(`registros_produccion?select=*&codigo_registro=eq.RC.PD.05&drive_tab_name=eq.${encodeURIComponent(lp)}&order=fecha_registro.asc,created_at.asc`);
    STATE.pd06Corridas05 = rows || [];
    sel.innerHTML = '<option value="">— Vincular con corrida de RC.PD.05 (opcional) —</option>' +
      STATE.pd06Corridas05.map((r, i) => {
        const dp = r.datos_payload || {};
        return `<option value="${i}">Corrida #${dp.proceso_numero ?? (i + 1)} (${fmtDateLatam(dp.fecha_salida || r.fecha_registro)}) · Ing: ${fmtNum(r.kilos_entrada, 0)} kg · Bueno: ${fmtNum(r.kilos_salida, 0)} kg</option>`;
      }).join('');
  } catch (_) {}
}

function onPickPd06Corrida(idxStr) {
  if (idxStr === '') return;
  const r = STATE.pd06Corridas05[Number(idxStr)];
  if (!r) return;
  const dp = r.datos_payload || {};
  const m = dp.metricas || {};
  document.getElementById('pd06FechaIn').value = dp.fecha_salida || r.fecha_registro || todayISO();
  document.getElementById('pd06FechaSal').value = dp.fecha_salida || r.fecha_registro || todayISO();
  document.getElementById('pd06IngresoRef').value = Number(r.kilos_entrada) || 0;
  if (m.negra) document.getElementById('pd06Podrida').value = m.negra;
  if (m.humedadKg) document.getElementById('pd06MermaHum').value = m.humedadKg;
  recalcPd06();
  showToast(`✅ Datos base de Corrida #${dp.proceso_numero ?? ''} cargados`);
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
  document.getElementById('pd06Podrida').value = dp.podrida ?? 0;
  document.getElementById('pd06TierraOmbl').value = dp.tierraOmbl ?? 0;
  document.getElementById('pd06TierraCil').value = dp.tierraCil ?? 0;
  document.getElementById('pd06MermaHum').value = dp.mermaHum ?? 0;
  document.getElementById('sharedEditingBannerText').textContent = `✏️ Editando Salida (${fmtDateLatam(dp.fecha_salida || r.fecha_registro)}) de RC.PD.06`;
  document.getElementById('sharedEditingBanner').style.display = 'flex';
  document.getElementById('btnSavePd06').textContent = '💾 Actualizar Salida';
  loadFirmaFromPayload(dp);
  recalcPd06();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

async function guardarPd06() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Selecciona el Lote Proveedor arriba', true); toggleSharedHeader(true); return; }
  const v = getPd06FormValues();
  if (v.subBueno <= 0) { showToast('Ingresa los kilos de al menos un calibre', true); return; }
  if (!requireFirmaBeforeSave()) return;

  const isEditing = Boolean(STATE.editingRowId && STATE.editingRowReg === 'RC.PD.06');
  const payload = { ...hdr, ...v, ...buildFirmaMetadata(), version_quirurgica: 1 };
  const rowBodyBase = {
    codigo_registro: 'RC.PD.06',
    fecha_registro: v.fecha_salida,
    planilla: `SAL-${STATE.loteRows.length + 1}`,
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
    showToast(driveRes.ok ? '✅ RC.PD.06 guardado en Supabase + Drive!' : '✅ Guardado en Supabase (Drive pendiente)');
    cancelEditRow(true);
    ['pd06LargeKg', 'pd06MediumKg', 'pd06MidgetKg', 'pd06TinyKg', 'pd06IngresoRef'].forEach(id => document.getElementById(id).value = '');
    ['pd06Podrida', 'pd06TierraOmbl', 'pd06TierraCil', 'pd06MermaHum'].forEach(id => document.getElementById(id).value = '0');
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
  if (!box) return;
  if (!STATE.loteRows.length) { box.innerHTML = 'Sin salidas de cilindros cargadas para este lote.'; return; }
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const synced = r.estado_drive === 'SINCRONIZADO';
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <strong>Salida #${i + 1} (${fmtDateLatam(dp.fecha_salida || r.fecha_registro)})</strong>
          <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
          <div style="font-size:11.5px; color:var(--ink-muted); font-family:'JetBrains Mono',monospace;">
            Bueno: <b>${fmtNum(dp.subBueno ?? r.kilos_salida, 1)} kg</b> · Mermas: <b>${fmtNum(dp.totMermas ?? r.merma_kg, 1)} kg</b> · Total: <b>${fmtNum(dp.totalKg ?? r.kilos_entrada, 1)} kg</b>
          </div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn btn-sm btn-outline" onclick="editPd06(${i})">✏️ Editar</button>
          ${!synced ? `<button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">☁️ Drive</button>` : ''}
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}
