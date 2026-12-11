// ═══════════════════════════════════════════════════════════
// 2B) LÓGICA AUTOMÁTICA RC.PD.04 (KARDEX DIGITAL DE SALDOS: RC.PD.03 − RC.PD.05)
// ═══════════════════════════════════════════════════════════
STATE.pd04Auto = { rows03: [], rows05: [], sum03: null, sum05: null, saldos: null, cilList: [] };

async function computePd04BalancesForLot(lp) {
  const empty = {
    rows03: [], rows05: [], cilList: [],
    sum03: { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, tierra: 0, humedad: 0, totalKg: 0, totalBol: 0 },
    sum05: { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, totalKg: 0 },
    saldos: { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, totalKg: 0 },
  };
  if (!lp) return empty;
  const [rows03, rows05] = await Promise.all([
    sbFetch(`registros_produccion?select=*&codigo_registro=eq.RC.PD.03&drive_tab_name=eq.${encodeURIComponent(lp)}&order=created_at.asc`),
    sbFetch(`registros_produccion?select=*&codigo_registro=eq.RC.PD.05&drive_tab_name=eq.${encodeURIComponent(lp)}&order=created_at.asc`),
  ]);
  if (Array.isArray(rows05)) {
    rows05.sort((a, b) => (Number((a.datos_payload || {}).proceso_numero) || 999) - (Number((b.datos_payload || {}).proceso_numero) || 999));
  }

  const sum03 = { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, tierra: 0, humedad: 0, totalKg: 0, totalBol: 0 };
  (rows03 || []).forEach(r => {
    const dp = r.datos_payload || {};
    const kL = Number(dp.kLarge ?? (Number(dp.bLarge) || 0) * 60) || 0;
    const kM = Number(dp.kMed ?? (Number(dp.bMed) || 0) * 60) || 0;
    const kZ = Number(dp.kMez ?? (Number(dp.bMez) || 0) * 60) || 0;
    const kD = Number(dp.kMid ?? (Number(dp.bMid) || 0) * 60) || 0;
    const kT = Number(dp.kTin ?? (Number(dp.bTin) || 0) * 60) || 0;
    const ot = Number(dp.otrosKg ?? dp.tierraKg) || 0;
    const hu = Number(dp.humedadKg) || 0;
    const tb = Number(dp.totBol) || ((Number(dp.bLarge) || 0) + (Number(dp.bMed) || 0) + (Number(dp.bMez) || 0) + (Number(dp.bMid) || 0) + (Number(dp.bTin) || 0));
    sum03.large += kL; sum03.medium += kM; sum03.mezclada += kZ; sum03.midget += kD; sum03.tiny += kT;
    sum03.tierra += ot; sum03.humedad += hu;
    sum03.totalKg += (kL + kM + kZ + kD + kT);
    sum03.totalBol += tb;
  });

  const sum05 = { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, totalKg: 0 };
  const cilList = [];
  const romanos = { 1: 'I', 2: 'II', 3: 'III' };
  (rows05 || []).forEach(r => {
    const dp = r.datos_payload || {};
    const cils = dp.cilindros || {};
    const entry = {
      fecha: dp.fecha_ingreso || r.fecha_registro || '',
      proceso: dp.proceso_numero || '',
      large: 0, largeCil: '', largeHi: '', largeHs: '',
      medium: 0, mediumCil: '', mediumHi: '', mediumHs: '',
      mezclada: 0, mezcladaCil: '', mezcladaHi: '', mezcladaHs: '',
      midget: 0, midgetCil: '', midgetHi: '', midgetHs: '',
      tiny: 0, tinyCil: '', tinyHi: '', tinyHs: '',
      totalKg: 0,
    };
    [1, 2, 3].forEach(cNum => {
      const cObj = cils[cNum] || cils[String(cNum)] || {};
      CALIBRES_5.forEach(cal => {
        const d = cObj[cal.key] || {};
        const p = Number(d.peso) || 0;
        if (p > 0) {
          sum05[cal.key] += p;
          sum05.totalKg += p;
          entry[cal.key] += p;
          entry.totalKg += p;
          entry[`${cal.key}Cil`] = entry[`${cal.key}Cil`] ? `${entry[`${cal.key}Cil`]}/${romanos[cNum]}` : romanos[cNum];
          if (d.h_in !== '' && d.h_in !== undefined) entry[`${cal.key}Hi`] = d.h_in;
          if (d.h_out !== '' && d.h_out !== undefined) entry[`${cal.key}Hs`] = d.h_out;
        }
      });
    });
    if (entry.totalKg > 0) cilList.push(entry);
  });

  const saldos = {
    large: Number((sum03.large - sum05.large).toFixed(2)),
    medium: Number((sum03.medium - sum05.medium).toFixed(2)),
    mezclada: Number((sum03.mezclada - sum05.mezclada).toFixed(2)),
    midget: Number((sum03.midget - sum05.midget).toFixed(2)),
    tiny: Number((sum03.tiny - sum05.tiny).toFixed(2)),
    totalKg: Number((sum03.totalKg - sum05.totalKg).toFixed(2)),
  };
  return { rows03: rows03 || [], rows05: rows05 || [], sum03, sum05, saldos, cilList };
}

async function loadPd04AutoData() {
  const hdr = getSharedHdr();
  const box = document.getElementById('pd04AutoTable');
  if (box) box.innerHTML = '<div style="padding:14px; color:#64748B;">Calculando saldos en vivo (RC.PD.03 − RC.PD.05)...</div>';
  try {
    STATE.pd04Auto = await computePd04BalancesForLot(hdr.lote_proveedor);
    renderPd04AutoUI();
  } catch (err) {
    if (box) box.innerHTML = `<div style="padding:14px; color:#B91C1C;">Error calculando RC.PD.04: ${err.message}</div>`;
  }
}

function renderPd04AutoUI() {
  const a = STATE.pd04Auto || {};
  const s3 = a.sum03 || { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, tierra: 0, humedad: 0, totalKg: 0 };
  const s5 = a.sum05 || { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, totalKg: 0 };
  const sd = a.saldos || { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, totalKg: 0 };

  const setTxt = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
  setTxt('pd04SdLarge', `${fmtNum(sd.large, 0)} kg`);
  setTxt('pd04SdMedium', `${fmtNum(sd.medium, 0)} kg`);
  setTxt('pd04SdMezclada', `${fmtNum(sd.mezclada, 0)} kg`);
  setTxt('pd04SdMidget', `${fmtNum(sd.midget, 0)} kg`);
  setTxt('pd04SdTiny', `${fmtNum(sd.tiny, 0)} kg`);
  setTxt('pd04Tot03', `${fmtNum(s3.totalKg, 0)} kg`);
  setTxt('pd04Tot05', `${fmtNum(s5.totalKg, 0)} kg`);
  setTxt('pd04SdTotal', sd.totalKg === 0 && s3.totalKg > 0 ? '0 kg ✅' : `${fmtNum(sd.totalKg, 0)} kg`);

  const box = document.getElementById('pd04AutoTable');
  if (box) box.innerHTML = buildPd04ExcelHtml();
  renderPd04List();
}

function recalcPd04() { renderPd04AutoUI(); }

function renderPd04List() {
  const cnt = document.getElementById('pd04Count');
  if (cnt) cnt.textContent = STATE.loteRows.length;
  const box = document.getElementById('pd04RowsList');
  if (!box) return;
  if (!STATE.loteRows.length) { box.innerHTML = 'Aún no se ha enviado el consolidado RC.PD.04 de este lote a Drive.'; return; }
  box.innerHTML = STATE.loteRows.map((r, i) => {
    const dp = r.datos_payload || {};
    const synced = r.estado_drive === 'SINCRONIZADO';
    const sd = (dp.saldos && dp.saldos.totalKg !== undefined) ? dp.saldos.totalKg : null;
    return `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
        <div>
          <strong>RC.PD.04 Digital (${fmtDateLatam(r.fecha_registro)})</strong>
          <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
          <div style="font-size:11.5px; color:var(--ink-muted); font-family:'JetBrains Mono',monospace;">
            Clasif. (03): <b>${fmtNum(r.kilos_entrada, 0)} kg</b> · Cilind. (05): <b>${fmtNum(r.kilos_salida, 0)} kg</b>${sd !== null ? ` · Saldo: <b>${fmtNum(sd, 0)} kg</b>` : ''}
          </div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn btn-sm btn-outline" onclick="retryRegDrive(${i})">${synced ? '🔄 Drive' : '☁️ Drive'}</button>
          <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
        </div>
      </div>`;
  }).join('');
}

async function guardarPd04() {
  const hdr = getSharedHdr();
  if (!hdr.lote_proveedor) { showToast('Selecciona el Lote Proveedor arriba', true); toggleSharedHeader(true); return; }
  const a = STATE.pd04Auto || await computePd04BalancesForLot(hdr.lote_proveedor);
  if (!a.rows03.length && !a.rows05.length) {
    showToast('Primero registra al menos 1 día en RC.PD.03 para este lote', true);
    return;
  }

  const dias03 = a.rows03.map(r => {
    const dp = r.datos_payload || {};
    const bL = Number(dp.bLarge) || 0, bM = Number(dp.bMed) || 0, bZ = Number(dp.bMez) || 0, bD = Number(dp.bMid) || 0, bT = Number(dp.bTin) || 0;
    return {
      fecha: dp.fecha || r.fecha_registro,
      zaranda: dp.zaranda ?? 2,
      bLarge: bL, kLarge: bL * 60,
      bMed: bM, kMed: bM * 60,
      bMez: bZ, kMez: bZ * 60,
      bMid: bD, kMid: bD * 60,
      bTin: bT, kTin: bT * 60,
      tierraKg: Number(dp.otrosKg ?? dp.tierraKg) || 0,
      humedadKg: Number(dp.humedadKg) || 0,
    };
  });

  const payload = {
    ...hdr,
    dias_03: dias03,
    cilindros_05: a.cilList || [],
    sum03: a.sum03,
    sum05: a.sum05,
    saldos: a.saldos,
    version_quirurgica: 2,
  };
  const rowBodyBase = {
    codigo_registro: 'RC.PD.04',
    fecha_registro: todayISO(),
    planilla: `SALDOS-${dias03.length}D`,
    responsable_control: hdr.responsable_control || (STATE.user ? STATE.user.nombre : ''),
    responsable_seguimiento: STATE.user ? STATE.user.nombre : '',
    kilos_entrada: a.sum03.totalKg,
    kilos_salida: a.sum05.totalKg,
    merma_kg: a.sum03.tierra + a.sum03.humedad,
    datos_payload: payload,
    estado_drive: 'PENDIENTE',
    drive_tab_name: hdr.lote_proveedor,
    origen: 'APP_WEB',
  };

  const btn = document.getElementById('btnSavePd04');
  btn.disabled = true; btn.textContent = '⏳ Guardando y enviando a Drive...';
  try {
    const loteId = await ensureLoteId(hdr.lote_proveedor, hdr.lote_trazabilidad, hdr.caracteristica, hdr.cantidad_kg_lote);
    const existing = await sbFetch(`registros_produccion?select=id&codigo_registro=eq.RC.PD.04&drive_tab_name=eq.${encodeURIComponent(hdr.lote_proveedor)}&limit=1`);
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
    const driveRes = await syncRegToDrive('RC.PD.04', payload, rowId);
    showToast(driveRes.ok ? `✅ RC.PD.04 (${hdr.lote_proveedor}) sincronizado en Supabase + Drive!` : '✅ Guardado en Supabase (Drive pendiente)');
    await loadLoteRowsForCurrentReg();
  } catch (err) {
    showToast('Error guardando RC.PD.04: ' + err.message, true);
  } finally {
    btn.disabled = false; btn.textContent = '💾 Guardar y Enviar RC.PD.04 a Drive';
  }
}
