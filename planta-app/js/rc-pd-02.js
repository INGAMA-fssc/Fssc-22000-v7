// ═══════════════════════════════════════════════════════════
// 1B) LÓGICA INTELIGENTE RC.PD.02 (SELECTOR LOTE + TABLA DRIVE + RECIENTES)
// ═══════════════════════════════════════════════════════════
function onSelectPd02Lote(idxStr) {
  const idx = parseInt(idxStr, 10);
  if (Number.isNaN(idx) || !STATE.pd02Groups[idx]) return;
  STATE.pd02ActiveGroupIdx = idx;
  renderPd02SelectedLote();
}

async function loadPd02ForSelectedLote() {
  const box = document.getElementById('pd02CpsTable');
  const sel = document.getElementById('pd02LoteSelect');
  box.innerHTML = '<div style="padding:14px; color:#64748B;">Consolidando lotes desde RC.PD.01...</div>';
  try {
    const [allCps, saved02] = await Promise.all([
      sbFetch('registros_produccion?select=*&codigo_registro=eq.RC.PD.01&order=planilla.asc,created_at.asc&limit=300'),
      sbFetch('registros_produccion?select=*&codigo_registro=eq.RC.PD.02&order=updated_at.desc,created_at.desc&limit=200'),
    ]);
    STATE.pd02SavedRows = saved02 || [];
    const syncedMap = new Map();
    STATE.pd02SavedRows.forEach(s => {
      syncedMap.set(String(s.drive_tab_name || '').trim(), s);
    });

    const groups = new Map();
    (allCps || []).forEach(r => {
      const dp = r.datos_payload || {};
      const m = dp.resumen || {};
      const lp = String(dp.lote_proveedor || 'POR DEFINIR').trim() || 'POR DEFINIR';
      const lt = String(dp.lote_trazabilidad || '').trim();
      const key = `${lp}||${lt}`;
      if (!groups.has(key)) {
        const st = syncedMap.get(lp) || null;
        groups.set(key, {
          key, lp, lt,
          proveedor: dp.proveedor || '',
          tipo_mp: dp.tipo_mp || 'CONVENCIONAL',
          respControl: dp.responsable_control || (STATE.user ? STATE.user.nombre : ''),
          cps: [],
          totSacos: 0, totBruto: 0, totDesc: 0, totNeto: 0, totCajas: 0,
          saved02Id: st ? st.id : null,
          syncedDrive: st ? st.estado_drive === 'SINCRONIZADO' : false,
          lastDate: r.fecha_registro || '',
        });
      }
      const g = groups.get(key);
      if (!g.proveedor && dp.proveedor) g.proveedor = dp.proveedor;
      const sc = Number(m.totalSacos) || 0;
      const br = Number(r.kilos_entrada ?? m.pesoBruto) || 0;
      const ds = Number(r.merma_kg ?? m.totalDesc) || 0;
      const nt = Number(r.kilos_salida ?? m.pesoNeto) || 0;
      const cj = Number(m.totalCajas ?? r.total_cajas) || 0;
      g.cps.push(r);
      g.totSacos += sc; g.totBruto += br; g.totDesc += ds; g.totNeto += nt; g.totCajas += cj;
      if ((r.fecha_registro || '') > g.lastDate) g.lastDate = r.fecha_registro;
    });

    STATE.pd02Groups = Array.from(groups.values()).sort((a, b) => (b.lastDate || '').localeCompare(a.lastDate || ''));
    if (!STATE.pd02Groups.length) {
      sel.innerHTML = '<option value="">Sin lotes en RC.PD.01 aún</option>';
      document.getElementById('pd02TrazInfo').innerHTML = 'Lote de Trazabilidad: <b>—</b>';
      document.getElementById('pd02TotCps').textContent = '0';
      document.getElementById('pd02TotSacos').textContent = '0';
      document.getElementById('pd02TotNeto').textContent = '0 kg';
      document.getElementById('pd02TotCajas').textContent = '0';
      box.innerHTML = '<div style="padding:14px; color:#64748B;">Aún no hay CPs registrados en RC.PD.01.</div>';
      renderPd02SavedSheet();
      return;
    }
    if (STATE.pd02ActiveGroupIdx >= STATE.pd02Groups.length) STATE.pd02ActiveGroupIdx = 0;
    sel.innerHTML = STATE.pd02Groups.map((g, i) =>
      `<option value="${i}">📦 ${g.lp}${g.proveedor && g.proveedor !== g.lp ? ` — ${g.proveedor}` : ''}</option>`
    ).join('');
    sel.value = String(STATE.pd02ActiveGroupIdx);
    renderPd02SelectedLote();
    renderPd02SavedSheet();
  } catch (err) {
    box.innerHTML = '<div style="padding:14px; color:#B91C1C;">Error cargando RC.PD.02: ' + err.message + '</div>';
  }
}

function renderPd02SelectedLote() {
  const g = STATE.pd02Groups[STATE.pd02ActiveGroupIdx || 0];
  const box = document.getElementById('pd02CpsTable');
  if (!g) return;
  document.getElementById('pd02TrazInfo').innerHTML = `
    Lote de Trazabilidad: <strong style="color:var(--primary);">${g.lt || 'Sin asignar'}</strong>
    · Tipo: <b>${g.tipo_mp}</b>
    · <span class="chip ${g.syncedDrive ? 'green' : 'warn'}">${g.syncedDrive ? '✅ Enviado a Drive' : '⏳ Pendiente de enviar'}</span>`;
  const totCpsAll = STATE.pd02Groups.reduce((a, x) => a + x.cps.length, 0);
  const totSacosAll = STATE.pd02Groups.reduce((a, x) => a + x.totSacos, 0);
  const totNetoAll = STATE.pd02Groups.reduce((a, x) => a + x.totNeto, 0);
  const totCajasAll = STATE.pd02Groups.reduce((a, x) => a + x.totCajas, 0);
  document.getElementById('pd02TotCps').textContent = totCpsAll;
  document.getElementById('pd02TotSacos').textContent = totSacosAll;
  document.getElementById('pd02TotNeto').textContent = `${fmtNum(totNetoAll, 2)} kg`;
  document.getElementById('pd02TotCajas').textContent = fmtNum(totCajasAll, 2);
  box.innerHTML = buildPd02ExcelHtml();
}

function renderPd02SavedSheet() {
  const box = document.getElementById('recentPd02List');
  if (!box) return;
  if (!STATE.pd02SavedRows.length) {
    box.innerHTML = 'Aún no se ha enviado ningún lote desde RC.PD.02.';
    return;
  }
  box.innerHTML = STATE.pd02SavedRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const synced = r.estado_drive === 'SINCRONIZADO';
    const lp = dp.lote_proveedor || r.drive_tab_name || '—';
    const lt = dp.lote_trazabilidad || '';
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:9px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <strong style="color:var(--primary);">📦 ${lp}</strong>
          ${lt ? `<span class="chip" style="margin-left:4px;">${lt}</span>` : ''}
          <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
          <div style="font-size:11.5px; color:var(--ink-muted); font-family:'JetBrains Mono',monospace;">
            ${dp.total_cps ?? '—'} CPs · Neto: <b>${fmtNum(r.kilos_salida, 2)} kg</b> · Cajas: <b>${fmtNum((dp.totales && dp.totales.totCajas) ?? r.total_cajas ?? 0, 2)}</b> · ${fmtDateLatam(r.fecha_registro)}
          </div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn btn-sm btn-outline" onclick="retryPd02Drive(${i})">${synced ? '🔄 Drive' : '☁️ Drive'}</button>
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}

async function retryPd02Drive(idx) {
  const r = STATE.pd02SavedRows[idx];
  if (!r || !r.datos_payload) return;
  showToast('☁️ Enviando RC.PD.02 a Google Drive...');
  const dRes = await syncRegToDrive('RC.PD.02', r.datos_payload, r.id);
  if (dRes.ok) {
    showToast(`✅ Lote ${dRes.tab} actualizado en RC.PD.02 de Drive!`);
    await loadPd02ForSelectedLote();
  } else {
    showToast('Error enviando a Drive: ' + dRes.error, true);
  }
}

function openPd02GroupExcel(idx) {
  STATE.pd02ActiveGroupIdx = idx;
  openExcelPreview('RC.PD.02');
}

async function guardarPd02(groupIdx = null) {
  const idx = (groupIdx !== null && groupIdx !== undefined) ? groupIdx : (STATE.pd02ActiveGroupIdx || 0);
  const g = STATE.pd02Groups[idx];
  if (!g || !g.cps.length) { showToast('No hay lote con CPs en RC.PD.01 para consolidar', true); return; }
  STATE.pd02ActiveGroupIdx = idx;

  const cpsResumen = g.cps.map(r => {
    const dp = r.datos_payload || {};
    const m = dp.resumen || {};
    const nt = Number(r.kilos_salida ?? m.pesoNeto) || 0;
    const pc = Number(m.pesoCaja) || 22.6;
    const cj = Number(m.totalCajas ?? (pc > 0 ? nt / pc : 0)) || 0;
    return {
      cp_numero: cleanCpNum(dp.cp_numero || r.planilla),
      fecha: dp.fecha_recepcion || r.fecha_registro,
      guia: cleanGuiaNum(dp.guia_transporte),
      proveedor: dp.proveedor || '',
      lote_proveedor: dp.lote_proveedor || '',
      lote_trazabilidad: dp.lote_trazabilidad || '',
      municipio: dp.municipio || '',
      cfo: dp.cfo || '',
      sacos: Number(m.totalSacos) || 0,
      bruto: Number((Number(r.kilos_entrada ?? m.pesoBruto) || 0).toFixed(2)),
      total_desc: Number((Number(r.merma_kg ?? m.totalDesc) || 0).toFixed(2)),
      neto: Number(nt.toFixed(2)),
      peso_caja: Number(pc.toFixed(2)),
      cajas: Number(cj.toFixed(2)),
      cumple: r.cumple_norma !== false,
    };
  });

  const payload = {
    lote_proveedor: g.lp,
    lote_trazabilidad: g.lt,
    caracteristica: mapTipoMpToCaract(g.tipo_mp),
    responsable_control: STATE.user ? STATE.user.nombre : 'Elmo F. Espinoza Trujillo',
    proveedor: g.proveedor || '',
    total_cps: cpsResumen.length,
    totales: { totSacos: g.totSacos, totBruto: g.totBruto, totDesc: g.totDesc, totNeto: g.totNeto, totCajas: g.totCajas },
    cps: cpsResumen,
    version_quirurgica: 2,
  };
  const rowBodyBase = {
    codigo_registro: 'RC.PD.02',
    fecha_registro: todayISO(),
    planilla: `RES-${cpsResumen.length}CP`,
    responsable_control: payload.responsable_control,
    responsable_seguimiento: payload.responsable_seguimiento,
    kilos_entrada: g.totBruto,
    kilos_salida: g.totNeto,
    merma_kg: g.totDesc,
    merma_pct: g.totBruto > 0 ? Number(((g.totDesc / g.totBruto) * 100).toFixed(2)) : 0,
    total_cajas: Math.round(g.totCajas),
    datos_payload: payload,
    estado_drive: 'PENDIENTE',
    drive_tab_name: g.lp,
    origen: 'APP_WEB',
  };

  const btn = document.getElementById('btnSavePd02');
  btn.disabled = true; btn.textContent = '⏳ Guardando...';
  try {
    const loteId = await ensureLoteId(g.lp, g.lt, g.tipo_mp, g.totNeto);
    const existing = await sbFetch(`registros_produccion?select=id&codigo_registro=eq.RC.PD.02&drive_tab_name=eq.${encodeURIComponent(g.lp)}&limit=1`);
    let rowId = existing && existing[0] ? existing[0].id : null;
    if (rowId) {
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
    const driveRes = await syncRegToDrive('RC.PD.02', payload, rowId);
    showToast(driveRes.ok ? `✅ Resumen RC.PD.02 (${g.lp}) guardado en Supabase + Drive!` : '✅ Guardado en Supabase (Drive pendiente)');
    await loadPd02ForSelectedLote();
  } catch (err) {
    showToast('Error guardando RC.PD.02: ' + err.message, true);
  } finally {
    btn.disabled = false; btn.textContent = '💾 Guardar Resumen RC.PD.02';
  }
}

