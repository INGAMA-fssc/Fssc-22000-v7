// ═══════════════════════════════════════════════════════════
// 1) LÓGICA RC.PD.01 (CP)
// ═══════════════════════════════════════════════════════════
function renderTipoMpPills() {
  STATE.cpTipo = STATE.cpTipos.join(', ');
  document.querySelectorAll('#cpTipoPills .tipo-pill').forEach(b => {
    b.classList.toggle('active', STATE.cpTipos.includes(b.dataset.tipo));
  });
}
function setTipoMp(tipo) {
  if (tipo === 'CONVENCIONAL') {
    STATE.cpTipos = ['CONVENCIONAL'];
  } else {
    const list = STATE.cpTipos.filter(t => t !== 'CONVENCIONAL');
    const idx = list.indexOf(tipo);
    if (idx >= 0) list.splice(idx, 1);
    else list.push(tipo);
    STATE.cpTipos = list.length ? list : ['CONVENCIONAL'];
  }
  renderTipoMpPills();
}
function loadTipoMpFromString(str) {
  const s = String(str || 'CONVENCIONAL').toUpperCase();
  const picked = [];
  if (s.includes('ORG')) picked.push('ORGANICO');
  if (s.includes('FAIR')) picked.push('FAIR TRADE');
  if (s.includes('CONV') || !picked.length) {
    if (!picked.length) picked.push('CONVENCIONAL');
  }
  STATE.cpTipos = picked;
  renderTipoMpPills();
}
function editSavedCp(idx) {
  const row = STATE.recentCps[idx];
  if (!row || !row.datos_payload) return;
  const cp = row.datos_payload;
  STATE.editingCpId = row.id;
  document.getElementById('cpNumero').value = cp.cp_numero || row.planilla || '000001';
  document.getElementById('cpFecha').value = cp.fecha_recepcion || row.fecha_registro || todayISO();
  loadTipoMpFromString(cp.tipo_mp);
  document.getElementById('cpRespControl').value = STATE.user ? STATE.user.nombre : 'Elmo F. Espinoza Trujillo';
  document.getElementById('cpLugar').value = cp.lugar_recepcion || 'Riberalta';
  document.getElementById('cpDeposito').value = cp.no_deposito || '';
  document.getElementById('cpProveedor').value = cp.proveedor || '';
  document.getElementById('cpLoteProv').value = cp.lote_proveedor || '';
  document.getElementById('cpLoteTraz').value = cp.lote_trazabilidad || '';
  document.getElementById('cpDepto').value = cp.departamento || 'PANDO';
  document.getElementById('cpProv').value = cp.provincia || '';
  document.getElementById('cpMuni').value = cp.municipio || '';
  document.getElementById('cpGuia').value = cp.guia_transporte || '';
  document.getElementById('cpNotaVenta').value = cp.nota_venta || '';
  document.getElementById('cpCfo').value = cp.cfo || '';
  document.getElementById('cpCert').value = cp.codigo_certificadora || '';
  document.getElementById('cpConductor').value = cp.conductor || '';
  document.getElementById('cpCi').value = cp.ci_conductor || '';
  document.getElementById('cpPlaca').value = cp.placa || '';
  document.getElementById('cpMarca').value = cp.marca || '';
  document.getElementById('cpColor').value = cp.color || '';
  const chk = cp.condiciones_transporte || {};
  ['fisicos','quimicos','biologicos','estado_transporte','etiqueta_docs','cumple_mp'].forEach(k => {
    setChk(k, chk[k] !== false);
  });
  STATE.pesadas = Array.isArray(cp.pesadas) ? cp.pesadas.map(p => ({ sacos: Number(p.sacos)||0, kg: Number(p.kg)||0 })) : [];
  const res = cp.resumen || {};
  document.getElementById('cpImpurezas').value = (res.impurezas && Number(res.impurezas) > 0) ? res.impurezas : '';
  document.getElementById('cpCorte').value = (res.corte && Number(res.corte) > 0) ? res.corte : '';
  document.getElementById('cpPesoCaja').value = res.pesoCaja ?? 22.6;
  renderOrdersGrid();
  recalcCpTotals();
  toggleCpHeaderEdit(true);
  const banner = document.getElementById('cpEditingBanner');
  document.getElementById('cpEditingBannerText').textContent = `✏️ Editando CP ${cp.cp_numero || row.planilla} — al guardar se actualizará en Supabase y Google Drive`;
  banner.style.display = 'flex';
  document.getElementById('btnGuardarCp').textContent = `💾 Actualizar CP ${cp.cp_numero || row.planilla}`;
  loadFirmaFromPayload(cp);
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
function cancelEditCp() {
  STATE.editingCpId = null;
  STATE.editingPesadaIdx = null;
  document.getElementById('cpEditingBanner').style.display = 'none';
  document.getElementById('btnGuardarCp').textContent = '💾 Guardar CP y Siguiente';
  STATE.pesadas = [];
  document.getElementById('cpImpurezas').value = '';
  document.getElementById('cpCorte').value = '';
  clearCurrentFirma();
  renderOrdersGrid();
  recalcCpTotals();
}
function setChk(key, val) {
  STATE.cpChecks[key] = val;
  const grp = document.querySelector(`.yn-group[data-chk="${key}"]`);
  if (!grp) return;
  grp.querySelector('.yes').classList.toggle('active', val === true);
  grp.querySelector('.no').classList.toggle('active', val === false);
}
function toggleCpHeaderEdit(showFull) {
  const fullEl = document.getElementById('cpHeaderFull');
  const sumEl = document.getElementById('cpHeaderSummary');
  document.getElementById('btnHideHeader').style.display = 'inline-flex';
  if (showFull) {
    fullEl.style.display = 'block'; sumEl.style.display = 'none';
  } else {
    const prov = document.getElementById('cpProveedor').value.trim() || 'Sin proveedor';
    const lProv = document.getElementById('cpLoteProv').value.trim() || 'Sin lote';
    const lTraz = document.getElementById('cpLoteTraz').value.trim() || '—';
    document.getElementById('cpHeaderSummaryText').innerHTML = `<strong>${lProv}</strong> (${lTraz}) · ${STATE.cpTipo}<br>Proveedor: ${prov}`;
    fullEl.style.display = 'none'; sumEl.style.display = 'flex';
  }
}
function agregarPesada(e) {
  e.preventDefault();
  if (STATE.pesadas.length >= 40) { showToast('Máximo 40 pesadas por CP', true); return; }
  const sacos = parseInt(document.getElementById('inSacos').value, 10) || 0;
  const kg = parseFloat(document.getElementById('inKg').value);
  if (sacos <= 0 || Number.isNaN(kg) || kg <= 0) return;
  STATE.editingPesadaIdx = null;
  STATE.pesadas.push({ sacos, kg });
  document.getElementById('inKg').value = '';
  document.getElementById('inKg').focus();
  renderOrdersGrid(); recalcCpTotals();
}
function startEditPesada(idx) {
  if (!STATE.pesadas[idx]) return;
  STATE.editingPesadaIdx = idx;
  renderOrdersGrid();
  const kgEl = document.getElementById('editPesKg');
  if (kgEl) { kgEl.focus(); kgEl.select(); }
}
function saveEditPesada(idx) {
  const sEl = document.getElementById('editPesSacos');
  const kEl = document.getElementById('editPesKg');
  const sacos = parseInt(sEl && sEl.value, 10) || 0;
  const kg = parseFloat(kEl && kEl.value);
  if (sacos <= 0 || Number.isNaN(kg) || kg <= 0) {
    showToast('Ingresa sacos y kg válidos (> 0)', true);
    return;
  }
  STATE.pesadas[idx] = { sacos, kg };
  STATE.editingPesadaIdx = null;
  renderOrdersGrid();
  recalcCpTotals();
  showToast(`✅ Pesada #${idx + 1} (Orden ${Math.floor(idx / 10) + 1}) actualizada en su lugar`);
}
function cancelEditPesada() {
  STATE.editingPesadaIdx = null;
  renderOrdersGrid();
}
function onEditPesadaKey(ev, idx) {
  if (ev.key === 'Enter') { ev.preventDefault(); saveEditPesada(idx); }
  else if (ev.key === 'Escape') { ev.preventDefault(); cancelEditPesada(); }
}
function removePesada(idx) {
  if (STATE.editingPesadaIdx === idx) STATE.editingPesadaIdx = null;
  else if (typeof STATE.editingPesadaIdx === 'number' && STATE.editingPesadaIdx > idx) STATE.editingPesadaIdx--;
  STATE.pesadas.splice(idx, 1);
  renderOrdersGrid();
  recalcCpTotals();
}
function renderOrdersGrid() {
  document.getElementById('pesadasCounter').textContent = `${STATE.pesadas.length} / 40 pesadas`;
  let html = '';
  for (let o = 0; o < 4; o++) {
    const slice = STATE.pesadas.slice(o * 10, (o + 1) * 10);
    const sSum = slice.reduce((a, b) => a + b.sacos, 0);
    const kSum = slice.reduce((a, b) => a + b.kg, 0);
    html += `
      <div class="order-box">
        <div class="order-head"><span>Orden ${o + 1}</span><span>${slice.length}/10</span></div>
        <div class="order-list">
          ${slice.length ? slice.map((p, i) => {
            const absIdx = o * 10 + i;
            if (STATE.editingPesadaIdx === absIdx) {
              return `
                <div class="weigh-row" style="background:#EFF6FF; border-radius:6px; padding:4px; gap:4px; flex-wrap:wrap;">
                  <span style="font-size:11px; font-weight:700; color:var(--primary);">#${absIdx + 1}</span>
                  <input type="number" id="editPesSacos" value="${p.sacos}" min="1" onkeydown="onEditPesadaKey(event, ${absIdx})" title="Sacos" style="width:44px; padding:3px 4px; font-size:12px; border:1.5px solid var(--primary); border-radius:5px; text-align:center;">
                  <span style="font-size:10px; color:var(--ink-muted);">sc</span>
                  <input type="number" id="editPesKg" value="${p.kg}" step="0.1" min="0.1" onkeydown="onEditPesadaKey(event, ${absIdx})" title="Kilos" style="width:64px; padding:3px 4px; font-size:12px; border:1.5px solid var(--primary); border-radius:5px; text-align:right;">
                  <span style="font-size:10px; color:var(--ink-muted);">kg</span>
                  <button type="button" onclick="saveEditPesada(${absIdx})" title="Guardar en esta fila" style="background:#059669; color:#fff; border:none; border-radius:5px; padding:2px 7px; font-size:12px; font-weight:700; cursor:pointer;">✓</button>
                  <button type="button" onclick="cancelEditPesada()" title="Cancelar" style="background:#E2E8F0; color:#334155; border:none; border-radius:5px; padding:2px 6px; font-size:11px; cursor:pointer;">✕</button>
                </div>`;
            }
            return `
              <div class="weigh-row">
                <span>#${absIdx + 1} · <b>${p.sacos}</b> sc</span>
                <span style="display:inline-flex; align-items:center; gap:4px;">
                  <b>${fmtNum(p.kg, 1)}</b> kg
                  <button type="button" onclick="startEditPesada(${absIdx})" title="Editar esta fila en su misma posición" style="background:none; border:none; color:#1D4ED8; cursor:pointer; font-size:12px; padding:0 2px; line-height:1;">✏️</button>
                  <button type="button" class="weigh-del" onclick="removePesada(${absIdx})" title="Eliminar fila">×</button>
                </span>
              </div>`;
          }).join('') : '<div style="font-size:11px; color:var(--ink-muted); padding:8px; text-align:center;">Vacío</div>'}
        </div>
        <div class="order-foot"><span>${sSum} sc</span><span>${fmtNum(kSum, 1)} kg</span></div>
      </div>`;
  }
  document.getElementById('ordersGrid').innerHTML = html;
}
function calcCpMetrics() {
  const totalSacos = STATE.pesadas.reduce((a, b) => a + b.sacos, 0);
  const pesoBruto = STATE.pesadas.reduce((a, b) => a + b.kg, 0);
  const descSacos = Number((totalSacos * 0.3).toFixed(2));
  const impurezas = parseFloat(document.getElementById('cpImpurezas').value) || 0;
  const corte = parseFloat(document.getElementById('cpCorte').value) || 0;
  const totalDesc = Number((descSacos + impurezas + corte).toFixed(2));
  const pesoNeto = Number((pesoBruto - totalDesc).toFixed(2));
  const pesoCaja = parseFloat(document.getElementById('cpPesoCaja').value) || 22.6;
  const totalCajas = pesoCaja > 0 ? Number((pesoNeto / pesoCaja).toFixed(2)) : 0;
  return { totalSacos, pesoBruto, descSacos, impurezas, corte, totalDesc, pesoNeto, pesoCaja, totalCajas };
}
function recalcCpTotals() {
  const m = calcCpMetrics();
  document.getElementById('resTotalSacos').textContent = m.totalSacos;
  document.getElementById('resBruto').textContent = `${fmtNum(m.pesoBruto, 2)} kg`;
  document.getElementById('resDescSacos').textContent = `${fmtNum(m.descSacos, 2)} kg`;
  document.getElementById('resTotalDesc').textContent = `${fmtNum(m.totalDesc, 2)} kg`;
  document.getElementById('resPesoNeto').textContent = `${fmtNum(m.pesoNeto, 2)} kg`;
  document.getElementById('resTotalCajas').textContent = fmtNum(m.totalCajas, 2);
}
function buildCurrentCpObject() {
  return {
    cp_numero: cleanCpNum(document.getElementById('cpNumero').value) || '000001',
    fecha_recepcion: document.getElementById('cpFecha').value,
    tipo_mp: STATE.cpTipo,
    responsable_control: STATE.user ? STATE.user.nombre : 'Elmo F. Espinoza Trujillo',
    responsable_seguimiento: '',
    lugar_recepcion: document.getElementById('cpLugar').value.trim(),
    no_deposito: document.getElementById('cpDeposito').value.trim(),
    proveedor: document.getElementById('cpProveedor').value.trim(),
    lote_proveedor: document.getElementById('cpLoteProv').value.trim(),
    lote_trazabilidad: document.getElementById('cpLoteTraz').value.trim(),
    departamento: document.getElementById('cpDepto').value.trim(),
    provincia: document.getElementById('cpProv').value.trim(),
    municipio: document.getElementById('cpMuni').value.trim(),
    guia_transporte: cleanGuiaNum(document.getElementById('cpGuia').value),
    nota_venta: document.getElementById('cpNotaVenta').value.trim(),
    cfo: document.getElementById('cpCfo').value.trim(),
    codigo_certificadora: document.getElementById('cpCert').value.trim(),
    conductor: document.getElementById('cpConductor').value.trim(),
    ci_conductor: document.getElementById('cpCi').value.trim(),
    placa: document.getElementById('cpPlaca').value.trim(),
    marca: document.getElementById('cpMarca').value.trim(),
    color: document.getElementById('cpColor').value.trim(),
    condiciones_transporte: { ...STATE.cpChecks },
    pesadas: [...STATE.pesadas],
    resumen: calcCpMetrics(),
    ...buildFirmaMetadata(),
  };
}
async function syncRegToDrive(codigo, datos, rowId) {
  try {
    let enrichedDatos = { ...(datos || {}) };
    if (LOTE_BASED_REGS.includes(codigo) && enrichedDatos.lote_proveedor) {
      try {
        const lp = enrichedDatos.lote_proveedor;
        const rows = await sbFetch(`registros_produccion?select=fecha_registro,kilos_entrada,kilos_salida,merma_kg,merma_pct,cumple_norma,datos_payload&codigo_registro=eq.${encodeURIComponent(codigo)}&drive_tab_name=eq.${encodeURIComponent(lp)}&order=created_at.asc`);
        if (Array.isArray(rows) && rows.length) {
          if (codigo === 'RC.PD.05') {
            rows.sort((a, b) => (Number((a.datos_payload || {}).proceso_numero) || 999) - (Number((b.datos_payload || {}).proceso_numero) || 999));
          }
          if (codigo === 'RC.PD.07') {
            rows.sort((a, b) => (Number((a.datos_payload || {}).n_plla) || 999) - (Number((b.datos_payload || {}).n_plla) || 999));
          }
          enrichedDatos.filas_lote = rows;
        }
        if (codigo === 'RC.PD.07') {
          const rows06 = await sbFetch(`registros_produccion?select=fecha_registro,datos_payload&codigo_registro=eq.RC.PD.06&drive_tab_name=eq.${encodeURIComponent(lp)}&order=created_at.asc`);
          enrichedDatos.ingresos_06 = (rows06 || []).map(r => {
            const dp = r.datos_payload || {};
            return {
              fecha: dp.fecha_salida || r.fecha_registro || '',
              large: Number((dp.large || {}).kg) || 0,
              medium: Number((dp.medium || {}).kg) || 0,
              midget: Number((dp.midget || {}).kg) || 0,
              tiny: Number((dp.tiny || {}).kg) || 0,
            };
          });
        }
      } catch (_) {}
    }
    const targetSheetId = getDriveSheetId(codigo);
    let data = null;
    let lastErr = '';
    for (let attempt = 1; attempt <= 2; attempt++) {
      try {
        const res = await fetch('/api/sync-drive', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            codigo_registro: codigo,
            spreadsheet_id: targetSheetId,
            datos: enrichedDatos,
          }),
        });
        const rawText = await res.text();
        try { data = JSON.parse(rawText); } catch { data = null; }
        if (data && data.ok) break;
        lastErr = (data && data.error) || `HTTP ${res.status}`;
      } catch (e) {
        lastErr = e.message || String(e);
      }
      if (attempt < 2) await new Promise(r => setTimeout(r, 1200));
    }
    if (!data || !data.ok) throw new Error(lastErr || 'Respuesta inválida de Drive');
    if (rowId) {
      await sbFetch(`registros_produccion?id=eq.${encodeURIComponent(rowId)}`, {
        method: 'PATCH',
        body: JSON.stringify({
          estado_drive: 'SINCRONIZADO',
          drive_spreadsheet_id: data.spreadsheetId || targetSheetId,
        }),
      });
    }
    return { ok: true, tab: data.tab || enrichedDatos.lote_proveedor || '' };
  } catch (err) {
    return { ok: false, error: err.message };
  }
}

async function syncCpToDrive(cp, rowId) {
  return syncRegToDrive('RC.PD.01', cp, rowId);
}

async function retryCpDrive(idx) {
  const row = STATE.recentCps[idx];
  if (!row || !row.datos_payload) return;
  showToast('☁️ Enviando CP a Google Drive...');
  const dRes = await syncCpToDrive(row.datos_payload, row.id);
  if (dRes.ok) {
    showToast(`✅ CP ${dRes.tab} guardado en Google Drive!`);
    loadRecentCps();
  } else {
    showToast('Error enviando a Drive: ' + dRes.error, true);
  }
}

async function retryRegDrive(idx) {
  const row = STATE.loteRows[idx];
  if (!row || !row.datos_payload) return;
  showToast(`☁️ Enviando ${row.codigo_registro} a Google Drive...`);
  const dRes = await syncRegToDrive(row.codigo_registro, row.datos_payload, row.id);
  if (dRes.ok) {
    showToast(`✅ ${row.codigo_registro} (${dRes.tab}) sincronizado en Drive!`);
    loadLoteRowsForCurrentReg();
  } else {
    showToast('Error enviando a Drive: ' + dRes.error, true);
  }
}

function cancelEditRow(silent = false) {
  STATE.editingRowId = null;
  STATE.editingRowReg = null;
  const b = document.getElementById('sharedEditingBanner');
  if (b) b.style.display = 'none';
  const b03 = document.getElementById('btnSavePd03');
  if (b03) b03.textContent = '💾 Guardar Día';
  const b04 = document.getElementById('btnSavePd04');
  if (b04) b04.textContent = '💾 Guardar Día Digital';
  const b05 = document.getElementById('btnSavePd05');
  if (b05) b05.textContent = '💾 Guardar Corrida y Siguiente';
  const b07 = document.getElementById('btnSavePd07');
  if (b07) b07.textContent = '💾 Guardar Movimiento';
  const b11 = document.getElementById('btnSaveCc11');
  if (b11) b11.textContent = '💾 Guardar Muestreo';
  const b14 = document.getElementById('btnSaveCc14');
  if (b14) b14.textContent = '💾 Guardar Humedad';
  const b17 = document.getElementById('btnSaveCc17');
  if (b17) b17.textContent = '💾 Guardar Carga Autoclave';
  clearCurrentFirma();
  if (!silent) {
    refreshCurrentRegCalculations();
    showToast('Edición cancelada');
  }
}

async function guardarCpSupabase() {
  if (!STATE.pesadas.length) { showToast('Agrega al menos 1 pesada', true); return; }
  if (!requireFirmaBeforeSave()) return;
  const cp = buildCurrentCpObject();
  const isEditing = Boolean(STATE.editingCpId);
  const btn = document.getElementById('btnGuardarCp');
  btn.disabled = true; btn.textContent = isEditing ? '⏳ Actualizando en Supabase y Drive...' : '⏳ Guardando en Supabase y Drive...';
  try {
    const loteId = await ensureLoteId(cp.lote_proveedor, cp.lote_trazabilidad, cp.tipo_mp, cp.resumen.pesoNeto);
    const rowBody = {
      lote_id: loteId,
      codigo_registro: 'RC.PD.01',
      fecha_registro: cp.fecha_recepcion || todayISO(),
      planilla: cp.cp_numero,
      responsable_control: cp.responsable_control || STATE.user.nombre,
      responsable_seguimiento: '',
      kilos_entrada: cp.resumen.pesoBruto,
      kilos_salida: cp.resumen.pesoNeto,
      merma_kg: cp.resumen.totalDesc,
      merma_pct: cp.resumen.pesoBruto > 0 ? Number(((cp.resumen.totalDesc / cp.resumen.pesoBruto) * 100).toFixed(2)) : 0,
      total_cajas: Math.round(cp.resumen.totalCajas),
      datos_payload: cp,
      cumple_norma: Boolean(cp.condiciones_transporte.cumple_mp),
      estado_drive: 'PENDIENTE',
      drive_tab_name: cp.cp_numero,
      origen: 'APP_WEB',
    };
    let rowId = STATE.editingCpId;
    if (isEditing) {
      await sbFetch(`registros_produccion?id=eq.${encodeURIComponent(rowId)}`, {
        method: 'PATCH',
        body: JSON.stringify(rowBody),
      });
    } else {
      const inserted = await sbFetch('registros_produccion', {
        method: 'POST',
        headers: { 'Prefer': 'return=representation' },
        body: JSON.stringify(rowBody),
      });
      rowId = inserted && inserted[0] ? inserted[0].id : null;
    }

    // Enviar en vivo al Google Sheet de Drive (crea o actualiza la pestaña del CP)
    const driveRes = await syncCpToDrive(cp, rowId);

    // Sincronizar también al encabezado compartido si hay lote definido + guardar borrador actual
    if (cp.lote_proveedor) document.getElementById('shLoteProv').value = cp.lote_proveedor;
    if (cp.lote_trazabilidad) document.getElementById('shLoteTraz').value = cp.lote_trazabilidad;
    saveSharedHeaderLocal();
    saveCpHeaderDraft();

    if (driveRes.ok) {
      showToast(isEditing ? `✅ CP ${cp.cp_numero} actualizado en Supabase + Google Drive!` : `✅ CP ${cp.cp_numero} guardado en Supabase + Google Drive!`);
    } else {
      showToast(`✅ Guardado en Supabase (Drive pendiente: ${driveRes.error})`, true);
    }
    STATE.editingCpId = null;
    document.getElementById('cpEditingBanner').style.display = 'none';
    document.getElementById('cpNumero').value = nextCpNumber(cp.cp_numero);
    STATE.pesadas = [];
    document.getElementById('cpImpurezas').value = '';
    document.getElementById('cpCorte').value = '';
    clearCurrentFirma();
    renderOrdersGrid(); recalcCpTotals(); toggleCpHeaderEdit(false); loadRecentCps();
  } catch (err) {
    // Si falló por falta de internet, guardar en cola local del celular para auto-envío
    if (!navigator.onLine || /Failed to fetch|NetworkError|Load failed/i.test(String(err.message))) {
      enqueueOfflineCp(cp);
      showToast(`📱 Sin internet: CP ${cp.cp_numero} guardado en el celular. Se enviará solo al reconectar.`);
      document.getElementById('cpNumero').value = nextCpNumber(cp.cp_numero);
      STATE.pesadas = [];
      document.getElementById('cpImpurezas').value = '';
      document.getElementById('cpCorte').value = '';
      clearCurrentFirma();
      renderOrdersGrid(); recalcCpTotals(); toggleCpHeaderEdit(false);
    } else {
      showToast('Error al guardar CP: ' + err.message, true);
    }
  } finally {
    btn.disabled = false; btn.textContent = '💾 Guardar CP y Siguiente';
  }
}

// ── COLA OFFLINE EN CELULAR + AUTO-ENVÍO AL VOLVER EL INTERNET ──
function getOfflineQueue() {
  try { return JSON.parse(localStorage.getItem(OFFLINE_QUEUE_KEY) || '[]'); } catch { return []; }
}
function setOfflineQueue(q) {
  localStorage.setItem(OFFLINE_QUEUE_KEY, JSON.stringify(q));
  updateOfflineBanner();
}
function enqueueOfflineCp(cp) {
  const q = getOfflineQueue();
  q.push({ tipo: 'RC.PD.01', cp, savedAt: new Date().toISOString() });
  setOfflineQueue(q);
}
function enqueueOfflineReg(codigo, loteMeta, rowBody, driveDatos) {
  const q = getOfflineQueue();
  q.push({ tipo: codigo, loteMeta, rowBody, driveDatos, savedAt: new Date().toISOString() });
  setOfflineQueue(q);
}
function updateOfflineBanner() {
  const banner = document.getElementById('offlineBanner');
  const txt = document.getElementById('offlineBannerText');
  const btn = document.getElementById('btnSyncOffline');
  if (!banner) return;
  const q = getOfflineQueue();
  if (!navigator.onLine) {
    banner.style.display = 'flex';
    txt.textContent = `📡 Sin internet (${q.length} pendiente${q.length === 1 ? '' : 's'} en este celular). Se enviará solo al volver la señal.`;
    btn.style.display = 'none';
  } else if (q.length > 0) {
    banner.style.display = 'flex';
    txt.textContent = `☁️ Hay ${q.length} registro${q.length === 1 ? '' : 's'} guardado${q.length === 1 ? '' : 's'} sin conexión listo${q.length === 1 ? '' : 's'} para enviar.`;
    btn.style.display = 'inline-flex';
  } else {
    banner.style.display = 'none';
  }
}
async function syncOfflineQueue(manual = false) {
  if (!navigator.onLine) { updateOfflineBanner(); return; }
  const q = getOfflineQueue();
  if (!q.length) { updateOfflineBanner(); return; }
  if (manual) showToast(`☁️ Enviando ${q.length} registro(s) pendiente(s)...`);
  const remaining = [];
  let sent = 0;
  for (const item of q) {
    try {
      if (item.tipo === 'RC.PD.01' && item.cp) {
        const cp = item.cp;
        const loteId = await ensureLoteId(cp.lote_proveedor, cp.lote_trazabilidad, cp.tipo_mp, cp.resumen.pesoNeto);
        const inserted = await sbFetch('registros_produccion', {
          method: 'POST',
          headers: { 'Prefer': 'return=representation' },
          body: JSON.stringify({
            lote_id: loteId,
            codigo_registro: 'RC.PD.01',
            fecha_registro: cp.fecha_recepcion || todayISO(),
            planilla: cp.cp_numero,
            responsable_control: cp.responsable_control || (STATE.user ? STATE.user.nombre : ''),
            responsable_seguimiento: STATE.user ? STATE.user.nombre : '',
            kilos_entrada: cp.resumen.pesoBruto,
            kilos_salida: cp.resumen.pesoNeto,
            merma_kg: cp.resumen.totalDesc,
            merma_pct: cp.resumen.pesoBruto > 0 ? Number(((cp.resumen.totalDesc / cp.resumen.pesoBruto) * 100).toFixed(2)) : 0,
            total_cajas: Math.round(cp.resumen.totalCajas),
            datos_payload: cp,
            cumple_norma: Boolean(cp.condiciones_transporte.cumple_mp),
            estado_drive: 'PENDIENTE',
            drive_tab_name: cp.cp_numero,
            origen: 'APP_WEB',
          }),
        });
        const rowId = inserted && inserted[0] ? inserted[0].id : null;
        await syncCpToDrive(cp, rowId);
      } else if (item.rowBody && item.loteMeta) {
        const lm = item.loteMeta;
        const loteId = await ensureLoteId(lm.lote_proveedor, lm.lote_trazabilidad, lm.caracteristica, lm.cantidad_kg_lote);
        const inserted = await sbFetch('registros_produccion', {
          method: 'POST',
          headers: { 'Prefer': 'return=representation' },
          body: JSON.stringify({ ...item.rowBody, lote_id: loteId }),
        });
        const rowId = inserted && inserted[0] ? inserted[0].id : null;
        await syncRegToDrive(item.tipo, item.driveDatos || item.rowBody.datos_payload, rowId);
      }
      sent++;
    } catch (_) {
      remaining.push(item);
    }
  }
  setOfflineQueue(remaining);
  if (sent > 0) {
    showToast(`✅ Conexión restablecida: ${sent} registro(s) enviados a Supabase + Drive`);
    if (STATE.activeView === 'TRAZ') loadTrazabilidad();
    else if (STATE.selectedReg && STATE.selectedReg.codigo_registro === 'RC.PD.01') loadRecentCps();
    else loadLoteRowsForCurrentReg();
  }
}
window.addEventListener('online', () => { updateOfflineBanner(); syncOfflineQueue(false); });
window.addEventListener('offline', () => { updateOfflineBanner(); });

function toggleCpGroup(key) {
  if (STATE.openCpGroups.has(key)) STATE.openCpGroups.delete(key);
  else STATE.openCpGroups.add(key);
  renderRecentCpsGrouped();
}

function renderRecentCpsGrouped() {
  const box = document.getElementById('recentCpsList');
  if (!STATE.recentCps.length) { box.innerHTML = 'Aún no hay CPs guardados.'; return; }

  const groups = new Map();
  STATE.recentCps.forEach((r, idx) => {
    const dp = r.datos_payload || {};
    const lp = (dp.lote_proveedor || 'SIN LOTE').trim() || 'SIN LOTE';
    const lt = (dp.lote_trazabilidad || '').trim();
    const key = `${lp}||${lt}`;
    if (!groups.has(key)) {
      groups.set(key, { key, lp, lt, items: [], totNeto: 0, totCajas: 0, syncedCount: 0, lastDate: r.fecha_registro || '' });
    }
    const g = groups.get(key);
    g.items.push({ r, idx });
    g.totNeto += Number(r.kilos_salida) || 0;
    g.totCajas += Number(r.total_cajas) || 0;
    if (r.estado_drive === 'SINCRONIZADO') g.syncedCount++;
    if ((r.fecha_registro || '') > g.lastDate) g.lastDate = r.fecha_registro;
  });

  const groupList = Array.from(groups.values());
  box.innerHTML = groupList.map(g => {
    const isOpen = STATE.openCpGroups.has(g.key);
    const pend = g.items.length - g.syncedCount;
    const safeKey = g.key.replace(/\\/g, '\\\\').replace(/'/g, "\\'");
    const rowsHtml = g.items.map(({ r, idx }) => {
      const dp = r.datos_payload || {};
      const synced = r.estado_drive === 'SINCRONIZADO';
      return `
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
          <div>
            <strong style="font-family:'JetBrains Mono',monospace; color:var(--primary);">CP ${dp.cp_numero || r.planilla}</strong>
            · ${fmtDateLatam(r.fecha_registro)}
            <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
            <div style="font-size:11.5px; color:var(--ink-muted);">Neto: ${fmtNum(r.kilos_salida, 1)} kg · Cajas: ${r.total_cajas ?? 0}${dp.tipo_mp ? ` · ${dp.tipo_mp}` : ''}</div>
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button type="button" class="btn btn-sm btn-outline" onclick="editSavedCp(${idx})">✏️ Editar</button>
            <button type="button" class="btn btn-sm btn-outline" onclick="retryCpDrive(${idx})" title="Enviar o actualizar en Google Drive">${synced ? '🔄 Drive' : '☁️ Drive'}</button>
            <button type="button" class="btn btn-sm btn-outline" onclick="openSavedCpExcel(${idx})">📊 Excel</button>
            <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
          </div>
        </div>`;
    }).join('');

    return `
      <div class="lote-group ${isOpen ? 'open' : ''}">
        <button type="button" class="lote-group-btn" onclick="toggleCpGroup('${safeKey}')">
          <div style="min-width:0;">
            <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
              <strong style="font-size:13.5px; color:var(--primary);">📦 ${g.lp}</strong>
              ${g.lt ? `<span class="chip">${g.lt}</span>` : ''}
              <span class="chip green">${g.items.length} CP${g.items.length === 1 ? '' : 's'}</span>
              ${pend === 0 ? '<span class="chip green">✅ Drive</span>' : `<span class="chip warn">⏳ ${pend} pend.</span>`}
            </div>
            <div style="font-size:11.5px; color:var(--ink-muted); margin-top:3px; font-family:'JetBrains Mono',monospace;">
              Neto Lote: <b>${fmtNum(g.totNeto, 1)} kg</b> · Cajas: <b>${g.totCajas}</b> · Últ: ${fmtDateLatam(g.lastDate)}
            </div>
          </div>
          <span class="lote-group-chevron">▾</span>
        </button>
        <div class="lote-group-body">${rowsHtml}</div>
      </div>`;
  }).join('');
}

async function loadRecentCps() {
  const box = document.getElementById('recentCpsList');
  try {
    const rows = await sbFetch('registros_produccion?select=*&codigo_registro=eq.RC.PD.01&order=planilla.desc,created_at.desc&limit=120');
    STATE.recentCps = rows || [];
    if (!STATE.editingCpId && !STATE.pesadas.length && STATE.recentCps.length) {
      let maxNum = 0;
      STATE.recentCps.forEach(r => {
        if (r.datos_payload && r.datos_payload.es_prueba_2026) return;
        const raw = (r.datos_payload && r.datos_payload.cp_numero) || r.planilla || '0';
        const n = parseInt(String(raw).replace(/\D/g, ''), 10) || 0;
        if (n > maxNum) maxNum = n;
      });
      if (maxNum > 0) {
        document.getElementById('cpNumero').value = String(maxNum + 1).padStart(6, '0');
      }
    }
    rebuildCpLearningLists(STATE.recentCps);
    renderRecentCpsGrouped();
  } catch (err) { box.innerHTML = err.message; }
}

// ── APRENDIZAJE AUTOMÁTICO DE LISTAS RC.PD.01 + RECORDAR ENCABEZADO ──
const CP_DRIVER_PROFILES = {};
function saveCpHeaderDraft() {
  try {
    const d = {
      lugar: document.getElementById('cpLugar').value.trim(),
      deposito: document.getElementById('cpDeposito').value,
      proveedor: document.getElementById('cpProveedor').value.trim(),
      loteProv: document.getElementById('cpLoteProv').value.trim(),
      loteTraz: document.getElementById('cpLoteTraz').value.trim(),
      depto: document.getElementById('cpDepto').value.trim(),
      prov: document.getElementById('cpProv').value.trim(),
      muni: document.getElementById('cpMuni').value.trim(),
      guia: document.getElementById('cpGuia').value.trim(),
      notaVenta: document.getElementById('cpNotaVenta').value.trim(),
      cert: document.getElementById('cpCert').value.trim() || 'BO-BIO-140',
      conductor: document.getElementById('cpConductor').value.trim(),
      ci: document.getElementById('cpCi').value.trim(),
      placa: document.getElementById('cpPlaca').value.trim(),
      marca: document.getElementById('cpMarca').value.trim(),
      color: document.getElementById('cpColor').value.trim(),
    };
    localStorage.setItem(CP_HEADER_DRAFT_KEY, JSON.stringify(d));
  } catch (_) {}
}
function loadCpHeaderDraft() {
  try {
    const raw = localStorage.getItem(CP_HEADER_DRAFT_KEY);
    if (!raw) return;
    const d = JSON.parse(raw);
    if (d.lugar) document.getElementById('cpLugar').value = d.lugar;
    if (d.deposito === '1' || d.deposito === '2') document.getElementById('cpDeposito').value = d.deposito;
    if (d.proveedor) document.getElementById('cpProveedor').value = d.proveedor;
    if (d.loteProv) document.getElementById('cpLoteProv').value = d.loteProv;
    if (d.loteTraz) document.getElementById('cpLoteTraz').value = d.loteTraz;
    if (d.depto) document.getElementById('cpDepto').value = d.depto;
    if (d.prov) document.getElementById('cpProv').value = d.prov;
    if (d.muni) document.getElementById('cpMuni').value = d.muni;
    if (d.guia) document.getElementById('cpGuia').value = d.guia;
    if (d.notaVenta) document.getElementById('cpNotaVenta').value = d.notaVenta;
    document.getElementById('cpCert').value = d.cert || 'BO-BIO-140';
    if (d.conductor) document.getElementById('cpConductor').value = d.conductor;
    if (d.ci) document.getElementById('cpCi').value = d.ci;
    if (d.placa) document.getElementById('cpPlaca').value = d.placa;
    if (d.marca) document.getElementById('cpMarca').value = d.marca;
    if (d.color) document.getElementById('cpColor').value = d.color;
  } catch (_) {}
}
function fillDatalist(id, valuesSet) {
  const dl = document.getElementById(id);
  if (!dl) return;
  const arr = Array.from(valuesSet).map(v => String(v || '').trim()).filter(Boolean);
  dl.innerHTML = arr.map(v => `<option value="${v.replace(/"/g, '&quot;')}"></option>`).join('');
}
function rebuildCpLearningLists(rows) {
  const sets = {
    lugar: new Set(['Riberalta']),
    proveedor: new Set(),
    loteProv: new Set(),
    loteTraz: new Set(),
    depto: new Set(['PANDO', 'BENI', 'LA PAZ']),
    prov: new Set(['Madre de Dios', 'Vaca Díez', 'Nicolás Suárez', 'Manuripi', 'Federico Román']),
    muni: new Set(['El Sena', 'Riberalta', 'Puerto Gonzalo Moreno', 'San Lorenzo', 'Cobija']),
    guia: new Set(['1', '2', '3', '4', '5']),
    notaVenta: new Set(['1', '2', '3', '4', '5']),
    conductor: new Set(),
    ci: new Set(),
    placa: new Set(),
    marca: new Set(),
    color: new Set(),
  };
  (rows || []).forEach(r => {
    const dp = r.datos_payload || {};
    if (dp.lugar_recepcion) sets.lugar.add(dp.lugar_recepcion);
    if (dp.proveedor) sets.proveedor.add(dp.proveedor);
    if (dp.lote_proveedor && dp.lote_proveedor !== 'POR DEFINIR') sets.loteProv.add(dp.lote_proveedor);
    if (dp.lote_trazabilidad) sets.loteTraz.add(dp.lote_trazabilidad);
    if (dp.departamento) sets.depto.add(dp.departamento);
    if (dp.provincia) sets.prov.add(dp.provincia);
    if (dp.municipio) sets.muni.add(dp.municipio);
    if (dp.guia_transporte) sets.guia.add(cleanGuiaNum(dp.guia_transporte));
    if (dp.nota_venta) sets.notaVenta.add(dp.nota_venta);
    if (dp.conductor) {
      sets.conductor.add(dp.conductor);
      CP_DRIVER_PROFILES[dp.conductor.trim().toLowerCase()] = {
        ci: dp.ci_conductor || '',
        placa: dp.placa || '',
        marca: dp.marca || '',
        color: dp.color || '',
      };
    }
    if (dp.ci_conductor) sets.ci.add(dp.ci_conductor);
    if (dp.placa) sets.placa.add(dp.placa);
    if (dp.marca) sets.marca.add(dp.marca);
    if (dp.color) sets.color.add(dp.color);
  });
  fillDatalist('dlCpLugar', sets.lugar);
  fillDatalist('dlCpProveedor', sets.proveedor);
  fillDatalist('dlCpLoteProv', sets.loteProv);
  fillDatalist('dlCpLoteTraz', sets.loteTraz);
  fillDatalist('dlCpDepto', sets.depto);
  fillDatalist('dlCpProv', sets.prov);
  fillDatalist('dlCpMuni', sets.muni);
  fillDatalist('dlCpGuia', sets.guia);
  fillDatalist('dlCpNotaVenta', sets.notaVenta);
  fillDatalist('dlCpConductor', sets.conductor);
  fillDatalist('dlCpCi', sets.ci);
  fillDatalist('dlCpPlaca', sets.placa);
  fillDatalist('dlCpMarca', sets.marca);
  fillDatalist('dlCpColor', sets.color);
}
function onCpConductorPick() {
  const name = (document.getElementById('cpConductor').value || '').trim().toLowerCase();
  const prof = CP_DRIVER_PROFILES[name];
  if (!prof) return;
  if (prof.ci) document.getElementById('cpCi').value = prof.ci;
  if (prof.placa) document.getElementById('cpPlaca').value = prof.placa;
  if (prof.marca) document.getElementById('cpMarca').value = prof.marca;
  if (prof.color) document.getElementById('cpColor').value = prof.color;
}

