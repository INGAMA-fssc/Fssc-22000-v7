// ═══════════════════════════════════════════════════════════
// 5) PANEL DE TRAZABILIDAD EN VIVO (RC.PD.01 → 03 → 05 → 07)
// ═══════════════════════════════════════════════════════════
async function loadTrazabilidad() {
  const box = document.getElementById('trazLotesContainer');
  box.innerHTML = 'Cargando trazabilidad en vivo desde Supabase...';
  try {
    const rows = await sbFetch('registros_produccion?select=*&codigo_registro=in.(RC.PD.01,RC.PD.03,RC.PD.05,RC.PD.07)&order=fecha_registro.desc,created_at.desc&limit=500');
    const map = new Map();

    (rows || []).forEach(r => {
      const dp = r.datos_payload || {};
      const lp = (dp.lote_proveedor || r.drive_tab_name || 'SIN LOTE').trim() || 'SIN LOTE';
      if (!map.has(lp)) {
        map.set(lp, {
          lp,
          lt: (dp.lote_trazabilidad || '').trim(),
          tipo: dp.tipo_mp || dp.caracteristica || '',
          lastDate: r.fecha_registro || '',
          r01: { cps: 0, bruto: 0, desc: 0, neto: 0, cajas: 0 },
          r03: { dias: 0, bolsas: 0, clasif: 0, otros: 0, hum: 0 },
          r05: { corridas: 0, ingreso: 0, bueno: 0, merma: 0, negra: 0, imp: 0, hum: 0, desvios: 0 },
          r07: { ingDep: 0, salSanc: 0, pllas: 0, saldos: { large: 0, medium: 0, midget: 0, tiny: 0 } },
        });
      }
      const L = map.get(lp);
      if (!L.lt && dp.lote_trazabilidad) L.lt = String(dp.lote_trazabilidad).trim();
      if (!L.tipo && (dp.tipo_mp || dp.caracteristica)) L.tipo = dp.tipo_mp || dp.caracteristica;
      if ((r.fecha_registro || '') > L.lastDate) L.lastDate = r.fecha_registro;

      if (r.codigo_registro === 'RC.PD.01') {
        L.r01.cps++;
        L.r01.bruto += Number(r.kilos_entrada) || 0;
        L.r01.neto += Number(r.kilos_salida) || 0;
        L.r01.desc += Number(r.merma_kg) || 0;
        L.r01.cajas += Number(r.total_cajas) || 0;
      } else if (r.codigo_registro === 'RC.PD.03') {
        L.r03.dias++;
        L.r03.bolsas += Number(dp.totBol) || 0;
        L.r03.clasif += Number(dp.totKg ?? r.kilos_salida) || 0;
        L.r03.otros += Number(dp.otrosKg) || 0;
        L.r03.hum += Number(dp.humedadKg) || 0;
      } else if (r.codigo_registro === 'RC.PD.05') {
        const m = dp.metricas || {};
        L.r05.corridas++;
        L.r05.ingreso += Number(r.kilos_entrada) || 0;
        L.r05.bueno += Number(r.kilos_salida) || 0;
        L.r05.merma += Number(r.merma_kg) || 0;
        L.r05.negra += Number(m.negra) || 0;
        L.r05.imp += Number(m.impurezas) || 0;
        L.r05.hum += Number(m.humedadKg) || 0;
        if (r.cumple_norma === false) L.r05.desvios++;
      } else if (r.codigo_registro === 'RC.PD.07') {
        const ing = dp.ingreso || {};
        const sal = dp.salida || {};
        L.r07.ingDep += Number(r.kilos_entrada) || 0;
        L.r07.salSanc += Number(r.kilos_salida) || 0;
        if (Number(r.kilos_salida) > 0) L.r07.pllas++;
        CALIBRES_4.forEach(c => {
          L.r07.saldos[c.key] += (Number(ing[c.key]) || 0) - (Number((sal[c.key] || {}).kg) || 0);
        });
      }
    });

    STATE.trazLotes = Array.from(map.values()).sort((a, b) => (b.lastDate || '').localeCompare(a.lastDate || ''));
    renderTrazabilidad();
  } catch (err) {
    box.innerHTML = 'Error cargando trazabilidad: ' + err.message;
  }
}

function usarLoteEnRegistros(lp, lt, kgNeto, targetReg) {
  document.getElementById('shLoteProv').value = lp || '';
  document.getElementById('shLoteTraz').value = lt || '';
  if (kgNeto > 0) document.getElementById('shCantKgLote').value = Number(kgNeto).toFixed(1);
  saveSharedHeaderLocal();
  selectRegistro(targetReg || 'RC.PD.03');
  toggleSharedHeader(false);
  showToast(`📦 Lote ${lp} cargado en ${targetReg || 'RC.PD.03'}`);
}

function renderTrazabilidad() {
  const q = (document.getElementById('trazSearch').value || '').trim().toLowerCase();
  const list = STATE.trazLotes.filter(L =>
    !q || L.lp.toLowerCase().includes(q) || (L.lt || '').toLowerCase().includes(q) || (L.tipo || '').toLowerCase().includes(q)
  );

  const tot01 = list.reduce((a, L) => a + L.r01.neto, 0);
  const tot03 = list.reduce((a, L) => a + L.r03.clasif, 0);
  const tot05 = list.reduce((a, L) => a + L.r05.bueno, 0);
  const tot07 = list.reduce((a, L) => a + L.r07.salSanc, 0);
  document.getElementById('trazGlobalKpis').innerHTML = `
    <div class="traz-kpi"><div class="k-lbl">01 · MP Neta</div><div class="k-val">${fmtNum(tot01, 0)} kg</div><div class="k-sub">${list.length} lote(s)</div></div>
    <div class="traz-kpi"><div class="k-lbl">03 · Clasificado</div><div class="k-val">${fmtNum(tot03, 0)} kg</div><div class="k-sub">${tot01 > 0 ? fmtNum((tot03 / tot01) * 100, 1) + '% de MP' : '—'}</div></div>
    <div class="traz-kpi"><div class="k-lbl">05 · Seco Bueno</div><div class="k-val">${fmtNum(tot05, 0)} kg</div><div class="k-sub">${tot03 > 0 ? fmtNum((tot05 / tot03) * 100, 1) + '% de 03' : '—'}</div></div>
    <div class="traz-kpi"><div class="k-lbl">07 · Sancochado</div><div class="k-val">${fmtNum(tot07, 0)} kg</div><div class="k-sub">${tot01 > 0 ? fmtNum((tot07 / tot01) * 100, 1) + '% rend. global' : '—'}</div></div>`;

  const box = document.getElementById('trazLotesContainer');
  if (!list.length) {
    box.innerHTML = 'No hay lotes que coincidan con la búsqueda.';
    return;
  }

  box.innerHTML = list.map(L => {
    const perd03 = L.r03.otros + L.r03.hum;
    const saldoSinClasif = L.r01.neto > 0 ? (L.r01.neto - L.r03.clasif - perd03) : 0;
    const pctAvance03 = L.r01.neto > 0 ? Math.min(100, Math.max(0, (L.r03.clasif / L.r01.neto) * 100)) : 0;
    const mermaPct05 = L.r05.ingreso > 0 ? (L.r05.merma / L.r05.ingreso) * 100 : 0;
    const saldoDep = L.r07.ingDep - L.r07.salSanc;
    const mermaTotal = L.r01.desc + perd03 + L.r05.merma;
    const rendBase = L.r07.salSanc > 0 ? L.r07.salSanc : (L.r05.bueno > 0 ? L.r05.bueno : L.r03.clasif);
    const rendPct = L.r01.neto > 0 ? (rendBase / L.r01.neto) * 100 : 0;
    const safeLp = L.lp.replace(/\\/g, '\\\\').replace(/'/g, "\\'");
    const safeLt = (L.lt || '').replace(/\\/g, '\\\\').replace(/'/g, "\\'");

    return `
      <div class="traz-card">
        <div class="traz-card-head">
          <div>
            <div style="font-size:15px; font-weight:800;">📦 ${L.lp} ${L.lt ? `<span style="opacity:0.85; font-size:12px; font-weight:600;">(${L.lt})</span>` : ''}</div>
            <div style="font-size:11px; opacity:0.85; margin-top:2px;">
              ${L.tipo || 'SIN TIPO'} · Último mov: ${L.lastDate || '—'} · Merma acumulada: <b>${fmtNum(mermaTotal, 1)} kg</b>
            </div>
          </div>
          <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
            ${L.r01.neto > 0 ? `<span class="chip" style="background:rgba(255,255,255,0.18); color:#fff;">Rend: ${fmtNum(rendPct, 1)}%</span>` : ''}
            <button type="button" class="btn btn-sm" style="background:#fff; color:var(--primary);" onclick="usarLoteEnRegistros('${safeLp}','${safeLt}',${L.r01.neto},'RC.PD.03')">➡️ Abrir en 03</button>
          </div>
        </div>
        <div class="traz-stages">
          <div class="traz-stage">
            <div class="traz-stage-head"><span>1. RC.PD.01 · Recepción MP</span><span class="chip green">${L.r01.cps} CPs</span></div>
            <div class="traz-row"><span>Peso Bruto</span><b>${fmtNum(L.r01.bruto, 1)} kg</b></div>
            <div class="traz-row"><span>Descuentos (Sacos/Imp/Corte)</span><b>-${fmtNum(L.r01.desc, 1)} kg</b></div>
            <div class="traz-row"><span>Peso Neto Ingresado</span><b style="color:var(--primary);">${fmtNum(L.r01.neto, 1)} kg (${L.r01.cajas} cajas)</b></div>
          </div>

          <div class="traz-stage">
            <div class="traz-stage-head"><span>2. RC.PD.03 · Clasificado</span><span class="chip">${L.r03.dias} día(s)</span></div>
            <div class="traz-row"><span>Clasificado (${L.r03.bolsas} bolsas)</span><b style="color:var(--primary);">${fmtNum(L.r03.clasif, 0)} kg</b></div>
            <div class="traz-row"><span>Pérdidas (Otros + Humedad)</span><b>${fmtNum(perd03, 1)} kg</b></div>
            <div class="traz-row"><span>Saldo MPH Sin Clasificar</span><b style="color:${saldoSinClasif > 0 ? '#B45309' : '#047857'};">${fmtNum(saldoSinClasif, 1)} kg</b></div>
            <div class="traz-bar-wrap"><div class="traz-bar-fill" style="width:${pctAvance03.toFixed(1)}%;"></div></div>
          </div>

          <div class="traz-stage">
            <div class="traz-stage-head">
              <span>3. RC.PD.05 · Cilindros</span>
              <span class="chip ${L.r05.desvios > 0 ? 'danger' : 'green'}">${L.r05.corridas} corr. ${L.r05.desvios > 0 ? `· ⚠️ ${L.r05.desvios} PPRO` : '· ✅ PPRO'}</span>
            </div>
            <div class="traz-row"><span>Ingreso a Cilindros</span><b>${fmtNum(L.r05.ingreso, 1)} kg</b></div>
            <div class="traz-row"><span>Seco Bueno (LAR-MED-MID-TINY)</span><b style="color:var(--primary);">${fmtNum(L.r05.bueno, 1)} kg</b></div>
            <div class="traz-row"><span>Merma Secado (Neg/Imp/Hum)</span><b style="color:var(--crimson);">${fmtNum(L.r05.merma, 1)} kg (${fmtNum(mermaPct05, 1)}%)</b></div>
          </div>

          <div class="traz-stage">
            <div class="traz-stage-head"><span>4. RC.PD.07 · Depósito & Sancochado</span><span class="chip">${L.r07.pllas} Plla(s)</span></div>
            <div class="traz-row"><span>Ingreso a Depósitos</span><b>${fmtNum(L.r07.ingDep, 1)} kg</b></div>
            <div class="traz-row"><span>Salida a Sancochado</span><b style="color:var(--primary);">${fmtNum(L.r07.salSanc, 1)} kg</b></div>
            <div class="traz-row"><span>Saldo en Depósito</span><b style="color:${saldoDep > 0 ? '#0369A1' : '#047857'};">${fmtNum(saldoDep, 1)} kg</b></div>
            <div style="font-size:10.5px; color:var(--ink-muted); margin-top:4px; font-family:'JetBrains Mono',monospace;">
              L:${fmtNum(L.r07.saldos.large,0)} · M:${fmtNum(L.r07.saldos.medium,0)} · Md:${fmtNum(L.r07.saldos.midget,0)} · T:${fmtNum(L.r07.saldos.tiny,0)}
            </div>
          </div>
        </div>
      </div>`;
  }).join('');
}

// ═══════════════════════════════════════════════════════════
// GENERADOR DE HOJAS EXCEL OFICIALES (01, 03, 05, 07)
// ═══════════════════════════════════════════════════════════
function buildCpExcelHtml(cp) {
  const m = cp.resumen || {};
  const pesadas = cp.pesadas || [];
  let rowsHtml = '';
  for (let i = 0; i < 10; i++) {
    const p1 = pesadas[i] || {}, p2 = pesadas[10 + i] || {}, p3 = pesadas[20 + i] || {}, p4 = pesadas[30 + i] || {};
    rowsHtml += `<tr>
      <td class="num">${p1.sacos ?? ''}</td><td class="num">${p1.kg ?? ''}</td>
      <td class="num">${p2.sacos ?? ''}</td><td class="num">${p2.kg ?? ''}</td>
      <td class="num">${p3.sacos ?? ''}</td><td class="num">${p3.kg ?? ''}</td>
      <td class="num">${p4.sacos ?? ''}</td><td class="num">${p4.kg ?? ''}</td>
    </tr>`;
  }
  const oSum = [0,1,2,3].map(o => {
    const sl = pesadas.slice(o*10, (o+1)*10);
    return { s: sl.reduce((a,b)=>a+b.sacos,0), k: sl.reduce((a,b)=>a+b.kg,0) };
  });
  const chk = cp.condiciones_transporte || {};
  return `
    <table class="cp-sheet">
      <tr><th colspan="2">BENEFICIADORA INGAMA</th><th colspan="4">RECEPCIÓN DE MATERIA PRIMA</th><th colspan="2">RC.PD.01 · No. ${cp.cp_numero}</th></tr>
      <tr>
        <td colspan="4"><b>Resp. Control:</b> ${cp.responsable_control || '—'} · <b>Firma:</b> ${renderFirmaImgHtml(cp.firma_control, 'Sin firmar')}</td>
        <td colspan="4"><b>Resp. Seguimiento:</b> ${cp.responsable_seguimiento || '—'} · <b>Firma:</b> ${renderFirmaImgHtml(cp.firma_seguimiento, '⏳ Pendiente autorización')}</td>
      </tr>
      <tr><td colspan="2"><b>Tipo:</b> ${cp.tipo_mp || '—'}</td><td colspan="2"><b>Lugar:</b> ${cp.lugar_recepcion || '—'}</td><td colspan="2"><b>Fecha:</b> ${fmtDateLatam(cp.fecha_recepcion)}</td><td colspan="2"><b>Depósito:</b> ${cp.no_deposito || '—'}</td></tr>
      <tr><td colspan="3"><b>Proveedor:</b> ${cp.proveedor || '—'}</td><td colspan="3"><b>Lote Proveedor:</b> ${cp.lote_proveedor || '—'}</td><td colspan="2"><b>Lote Traz.:</b> ${cp.lote_trazabilidad || '—'}</td></tr>
      <tr><td colspan="3"><b>Depto:</b> ${cp.departamento || '—'}</td><td colspan="3"><b>Provincia:</b> ${cp.provincia || '—'}</td><td colspan="2"><b>Municipio:</b> ${cp.municipio || '—'}</td></tr>
      <tr><td colspan="2"><b>Guía:</b> ${cp.guia_transporte || '—'}</td><td colspan="2"><b>Nota Venta:</b> ${cp.nota_venta || '—'}</td><td colspan="2"><b>CFO:</b> ${cp.cfo || '—'}</td><td colspan="2"><b>Cert.:</b> ${cp.codigo_certificadora || '—'}</td></tr>
      <tr><td colspan="3"><b>Conductor:</b> ${cp.conductor || '—'}</td><td colspan="2"><b>C.I.:</b> ${cp.ci_conductor || '—'}</td><td colspan="3"><b>Vehículo:</b> ${cp.placa || '—'} ${cp.marca || ''} ${cp.color || ''}</td></tr>
      <tr><th colspan="8">CONDICIONES DE TRANSPORTE</th></tr>
      <tr><td colspan="2">Físicos: <b>${chk.fisicos ? 'SÍ' : 'NO'}</b></td><td colspan="2">Químicos: <b>${chk.quimicos ? 'SÍ' : 'NO'}</b></td><td colspan="2">Biológicos: <b>${chk.biologicos ? 'SÍ' : 'NO'}</b></td><td colspan="2">Estado Transp.: <b>${chk.estado_transporte ? 'SÍ' : 'NO'}</b></td></tr>
      <tr><th colspan="2">Orden 1</th><th colspan="2">Orden 2</th><th colspan="2">Orden 3</th><th colspan="2">Orden 4</th></tr>
      <tr class="subhead"><th># Sacos</th><th>Kg</th><th># Sacos</th><th>Kg</th><th># Sacos</th><th>Kg</th><th># Sacos</th><th>Kg</th></tr>
      ${rowsHtml}
      <tr class="tot">
        <td class="num">${oSum[0].s}</td><td class="num">${fmtNum(oSum[0].k,1)}</td>
        <td class="num">${oSum[1].s}</td><td class="num">${fmtNum(oSum[1].k,1)}</td>
        <td class="num">${oSum[2].s}</td><td class="num">${fmtNum(oSum[2].k,1)}</td>
        <td class="num">${oSum[3].s}</td><td class="num">${fmtNum(oSum[3].k,1)}</td>
      </tr>
      <tr><td colspan="2"><b>Total Sacos:</b> ${m.totalSacos ?? 0}</td><td colspan="2"><b>Peso Bruto:</b> ${fmtNum(m.pesoBruto,2)} kg</td><td colspan="2"><b>Desc. Sacos (×0.3):</b> ${fmtNum(m.descSacos,2)} kg</td><td colspan="2"><b>Imp./Corte:</b> ${fmtNum((m.impurezas||0)+(m.corte||0),2)} kg</td></tr>
      <tr class="tot"><td colspan="3">TOTAL DESCUENTOS: ${fmtNum(m.totalDesc,2)} kg</td><td colspan="3">PESO NETO: ${fmtNum(m.pesoNeto,2)} kg</td><td colspan="2">CAJAS (${m.pesoCaja ?? 22.6}): ${fmtNum(m.totalCajas,2)}</td></tr>
      <tr><td colspan="8"><b>¿LA MATERIA PRIMA CUMPLE CON LOS REQUISITOS?</b> ${chk.cumple_mp ? 'SÍ' : 'NO'}</td></tr>
    </table>`;
}

function buildPd02ExcelHtml() {
  const g = STATE.pd02Groups[STATE.pd02ActiveGroupIdx || 0];
  if (!g) return '<p style="padding:16px;">Sin lote seleccionado.</p>';
  let sSc = 0, sNt = 0, sCj = 0;
  const bodyRows = (g.cps || []).map(r => {
    const dp = r.datos_payload || {};
    const m = dp.resumen || {};
    const sc = Number(m.totalSacos) || 0;
    const nt = Number(r.kilos_salida ?? m.pesoNeto) || 0;
    const pc = Number(m.pesoCaja) || 22.6;
    const cj = Number(m.totalCajas ?? r.total_cajas) || 0;
    sSc += sc; sNt += nt; sCj += cj;
    return `<tr>
      <td>${fmtDateLatam(dp.fecha_recepcion || r.fecha_registro)}</td>
      <td class="num">${cleanGuiaNum(dp.guia_transporte)}</td>
      <td>${dp.proveedor || ''}</td>
      <td>${dp.lote_proveedor || ''}</td>
      <td>${dp.lote_trazabilidad || ''}</td>
      <td>${dp.municipio || ''}</td>
      <td class="num"><b>${cleanCpNum(dp.cp_numero || r.planilla)}</b></td>
      <td class="num">${sc}</td>
      <td class="num"><b>${fmtNum(nt, 2)}</b></td>
      <td class="num">${fmtNum(pc, 2)}</td>
      <td class="num"><b>${fmtNum(cj, 2)}</b></td>
      <td>${dp.cfo || ''}</td>
    </tr>`;
  }).join('');
  return `
    <table class="cp-sheet" style="font-family:'Times New Roman',Georgia,serif; border-color:#000;">
      <tr>
        <th colspan="3" style="background:#fff; color:#000; border:1px solid #000; font-size:12px;">BENEFICIADORA</th>
        <th colspan="9" style="background:#fff; color:#000; border:1px solid #000; font-size:12px;">REGISTRO</th>
      </tr>
      <tr>
        <td colspan="3" style="background:#fff; text-align:center; border:1px solid #000; padding:6px;"><img src="/logo.png" alt="INGAMA" style="height:34px; object-fit:contain; display:block; margin:0 auto;"><div style="font-family:Arial,sans-serif; font-weight:800; font-size:13px; letter-spacing:2px; color:#4B5563; margin-top:2px;">INGAMA</div></td>
        <td colspan="8" style="background:#fff; color:#000; text-align:center; font-weight:700; font-size:13px; border:1px solid #000;">RECEPCION CASTAÑA EN CASCARA</td>
        <td style="background:#fff; text-align:center; border:1px solid #000; padding:6px;"><span style="display:inline-block; background:#0EA5E9; color:#0F172A; font-family:Arial,sans-serif; font-weight:700; font-size:10px; padding:5px 10px;">DIGITAL</span></td>
      </tr>
      <tr>
        <th style="background:#fff; color:#000; border:1px solid #000;">Fecha Recepcion</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">N° Guia</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">PROVEEDOR</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">LOTE Proveedor</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">LOTE TRAZABILIDAD</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">Municipio de Procedencia</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">CP-</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">N° SACOS</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">KILOS</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">P/Cja</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">CAJAS</th>
        <th style="background:#fff; color:#000; border:1px solid #000;">CFO</th>
      </tr>
      ${bodyRows || '<tr><td colspan="12" style="text-align:center; padding:18px;">Sin CPs para este lote</td></tr>'}
      <tr style="background:#FEF9C3; font-weight:700;">
        <td></td><td></td><td></td><td></td><td></td><td></td><td></td>
        <td class="num">${sSc}</td>
        <td class="num">${fmtNum(sNt, 2)}</td>
        <td></td>
        <td class="num">${fmtNum(sCj, 2)}</td>
        <td></td>
      </tr>
    </table>`;
}

function buildPd03ExcelHtml() {
  const hdr = getSharedHdr();
  let acumBol = 0, acumKg = 0;
  let sBL = 0, sKL = 0, sBM = 0, sKM = 0, sBZ = 0, sKZ = 0, sBD = 0, sKD = 0, sBT = 0, sKT = 0, sOt = 0, sHu = 0;
  const cantLote = hdr.cantidad_kg_lote || 0;

  const bodyRows = STATE.loteRows.map(r => {
    const dp = r.datos_payload || {};
    const bL = Number(dp.bLarge)||0, kL = Number(dp.kLarge ?? bL*60)||0;
    const bM = Number(dp.bMed)||0,   kM = Number(dp.kMed ?? bM*60)||0;
    const bZ = Number(dp.bMez)||0,   kZ = Number(dp.kMez ?? bZ*60)||0;
    const bD = Number(dp.bMid)||0,   kD = Number(dp.kMid ?? bD*60)||0;
    const bT = Number(dp.bTin)||0,   kT = Number(dp.kTin ?? bT*60)||0;
    const ot = Number(dp.otrosKg)||0, hu = Number(dp.humedadKg)||0;
    const tB = bL + bM + bZ + bD + bT;
    const tK = kL + kM + kZ + kD + kT || Number(r.kilos_salida) || 0;
    acumBol += tB; acumKg += tK;
    sBL+=bL; sKL+=kL; sBM+=bM; sKM+=kM; sBZ+=bZ; sKZ+=kZ; sBD+=bD; sKD+=kD; sBT+=bT; sKT+=kT; sOt+=ot; sHu+=hu;
    const saldoFila = cantLote > 0 ? (cantLote - acumKg) : 0;
    return `<tr>
      <td>${fmtDateLatam(r.fecha_registro)}</td><td class="num">${dp.zaranda ?? 2}</td>
      <td class="num">${bL}</td><td class="num">${fmtNum(kL,0)}</td>
      <td class="num">${bM}</td><td class="num">${fmtNum(kM,0)}</td>
      <td class="num">${bZ}</td><td class="num">${fmtNum(kZ,0)}</td>
      <td class="num">${bD}</td><td class="num">${fmtNum(kD,0)}</td>
      <td class="num">${bT}</td><td class="num">${fmtNum(kT,0)}</td>
      <td class="num">${fmtNum(ot,2)}</td><td class="num">${fmtNum(hu,2)}</td>
      <td class="num"><b>${tB}</b></td><td class="num"><b>${fmtNum(tK,2)}</b></td>
      <td class="num">${acumBol}</td><td class="num">${fmtNum(acumKg,2)}</td>
      <td class="num">${cantLote > 0 ? fmtNum(saldoFila,2) : '—'}</td>
    </tr>`;
  }).join('');

  const saldoFinal = cantLote > 0 ? ((cantLote - acumKg) - sOt - sHu) : 0;
  const lastDp03 = (STATE.loteRows[STATE.loteRows.length - 1] || {}).datos_payload || {};
  const fCtrl03 = STATE.currentFirma || lastDp03.firma_control || null;
  const fSeg03 = lastDp03.firma_seguimiento || null;
  return `
    <table class="cp-sheet">
      <tr><th colspan="4">BENEFICIADORA INGAMA</th><th colspan="11">REGISTRO: PRE - LIMPIEZA Y CLASIFICADO</th><th colspan="4">RC.PD.03 · Rev. 01</th></tr>
      <tr><td colspan="6"><b>Resp. Control:</b> ${hdr.responsable_control || '—'} · ${renderFirmaImgHtml(fCtrl03, 'Sin firmar')}</td><td colspan="6"><b>Resp. Seguimiento:</b> ${hdr.responsable_seguimiento || '—'} · ${renderFirmaImgHtml(fSeg03, '⏳ Pendiente autorización')}</td><td colspan="4"><b>Lote Prov.:</b> ${hdr.lote_proveedor || '—'}</td><td colspan="3"><b>Lote Traz.:</b> ${hdr.lote_trazabilidad || '—'}</td></tr>
      <tr><td colspan="8"><b>Transportista:</b> ${hdr.transportista || '—'} · <b>Camión Apto:</b> ${hdr.camion_apto}</td><td colspan="5"><b>Característica:</b> ${hdr.caracteristica}</td><td colspan="6"><b>Cantidad Kg Lote:</b> ${fmtNum(cantLote, 2)} kg</td></tr>
      <tr>
        <th rowspan="2">FECHA</th><th rowspan="2">No. Zaranda</th>
        <th colspan="2">LARGE</th><th colspan="2">MEDIUM</th><th colspan="2">MEZCLADA</th><th colspan="2">MIDGET</th><th colspan="2">TINNY</th>
        <th rowspan="2">OTROS (Kg)</th><th rowspan="2">Pérd. Hum. (Kg)</th>
        <th rowspan="2">BOLSAS</th><th rowspan="2">KILOS</th>
        <th rowspan="2">Acum. Bolsas</th><th rowspan="2">Acum. Kg</th><th rowspan="2">Saldo MPH Sin Clasif.</th>
      </tr>
      <tr class="subhead"><th>Bolsas</th><th>Kg</th><th>Bolsas</th><th>Kg</th><th>Bolsas</th><th>Kg</th><th>Bolsas</th><th>Kg</th><th>Bolsas</th><th>Kg</th></tr>
      ${bodyRows || '<tr><td colspan="19" style="text-align:center; padding:18px;">Sin días registrados aún</td></tr>'}
      <tr class="tot">
        <td colspan="2">TOTAL</td>
        <td class="num">${sBL}</td><td class="num">${fmtNum(sKL,0)}</td>
        <td class="num">${sBM}</td><td class="num">${fmtNum(sKM,0)}</td>
        <td class="num">${sBZ}</td><td class="num">${fmtNum(sKZ,0)}</td>
        <td class="num">${sBD}</td><td class="num">${fmtNum(sKD,0)}</td>
        <td class="num">${sBT}</td><td class="num">${fmtNum(sKT,0)}</td>
        <td class="num">${fmtNum(sOt,2)}</td><td class="num">${fmtNum(sHu,2)}</td>
        <td class="num">${acumBol}</td><td class="num">${fmtNum(acumKg,2)}</td>
        <td></td><td></td>
        <td class="num">${cantLote > 0 ? fmtNum(saldoFinal,2) : '—'}</td>
      </tr>
      ${(() => {
        const ct = lastDp03.condiciones_transporte || (typeof PD03_TRANS_CHECKS !== 'undefined' ? PD03_TRANS_CHECKS : {});
        const yn = (v) => v === false ? 'NO' : 'SÍ';
        return `
          <tr><th colspan="14">CONDICIONES DE TRANSPORTE</th><th colspan="5">Observaciones</th></tr>
          <tr>
            <td colspan="3"><b>Peligros Físicos (libre):</b> ${yn(ct.fisicos)}</td>
            <td colspan="4"><b>Peligros Químicos (libre):</b> ${yn(ct.quimicos)}</td>
            <td colspan="4"><b>Peligros Biológicos (libre):</b> ${yn(ct.biologicos)}</td>
            <td colspan="3"><b>Estado de Transporte:</b> ${yn(ct.estado_transporte)}</td>
            <td colspan="5" rowspan="2">${ct.observaciones || '—'}</td>
          </tr>
          <tr><td colspan="14"><b>EL CAMIÓN ES APTO PARA TRANSPORTE DE ALIMENTOS:</b> ${yn(ct.camion_apto)}</td></tr>`;
      })()}
    </table>`;
}

function buildPd04ExcelHtml() {
  const hdr = getSharedHdr();
  const a = STATE.pd04Auto || { rows03: [], cilList: [], sum03: {}, sum05: {}, saldos: {} };
  const rows03 = a.rows03 || [];
  const cilList = a.cilList || [];
  const maxLen = Math.max(rows03.length, cilList.length);
  const s3 = a.sum03 || { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, tierra: 0, humedad: 0, totalKg: 0 };
  const s5 = a.sum05 || { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, totalKg: 0 };
  const sd = a.saldos || { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0, totalKg: 0 };

  let acL = 0, acM = 0, acZ = 0, acD = 0, acT = 0;
  let cL = 0, cM = 0, cZ = 0, cD = 0, cT = 0;
  let bodyRows = '';
  for (let i = 0; i < maxLen; i++) {
    const r3 = rows03[i];
    const dp3 = r3 ? (r3.datos_payload || {}) : {};
    const kL = Number(dp3.kLarge ?? (Number(dp3.bLarge) || 0) * 60) || 0;
    const kM = Number(dp3.kMed ?? (Number(dp3.bMed) || 0) * 60) || 0;
    const kZ = Number(dp3.kMez ?? (Number(dp3.bMez) || 0) * 60) || 0;
    const kD = Number(dp3.kMid ?? (Number(dp3.bMid) || 0) * 60) || 0;
    const kT = Number(dp3.kTin ?? (Number(dp3.bTin) || 0) * 60) || 0;
    acL += kL; acM += kM; acZ += kZ; acD += kD; acT += kT;

    const c5 = cilList[i] || {};
    cL += Number(c5.large) || 0; cM += Number(c5.medium) || 0; cZ += Number(c5.mezclada) || 0;
    cD += Number(c5.midget) || 0; cT += Number(c5.tiny) || 0;

    bodyRows += `<tr>
      <td>${r3 ? fmtDateLatam(dp3.fecha || r3.fecha_registro) : ''}</td>
      <td class="num">${kL ? fmtNum(kL, 0) : ''}</td>
      <td class="num">${kM ? fmtNum(kM, 0) : ''}</td>
      <td class="num">${kZ ? fmtNum(kZ, 0) : ''}</td>
      <td class="num">${kD ? fmtNum(kD, 0) : ''}</td>
      <td class="num">${kT ? fmtNum(kT, 0) : ''}</td>
      <td>${c5.fecha ? fmtDateLatam(c5.fecha) : ''}</td>
      <td class="num">${c5.large ? `${fmtNum(c5.large, 0)} (${c5.largeCil})` : ''}</td>
      <td class="num">${c5.medium ? `${fmtNum(c5.medium, 0)} (${c5.mediumCil})` : ''}</td>
      <td class="num">${c5.mezclada ? `${fmtNum(c5.mezclada, 0)} (${c5.mezcladaCil})` : ''}</td>
      <td class="num">${c5.midget ? `${fmtNum(c5.midget, 0)} (${c5.midgetCil})` : ''}</td>
      <td class="num">${c5.tiny ? `${fmtNum(c5.tiny, 0)} (${c5.tinyCil})` : ''}</td>
      <td class="num"><b>${fmtNum(acL - cL, 0)}</b></td>
      <td class="num"><b>${fmtNum(acM - cM, 0)}</b></td>
      <td class="num"><b>${fmtNum(acZ - cZ, 0)}</b></td>
      <td class="num"><b>${fmtNum(acD - cD, 0)}</b></td>
      <td class="num"><b>${fmtNum(acT - cT, 0)}</b></td>
    </tr>`;
  }
  return `
    <table class="cp-sheet">
      <tr><th colspan="4">BENEFICIADORA INGAMA</th><th colspan="9">PRE-LIMPIEZA Y CLASIFICADO DIGITAL — KARDEX DE SALDOS POR CALIBRE</th><th colspan="4">RC.PD.04 · Rev. 01</th></tr>
      <tr><td colspan="6"><b>Lote Prov.:</b> ${hdr.lote_proveedor || '—'}</td><td colspan="5"><b>Lote Traz.:</b> ${hdr.lote_trazabilidad || '—'}</td><td colspan="6"><b>Cant. Lote:</b> ${fmtNum(hdr.cantidad_kg_lote, 2)} kg</td></tr>
      <tr>
        <th colspan="6">CLASIFICADO EN RC.PD.03 [Kg]</th>
        <th colspan="6">INGRESO A CILINDROS RC.PD.05 [Kg (Cil.)]</th>
        <th colspan="5">SALDO DISPONIBLE MPHC [Kg]</th>
      </tr>
      <tr class="subhead">
        <th>Fecha</th><th>LARGE</th><th>MEDIUM</th><th>MEZCL.</th><th>MIDGET</th><th>TINY</th>
        <th>Fecha</th><th>LARGE</th><th>MEDIUM</th><th>MEZCL.</th><th>MIDGET</th><th>TINY</th>
        <th>LARGE</th><th>MEDIUM</th><th>MEZCL.</th><th>MIDGET</th><th>TINY</th>
      </tr>
      ${bodyRows || '<tr><td colspan="17" style="text-align:center; padding:18px;">Sin datos en RC.PD.03 o RC.PD.05 aún</td></tr>'}
      <tr class="tot">
        <td>TOTAL</td>
        <td class="num">${fmtNum(s3.large, 0)}</td><td class="num">${fmtNum(s3.medium, 0)}</td><td class="num">${fmtNum(s3.mezclada, 0)}</td><td class="num">${fmtNum(s3.midget, 0)}</td><td class="num">${fmtNum(s3.tiny, 0)}</td>
        <td>CILIND.</td>
        <td class="num">${fmtNum(s5.large, 0)}</td><td class="num">${fmtNum(s5.medium, 0)}</td><td class="num">${fmtNum(s5.mezclada, 0)}</td><td class="num">${fmtNum(s5.midget, 0)}</td><td class="num">${fmtNum(s5.tiny, 0)}</td>
        <td class="num">${fmtNum(sd.large, 0)}</td><td class="num">${fmtNum(sd.medium, 0)}</td><td class="num">${fmtNum(sd.mezclada, 0)}</td><td class="num">${fmtNum(sd.midget, 0)}</td><td class="num">${fmtNum(sd.tiny, 0)}</td>
      </tr>
    </table>`;
}

function buildPd06ExcelHtml() {
  const hdr = getSharedHdr();
  const blocks = (STATE.loteRows || []).map((r, idx) => {
    const dp = r.datos_payload || {};
    const L = dp.large || {}, M = dp.medium || {}, D = dp.midget || {}, T = dp.tiny || {};
    return `
      <tr><th colspan="7" style="background:#EDEDED; color:#000;">Salida #${idx + 1} · Fecha Ingreso: ${fmtDateLatam(dp.fecha_ingreso || r.fecha_registro)} · Fecha Salida: ${fmtDateLatam(dp.fecha_salida || r.fecha_registro)} ${dp.hora_salida ? '· Hora: ' + dp.hora_salida : ''}</th></tr>
      <tr class="subhead"><th>Calibre / Concepto</th><th>Depósito</th><th>Kg</th><th>% H</th><th>Podrida D-Po</th><th>Tierra D-TO</th><th>Merma Hum.</th></tr>
      <tr><td><b>LARGE</b></td><td>${L.dep || 'D-01'}</td><td class="num">${fmtNum(L.kg, 1)}</td><td class="num">${L.h ?? ''}%</td><td></td><td></td><td></td></tr>
      <tr><td><b>MEDIUM</b></td><td>${M.dep || 'D-02'}</td><td class="num">${fmtNum(M.kg, 1)}</td><td class="num">${M.h ?? ''}%</td><td></td><td></td><td></td></tr>
      <tr><td><b>MIDGET</b></td><td>${D.dep || 'D-03'}</td><td class="num">${fmtNum(D.kg, 1)}</td><td class="num">${D.h ?? ''}%</td><td></td><td></td><td></td></tr>
      <tr><td><b>TINY</b></td><td>${T.dep || 'D-04'}</td><td class="num">${fmtNum(T.kg, 1)}</td><td class="num">${T.h ?? ''}%</td><td></td><td></td><td></td></tr>
      <tr><td>Podrida / Tierra / Humedad</td><td>D-Po / D-TO</td><td></td><td></td><td class="num">${fmtNum(dp.podrida, 1)}</td><td class="num">${fmtNum((Number(dp.tierraOmbl)||0)+(Number(dp.tierraCil)||0), 1)}</td><td class="num">${fmtNum(dp.mermaHum, 1)}</td></tr>
      <tr class="tot"><td colspan="2">TOTAL SALIDA #${idx + 1}</td><td class="num">${fmtNum(dp.subBueno ?? r.kilos_salida, 1)}</td><td>Bueno</td><td colspan="3" class="num">TOTAL GENERAL: ${fmtNum(dp.totalKg ?? r.kilos_entrada, 1)} kg</td></tr>`;
  }).join('');
  return `
    <table class="cp-sheet">
      <tr><th colspan="2">BENEFICIADORA INGAMA</th><th colspan="3">SALIDA DE CILINDROS — INGRESO A DEPÓSITO MPSC</th><th colspan="2">RC.PD.06 · Rev. 01</th></tr>
      <tr><td colspan="3"><b>Lote Prov.:</b> ${hdr.lote_proveedor || '—'}</td><td colspan="2"><b>Lote Traz.:</b> ${hdr.lote_trazabilidad || '—'}</td><td colspan="2"><b>Carac.:</b> ${hdr.caracteristica}</td></tr>
      ${blocks || '<tr><td colspan="7" style="text-align:center; padding:18px;">Sin salidas registradas en RC.PD.06 aún</td></tr>'}
    </table>`;
}

function buildPd05ExcelHtml() {
  const hdr = getSharedHdr();
  let gCal = { large: 0, medium: 0, mezclada: 0, midget: 0, tiny: 0 };
  let gIn = 0, gBueno = 0, gNegra = 0, gImp = 0, gHum = 0, gBalance = 0, gMerma = 0;

  const corridasHtml = STATE.loteRows.map((r, idx) => {
    const dp = r.datos_payload || {};
    const cils = dp.cilindros || { 1: {}, 2: {}, 3: {} };
    const m = dp.metricas || {};
    gIn += Number(m.totIngreso ?? r.kilos_entrada) || 0;
    gBueno += Number(m.pesoBueno ?? r.kilos_salida) || 0;
    gNegra += Number(m.negra) || 0;
    gImp += Number(m.impurezas) || 0;
    gHum += Number(m.humedadKg) || 0;
    gBalance += Number(m.totBalance) || 0;
    gMerma += Number(m.mermaKg ?? r.merma_kg) || 0;

    return [1, 2, 3].map(cNum => {
      const cObj = cils[cNum] || {};
      let rowSum = 0;
      const calCells = CALIBRES_5.map(cal => {
        const d = cObj[cal.key] || {};
        const p = Number(d.peso) || 0;
        rowSum += p;
        gCal[cal.key] += p;
        return `<td class="num">${p ? fmtNum(p,0) : ''}</td><td class="num">${d.h_in || ''}</td><td class="num">${d.h_out || ''}</td>`;
      }).join('');

      const salidaCells = cNum === 1 ? `
        <td class="num" rowspan="3"><b>${fmtNum(m.pesoBueno ?? r.kilos_salida, 0)}</b></td>
        <td class="num" rowspan="3">${fmtNum(m.negra, 1)}</td>
        <td class="num" rowspan="3">${fmtNum(m.impurezas, 1)}</td>
        <td class="num" rowspan="3">${fmtNum(m.humedadKg, 1)}</td>
        <td class="num" rowspan="3"><b>${fmtNum(m.totBalance, 0)}</b></td>
        <td class="num" rowspan="3"><b>${fmtNum(m.mermaKg ?? r.merma_kg, 1)}</b></td>
        <td class="num" rowspan="3"><b>${fmtNum(m.mermaPct ?? r.merma_pct, 2)}%</b></td>
      ` : '';

      return `<tr>
        ${cNum === 1 ? `<td rowspan="3" class="num"><b>${dp.proceso_numero ?? (idx + 1)}</b></td>` : ''}
        <td class="num">${cNum}</td>
        <td>${dp.fecha_ingreso || r.fecha_registro}</td>
        <td>${dp.fecha_salida || r.fecha_registro}</td>
        <td>${dp.presion_caldero || '8-9'}</td>
        ${calCells}
        <td class="num"><b>${fmtNum(rowSum, 0)}</b></td>
        ${salidaCells}
      </tr>`;
    }).join('');
  }).join('');

  const gMermaPct = gIn > 0 ? (gMerma * 100) / gIn : 0;
  const lastDp05 = (STATE.loteRows[STATE.loteRows.length - 1] || {}).datos_payload || {};
  const fCtrl05 = STATE.currentFirma || lastDp05.firma_control || null;
  const fSeg05 = lastDp05.firma_seguimiento || null;
  return `
    <table class="cp-sheet">
      <tr><th colspan="5">BENEFICIADORA INGAMA</th><th colspan="17">CONTROL DE INGRESO DE ALMENDRA A CILINDROS (PPRO-03)</th><th colspan="6">RC.PD.05 · Rev. 01</th></tr>
      <tr><td colspan="6"><b>Lote Proveedor:</b> ${hdr.lote_proveedor || '—'}</td><td colspan="6"><b>Lote Ingama:</b> ${hdr.lote_trazabilidad || '—'}</td><td colspan="8"><b>Resp. Control:</b> ${hdr.responsable_control || '—'} · ${renderFirmaImgHtml(fCtrl05, 'Sin firmar')}</td><td colspan="8"><b>Resp. Seguimiento:</b> ${hdr.responsable_seguimiento || '—'} · ${renderFirmaImgHtml(fSeg05, '⏳ Pendiente autorización')}</td></tr>
      <tr>
        <th rowspan="2">Proc.</th><th rowspan="2">Cil.</th><th rowspan="2">F. Ingreso</th><th rowspan="2">F. Salida</th><th rowspan="2">P° Cald.</th>
        <th colspan="3">LARGE</th><th colspan="3">MEDIUM</th><th colspan="3">MEZCLADA</th><th colspan="3">MIDGET</th><th colspan="3">TINY</th>
        <th rowspan="2">TOTAL ING.</th>
        <th rowspan="2">Peso Bueno</th><th rowspan="2">Alm. Negra</th><th rowspan="2">Otras Imp.</th><th rowspan="2">Humedad</th><th rowspan="2">TOTAL SAL.</th><th rowspan="2">MERMA Kg</th><th rowspan="2">MERMA %</th>
      </tr>
      <tr class="subhead">
        <th>Peso</th><th>%Hi</th><th>%Hs</th><th>Peso</th><th>%Hi</th><th>%Hs</th><th>Peso</th><th>%Hi</th><th>%Hs</th><th>Peso</th><th>%Hi</th><th>%Hs</th><th>Peso</th><th>%Hi</th><th>%Hs</th>
      </tr>
      ${corridasHtml || '<tr><td colspan="28" style="text-align:center; padding:18px;">Sin corridas registradas aún</td></tr>'}
      <tr class="tot">
        <td colspan="5">TOTAL LOTE</td>
        <td class="num">${fmtNum(gCal.large,0)}</td><td></td><td></td>
        <td class="num">${fmtNum(gCal.medium,0)}</td><td></td><td></td>
        <td class="num">${fmtNum(gCal.mezclada,0)}</td><td></td><td></td>
        <td class="num">${fmtNum(gCal.midget,0)}</td><td></td><td></td>
        <td class="num">${fmtNum(gCal.tiny,0)}</td><td></td><td></td>
        <td class="num">${fmtNum(gIn,0)}</td>
        <td class="num">${fmtNum(gBueno,0)}</td><td class="num">${fmtNum(gNegra,1)}</td><td class="num">${fmtNum(gImp,1)}</td><td class="num">${fmtNum(gHum,1)}</td><td class="num">${fmtNum(gBalance,0)}</td>
        <td class="num">${fmtNum(gMerma,1)}</td><td class="num">${fmtNum(gMermaPct,2)}%</td>
      </tr>
    </table>`;
}

function buildPd06ExcelHtml() {
  const hdr = getSharedHdr();
  const rows = STATE.loteRows || [];
  const lastDp = (rows[rows.length - 1] || {}).datos_payload || {};
  const fCtrl = STATE.currentFirma || lastDp.firma_control || null;
  const fSeg = lastDp.firma_seguimiento || null;
  const deps = ['D-01', 'D-02', 'D-03', 'D-04', 'D-05', 'D-06', 'D-07', 'D-08', 'D-09'];

  const lotDep = {};
  deps.forEach(d => { lotDep[d] = 0; });
  let lotPo = 0, lotTO = 0, lotHum = 0, lotTot = 0, lotBueno = 0;

  const blocksHtml = rows.map((r, idx) => {
    const dp = r.datos_payload || {};
    const bDep = {};
    deps.forEach(d => { bDep[d] = 0; });
    const items = [
      { name: 'LARGE', obj: dp.large || {}, def: 'D-01' },
      { name: 'MEDIUM', obj: dp.medium || {}, def: 'D-02' },
      { name: 'MIDGET', obj: dp.midget || {}, def: 'D-03' },
      { name: 'TINY', obj: dp.tiny || {}, def: 'D-04' },
    ];
    let blockBueno = 0;
    const calRowsHtml = items.map(it => {
      const kg = Number(it.obj.kg) || 0;
      const dep = String(it.obj.dep || it.def).trim();
      if (kg > 0 && bDep[dep] !== undefined) { bDep[dep] += kg; lotDep[dep] += kg; }
      blockBueno += kg;
      const cells = deps.map(d => {
        if (d === dep && kg > 0) {
          return `<td class="num">${fmtNum(kg, 0)}</td><td class="num">${it.obj.h != null && it.obj.h !== '' ? it.obj.h + '%' : ''}</td>`;
        }
        return '<td></td><td></td>';
      }).join('');
      return `<tr><td style="background:#E2EFDA; font-weight:700;">${it.name}</td>${cells}<td></td><td></td><td></td><td class="num"><b>${fmtNum(kg, 0)}</b></td></tr>`;
    }).join('');

    const pod = Number(dp.podrida) || 0;
    const to1 = Number(dp.tierraOmbl) || 0;
    const to2 = Number(dp.tierraCil) || 0;
    const hum = Number(dp.mermaHum) || 0;
    const blockTO = to1 + to2;
    const blockTot = blockBueno + pod + blockTO + hum;
    lotBueno += blockBueno; lotPo += pod; lotTO += blockTO; lotHum += hum; lotTot += blockTot;

    const emptyDeps = '<td></td>'.repeat(18);
    const depTotCells = deps.map(d => `<td class="num"><b>${fmtNum(bDep[d], 0)}</b></td><td class="num">0</td>`).join('');

    return `
      <tr><td colspan="23" style="background:#F8FAFC; font-weight:700; text-align:left;">
        Salida #${idx + 1} · <b>Lote Traz.:</b> ${hdr.lote_trazabilidad || '—'} · <b>Lote Prov.:</b> ${hdr.lote_proveedor || '—'} · <b>Fecha Salida:</b> ${fmtDateLatam(dp.fecha_salida || r.fecha_registro)} ${dp.hora_salida ? '· ' + dp.hora_salida : ''} · <b>${hdr.caracteristica}</b>
      </td></tr>
      <tr class="subhead" style="background:#E2EFDA;">
        <th>F. ING: ${fmtDateLatam(dp.fecha_ingreso || r.fecha_registro)}</th>
        ${deps.map(d => `<th colspan="2">${d}</th>`).join('')}
        <th>D-Po.</th><th>D-TO</th><th>Merma Hum.</th><th>TOTAL</th>
      </tr>
      <tr class="subhead" style="background:#E2EFDA;">
        <th>Concepto</th>${deps.map(() => '<th>Kg</th><th>%H</th>').join('')}<th>Kg</th><th>Kg</th><th>Kg</th><th>Kg</th>
      </tr>
      ${calRowsHtml}
      <tr><td style="background:#E2EFDA; font-weight:700;">Podrida</td>${emptyDeps}<td class="num">${pod ? fmtNum(pod, 1) : ''}</td><td></td><td></td><td class="num">${fmtNum(pod, 0)}</td></tr>
      <tr><td style="background:#E2EFDA; font-weight:700;">Tierra/Ombligos</td>${emptyDeps}<td></td><td class="num">${to1 ? fmtNum(to1, 1) : ''}</td><td></td><td class="num">${fmtNum(to1, 0)}</td></tr>
      <tr><td style="background:#E2EFDA; font-weight:700;">Tierra/cilindro</td>${emptyDeps}<td></td><td class="num">${to2 ? fmtNum(to2, 1) : ''}</td><td></td><td class="num">${fmtNum(to2, 0)}</td></tr>
      <tr><td style="background:#E2EFDA; font-weight:700;">Merma Humedad</td>${emptyDeps}<td></td><td></td><td class="num">${hum ? fmtNum(hum, 1) : ''}</td><td class="num">${fmtNum(hum, 0)}</td></tr>
      <tr class="tot" style="background:#E2EFDA;">
        <td>TOTAL</td>${depTotCells}<td class="num">${fmtNum(pod, 0)}</td><td class="num">${fmtNum(blockTO, 0)}</td><td class="num">${fmtNum(hum, 0)}</td><td class="num"><b>${fmtNum(blockTot, 0)}</b></td>
      </tr>`;
  }).join('');

  const lotTotRowHtml = rows.length ? `
    <tr class="tot" style="background:#C6EFCE; border-top:2px solid #000;">
      <td><b>TOTAL LOTE</b></td>
      ${deps.map(d => `<td class="num"><b>${fmtNum(lotDep[d], 0)}</b></td><td></td>`).join('')}
      <td class="num"><b>${fmtNum(lotPo, 0)}</b></td>
      <td class="num"><b>${fmtNum(lotTO, 0)}</b></td>
      <td class="num"><b>${fmtNum(lotHum, 0)}</b></td>
      <td class="num"><b>${fmtNum(lotTot, 0)}</b></td>
    </tr>
    <tr>
      <td colspan="19"></td>
      <td colspan="3" style="text-align:right; font-weight:800; color:#1E3A8A;">TOTAL BUENO (MPS):</td>
      <td class="num" style="font-weight:800; color:#1E3A8A;">${fmtNum(lotBueno, 0)}</td>
    </tr>` : '';

  return `
    <table class="cp-sheet">
      <tr><th colspan="5">BENEFICIADORA INGAMA</th><th colspan="13">SALIDA DE CILINDROS - INGRESO A DEPÓSITOS DE MPS</th><th colspan="5">RC.PD.06 · Rev. 01</th></tr>
      <tr><td colspan="12"><b>Resp. Control:</b> ${hdr.responsable_control || '—'} · ${renderFirmaImgHtml(fCtrl, 'Sin firmar')}</td><td colspan="11"><b>Resp. Seguimiento:</b> ${hdr.responsable_seguimiento || '—'} · ${renderFirmaImgHtml(fSeg, '⏳ Pendiente autorización')}</td></tr>
      ${blocksHtml || '<tr><td colspan="23" style="text-align:center; padding:18px;">Sin salidas registradas aún</td></tr>'}
      ${lotTotRowHtml}
    </table>`;
}

function buildPd07ExcelHtml() {
  const hdr = getSharedHdr();
  const s = { large: 0, medium: 0, midget: 0, tiny: 0 };
  const sumIn = { large: 0, medium: 0, midget: 0, tiny: 0, tot: 0 };
  const sumOut = { large: 0, medium: 0, midget: 0, tiny: 0, tot: 0 };

  // Combinar Parte 1 (Ingresos automáticos de RC.PD.06) + Parte 2 (Salidas a Sancochado)
  const combined = [];
  (STATE.pd07Ingresos06 || []).forEach(r => {
    combined.push({
      tipo_mov: 'INGRESO',
      fecha: r.fecha,
      ingreso: { large: r.large, medium: r.medium, midget: r.midget, tiny: r.tiny },
      salida: {},
    });
  });
  (STATE.loteRows || []).forEach(r => {
    const dp = r.datos_payload || {};
    if (dp.tipo_mov === 'INGRESO') return;
    combined.push({
      tipo_mov: 'SALIDA',
      fecha: dp.fecha || r.fecha_registro,
      n_plla: dp.n_plla,
      ingreso: {},
      salida: dp.salida || {},
    });
  });

  const rowsHtml = combined.map(dp => {
    const ing = dp.ingreso || {};
    const sal = dp.salida || {};
    const isIn = dp.tipo_mov === 'INGRESO';

    const iL = Number(ing.large)||0, iM = Number(ing.medium)||0, iD = Number(ing.midget)||0, iT = Number(ing.tiny)||0;
    const rowInTot = iL + iM + iD + iT;
    sumIn.large+=iL; sumIn.medium+=iM; sumIn.midget+=iD; sumIn.tiny+=iT; sumIn.tot+=rowInTot;

    const oL = sal.large||{}, oM = sal.medium||{}, oD = sal.midget||{}, oT = sal.tiny||{};
    const kL = Number(oL.kg)||0, kM = Number(oM.kg)||0, kD = Number(oD.kg)||0, kT = Number(oT.kg)||0;
    const rowOutTot = kL + kM + kD + kT;
    sumOut.large+=kL; sumOut.medium+=kM; sumOut.midget+=kD; sumOut.tiny+=kT; sumOut.tot+=rowOutTot;

    s.large += iL - kL; s.medium += iM - kM; s.midget += iD - kD; s.tiny += iT - kT;
    const sTot = s.large + s.medium + s.midget + s.tiny;

    return `<tr>
      <td>${isIn ? fmtDateLatam(dp.fecha) : ''}</td>
      <td class="num">${iL ? fmtNum(iL,0) : ''}</td><td class="num">${iM ? fmtNum(iM,0) : ''}</td><td class="num">${iD ? fmtNum(iD,0) : ''}</td><td class="num">${iT ? fmtNum(iT,0) : ''}</td>
      <td class="num"><b>${rowInTot ? fmtNum(rowInTot,0) : ''}</b></td>
      <td class="num">${!isIn ? (dp.n_plla || '') : ''}</td><td>${!isIn ? fmtDateLatam(dp.fecha) : ''}</td>
      <td class="num">${kL ? fmtNum(kL,0) : ''}</td><td class="num">${kL && oL.h ? oL.h + '%' : ''}</td><td class="num">${kL && oL.corte ? oL.corte + '%' : ''}</td><td class="num">${kL ? (oL.caja ?? 22) : ''}</td>
      <td class="num">${kM ? fmtNum(kM,0) : ''}</td><td class="num">${kM && oM.h ? oM.h + '%' : ''}</td><td class="num">${kM && oM.corte ? oM.corte + '%' : ''}</td><td class="num">${kM ? (oM.caja ?? 22) : ''}</td>
      <td class="num">${kD ? fmtNum(kD,0) : ''}</td><td class="num">${kD && oD.h ? oD.h + '%' : ''}</td><td class="num">${kD && oD.corte ? oD.corte + '%' : ''}</td><td class="num">${kD ? (oD.caja ?? 22) : ''}</td>
      <td class="num">${kT ? fmtNum(kT,0) : ''}</td><td class="num">${kT && oT.h ? oT.h + '%' : ''}</td><td class="num">${kT && oT.corte ? oT.corte + '%' : ''}</td><td class="num">${kT ? (oT.caja ?? 22) : ''}</td>
      <td class="num"><b>${fmtNum(rowOutTot,0)}</b></td>
      <td class="num">${fmtNum(s.large,0)}</td><td class="num">${fmtNum(s.medium,0)}</td><td class="num">${fmtNum(s.midget,0)}</td><td class="num">${fmtNum(s.tiny,0)}</td>
      <td class="num"><b>${fmtNum(sTot,0)}</b></td>
    </tr>`;
  }).join('');

  const mermaDep = sumIn.tot - sumOut.tot;
  const mermaDepPct = sumIn.tot > 0 ? (mermaDep * 100) / sumIn.tot : 0;
  const lastDp07 = (STATE.loteRows[STATE.loteRows.length - 1] || {}).datos_payload || {};
  const fCtrl07 = STATE.currentFirma || lastDp07.firma_control || null;
  const fSeg07 = lastDp07.firma_seguimiento || null;
  return `
    <table class="cp-sheet">
      <tr><th colspan="6">BENEFICIADORA INGAMA</th><th colspan="19">INGRESO Y SALIDA DE MPSC A SANCOCHADO</th><th colspan="5">RC.PD.07 · Rev. 01</th></tr>
      <tr><td colspan="6"><b>Lote Prov.:</b> ${hdr.lote_proveedor || '—'}</td><td colspan="6"><b>Lote Traz.:</b> ${hdr.lote_trazabilidad || '—'} (${hdr.caracteristica})</td><td colspan="9"><b>Resp. Control:</b> ${hdr.responsable_control || '—'} · ${renderFirmaImgHtml(fCtrl07, 'Sin firmar')}</td><td colspan="9"><b>Seguimiento:</b> ${hdr.responsable_seguimiento || '—'} · ${renderFirmaImgHtml(fSeg07, '⏳ Pendiente autorización')}</td></tr>
      <tr>
        <th colspan="6">INGRESO A DEPÓSITOS [Kg]</th>
        <th colspan="19">SALIDA A SANCOCHADO [Kg]</th>
        <th colspan="5">SALDOS EN DEPÓSITO [Kg]</th>
      </tr>
      <tr class="subhead">
        <th>F. Ing.</th><th>LARGE</th><th>MEDIUM</th><th>MIDGET</th><th>TINY</th><th>TOTAL</th>
        <th>Plla</th><th>F. Sanc.</th>
        <th>LARGE</th><th>%H</th><th>%C</th><th>Caja</th>
        <th>MEDIUM</th><th>%H</th><th>%C</th><th>Caja</th>
        <th>MIDGET</th><th>%H</th><th>%C</th><th>Caja</th>
        <th>TINY</th><th>%H</th><th>%C</th><th>Caja</th>
        <th>TOTAL SAL.</th>
        <th>LARGE</th><th>MEDIUM</th><th>MIDGET</th><th>TINY</th><th>TOTAL SALDO</th>
      </tr>
      ${rowsHtml || '<tr><td colspan="30" style="text-align:center; padding:18px;">Sin movimientos aún</td></tr>'}
      <tr class="tot">
        <td>TOTAL</td>
        <td class="num">${fmtNum(sumIn.large,0)}</td><td class="num">${fmtNum(sumIn.medium,0)}</td><td class="num">${fmtNum(sumIn.midget,0)}</td><td class="num">${fmtNum(sumIn.tiny,0)}</td><td class="num">${fmtNum(sumIn.tot,0)}</td>
        <td colspan="2"></td>
        <td class="num">${fmtNum(sumOut.large,0)}</td><td colspan="3"></td>
        <td class="num">${fmtNum(sumOut.medium,0)}</td><td colspan="3"></td>
        <td class="num">${fmtNum(sumOut.midget,0)}</td><td colspan="3"></td>
        <td class="num">${fmtNum(sumOut.tiny,0)}</td><td colspan="3"></td>
        <td class="num">${fmtNum(sumOut.tot,0)}</td>
        <td colspan="5"></td>
      </tr>
      <tr>
        <td colspan="6" style="font-weight:800; text-align:left;">Kilos y % Merma en Depósito: <b>${fmtNum(mermaDep, 0)} kg</b> (${fmtNum(mermaDepPct, 2)}%)</td>
        <td colspan="24"></td>
      </tr>
    </table>`;
}

function buildGenericExcelHtml(code) {
  const reg = STATE.selectedReg || { codigo_registro: code, nombre: code, clasificacion: 'CALIDAD' };
  const rowsHtml = (STATE.loteRows || []).map(r => {
    const dp = r.datos_payload || {};
    return `<tr>
      <td>${r.fecha_registro || ''}</td>
      <td>${r.planilla || ''}</td>
      <td>${dp.lote_proveedor || 'GENERAL'}</td>
      <td>${dp.lote_trazabilidad || '—'}</td>
      <td>${dp.medicion || '—'}</td>
      <td class="num">${dp.cantidad ?? ''}</td>
      <td><b>${r.cumple_norma === false ? 'NO (DESVÍO)' : 'SÍ'}</b></td>
      <td>${dp.observaciones || ''}</td>
      <td>${dp.responsable_control || ''} ${renderFirmaImgHtml(dp.firma_control, '')}</td>
      <td>${renderFirmaImgHtml(dp.firma_seguimiento, '⏳ Pendiente')}</td>
    </tr>`;
  }).join('');
  return `
    <table class="cp-sheet">
      <tr><th colspan="2">BENEFICIADORA INGAMA</th><th colspan="6">${reg.nombre}</th><th colspan="2">${reg.codigo_registro} · ${reg.clasificacion}</th></tr>
      <tr class="subhead"><th>Fecha</th><th>Planilla/Área</th><th>Lote Prov.</th><th>Lote Traz.</th><th>Medición / Parámetro</th><th>Cant.</th><th>Cumple</th><th>Observaciones</th><th>Control + Firma 1</th><th>Seguimiento (Firma 2)</th></tr>
      ${rowsHtml || '<tr><td colspan="10" style="text-align:center; padding:18px;">Sin registros aún</td></tr>'}
    </table>`;
}

function openExcelPreview(code) {
  let html = '', title = '', sheet = 'Hoja1', fname = `${code}.xls`;
  if (code === 'RC.PD.01') {
    const cp = buildCurrentCpObject();
    html = buildCpExcelHtml(cp);
    sheet = cp.cp_numero || '000001';
    title = `RC.PD.01 — Hoja CP ${sheet}`;
    fname = `RC.PD.01_CP_${sheet}.xls`;
  } else if (code === 'RC.PD.02') {
    const g = STATE.pd02Groups[STATE.pd02ActiveGroupIdx || 0];
    const lp = (g && g.lp) || 'SIN_LOTE';
    sheet = lp.slice(0, 30);
    title = `RC.PD.02 — Resumen Lote: ${lp}`;
    fname = `RC.PD.02_${lp.replace(/\s+/g, '_')}.xls`;
    html = buildPd02ExcelHtml();
  } else if (LOTE_BASED_REGS.includes(code)) {
    const lp = getSharedHdr().lote_proveedor || 'SIN_LOTE';
    sheet = lp.slice(0, 30);
    title = `${code} — Pestaña Lote: ${lp}`;
    fname = `${code}_${lp.replace(/\s+/g, '_')}.xls`;
    if (code === 'RC.PD.03') html = buildPd03ExcelHtml();
    if (code === 'RC.PD.04') html = buildPd04ExcelHtml();
    if (code === 'RC.PD.05') html = buildPd05ExcelHtml();
    if (code === 'RC.PD.06') html = buildPd06ExcelHtml();
    if (code === 'RC.PD.07') html = buildPd07ExcelHtml();
    if (code === 'RC.CC.1.1') html = buildCc11ExcelHtml();
    if (code === 'RC.CC.14') html = buildCc14ExcelHtml();
    if (code === 'RC.CC.17') html = buildCc17ExcelHtml();
  } else {
    sheet = code.slice(0, 30);
    title = `${code} — Hoja de Control`;
    fname = `${code}_INGAMA.xls`;
    html = buildGenericExcelHtml(code);
  }
  STATE.excelExportHtml = html;
  STATE.excelExportSheetName = sheet;
  STATE.excelExportFilename = fname;
  document.getElementById('modalExcelTitle').textContent = title;
  document.getElementById('modalExcelBody').innerHTML = html;
  document.getElementById('excelModal').classList.add('open');
}

function openSavedCpExcel(idx) {
  const row = STATE.recentCps[idx];
  if (!row || !row.datos_payload) return;
  const cp = row.datos_payload;
  const sheet = cp.cp_numero || row.planilla || '000001';
  STATE.excelExportHtml = buildCpExcelHtml(cp);
  STATE.excelExportSheetName = sheet;
  STATE.excelExportFilename = `RC.PD.01_CP_${sheet}.xls`;
  document.getElementById('modalExcelTitle').textContent = `RC.PD.01 — Hoja CP ${sheet}`;
  document.getElementById('modalExcelBody').innerHTML = STATE.excelExportHtml;
  document.getElementById('excelModal').classList.add('open');
}

function closeExcelModal() { document.getElementById('excelModal').classList.remove('open'); }

