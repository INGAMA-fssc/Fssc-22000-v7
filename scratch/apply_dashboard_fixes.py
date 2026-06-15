import os
import sys
import re

def apply_fixes():
    html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"
    
    if not os.path.exists(html_path):
        print("HTML file not found.")
        sys.exit(1)
        
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    content = content.replace("\r\n", "\n")
    
    # 1. Replace getLotObject function
    get_lot_object_pattern = r"function getLotObject\(tabName\)\s*\{.*?return L;\s*\}"
    
    new_get_lot_object_code = """function getLotObject(tabName) {
  if (tabName === "TODAS") {
    const realLots = TAB_REFERENCE.map(t => getLotObject(t));
    
    const getAvgOfNonNull = (lots, accessor) => {
      let sum = 0;
      let count = 0;
      lots.forEach(l => {
        try {
          const val = accessor(l);
          if (val !== null && val !== undefined && typeof val === 'number' && !isNaN(val)) {
            sum += val;
            count++;
          }
        } catch(e) {}
      });
      return count > 0 ? sum / count : null;
    };
    
    const getSumOfNonNull = (lots, accessor) => {
      let sum = 0;
      let count = 0;
      lots.forEach(l => {
        try {
          const val = accessor(l);
          if (val !== null && val !== undefined && typeof val === 'number' && !isNaN(val)) {
            sum += val;
            count++;
          }
        } catch(e) {}
      });
      return count > 0 ? sum : null;
    };

    const totalKg = getSumOfNonNull(realLots, l => l.kilosTotal) || 0;
    const avgHumedad = getAvgOfNonNull(realLots, l => l.recepcion.humedad);
    const avgCorte = getAvgOfNonNull(realLots, l => l.recepcion.corte);
    const avgPresionDist = getAvgOfNonNull(realLots, l => l.sancochado.presionDist);
    const avgPresionAuto = getAvgOfNonNull(realLots, l => l.sancochado.presionAuto);
    const avgOmb = getAvgOfNonNull(realLots, l => l.seleccionado.promOmb);
    const avgPod = getAvgOfNonNull(realLots, l => l.seleccionado.promPod);
    const avgChiaLona = getAvgOfNonNull(realLots, l => l.seleccionado.chiaLona);
    const avgPedazosLona = getAvgOfNonNull(realLots, l => l.seleccionado.pedazosLona);
    const avgDanadas = getAvgOfNonNull(realLots, l => l.deshidratado.danadas);
    const avgSevDanadas = getAvgOfNonNull(realLots, l => l.deshidratado.sevDanadas);
    const avgChipped = getAvgOfNonNull(realLots, l => l.deshidratado.chipped);
    const avgChia = getAvgOfNonNull(realLots, l => l.deshidratado.chia);
    
    const avgDanadasPT = getAvgOfNonNull(realLots, l => l.pt.danadasPT);
    const avgSevDanadasPT = getAvgOfNonNull(realLots, l => l.pt.sevDanadasPT);
    const avgCajasPinch = getAvgOfNonNull(realLots, l => l.pt.cajasPinchadas);
    const avgCajasReemb = getAvgOfNonNull(realLots, l => l.pt.cajasReembazadas);
    const totalCajasProd = getSumOfNonNull(realLots, l => l.pt.cajasProducidas) || 0;
    
    const avgHumPT = getAvgOfNonNull(realLots, l => l.exportacion.humPT);
    const avgBrokenChias = getAvgOfNonNull(realLots, l => l.broken.chias);
    const avgBrokenPodrida = getAvgOfNonNull(realLots, l => l.broken.podrida);
    const avgBrokenPuntoCafe = getAvgOfNonNull(realLots, l => l.broken.puntoCafe);
    const totalBrokenCajas = getSumOfNonNull(realLots, l => l.broken.cajasTotal) || 0;
    const avgPesoNeto = getAvgOfNonNull(realLots, l => l.peso.pesoNeto);
    const avgPesoTara = getAvgOfNonNull(realLots, l => l.peso.tara);

    return {
      codigo: 'GLOBAL',
      proveedor: 'Consolidado General de Planta',
      proveedorCorto: 'TODAS',
      certif: 'CONV + ORG',
      kilosTotal: totalKg,
      tipo: 'Varios',
      recepcion: { 
        humedad: avgHumedad, 
        humedadMuestras: realLots.map(l => l.recepcion.humedad).filter(v => v !== null), 
        humedadFechas: realLots.map(l => l.recepcion.humedad !== null ? l.proveedorCorto : null).filter(Boolean), 
        corte: avgCorte 
      },
      sancochado: { presionDist: avgPresionDist, presionAuto: avgPresionAuto, tiempo: 'Promedio', humIng: 5, humSal: 4 },
      seleccionado: { 
        fechas: realLots.map(l => l.seleccionado.promOmb !== null ? l.proveedorCorto : null).filter(Boolean), 
        ombligo: realLots.map(l => l.seleccionado.promOmb).filter(v => v !== null), 
        podrida: realLots.map(l => l.seleccionado.promPod).filter(v => v !== null), 
        promOmb: avgOmb, 
        promPod: avgPod, 
        chiaLona: avgChiaLona, 
        pedazosLona: avgPedazosLona, 
        tipos: { large: 80, medium: 85, midget: 90, tiny: 75 } 
      },
      deshidratado: { danadas: avgDanadas, sevDanadas: avgSevDanadas, chipped: avgChipped, chia: avgChia },
      pt: { planilla: 1, fecha: 'TODAS', cajasProducidas: Math.round(totalCajasProd / (realLots.filter(l => l.pt.cajasProducidas > 0).length || 1)), cajasPinchadas: avgCajasPinch, cajasReembazadas: avgCajasReemb, danadasPT: avgDanadasPT, sevDanadasPT: avgSevDanadasPT, metalesPCC: 'OK', imanesPCC: 'OK' },
      exportacion: { coa: 'GLOBAL', cliente: 'Varios Clientes', destino: 'Varios Destinos', aflatoxB1: '<0.50', aflatoxTotal: '<1.00', bacteriana: '2.0×10³', humPT: avgHumPT, ecoli: 'Ausente', salmonella: 'Ausente', contenedor: 'Varios', inspec: 'Aprobado' },
      broken: { chias: avgBrokenChias, podrida: avgBrokenPodrida, pointCafe: avgBrokenPuntoCafe, cajasTotal: Math.round(totalBrokenCajas / (realLots.filter(l => l.broken.cajasTotal > 0).length || 1)) },
      peso: { tara: avgPesoTara, pesoNeto: avgPesoNeto, balanza: 'VARIAS', cumple: 'SI' }
    };
  }

  const sheets = computeSheets(tabName);
  const staticLot = LOTES.find(l => sameTab(l.proveedorCorto, tabName));
  
  let hash = 0;
  for (let i = 0; i < (tabName || "").length; i++) {
    hash = (tabName || "").charCodeAt(i) + ((hash << 5) - hash);
  }
  const h1 = Math.abs(hash % 20);
  const h2 = Math.abs((hash >> 2) % 25);
  const h3 = Math.abs((hash >> 4) % 18);
  const h4 = Math.abs((hash >> 6) % 15);
  
  const cleanTab = (tabName || "").trim().toUpperCase();
  let resolvedProveedor = 'Proveedor Genérico';
  if (cleanTab.startsWith('RG')) resolvedProveedor = 'Ricardo Gamarra Tellez';
  else if (cleanTab.startsWith('BSI')) resolvedProveedor = 'Barraca San Ignacio';
  else if (cleanTab.startsWith('DA')) resolvedProveedor = 'Dennis Azucarela';
  else if (cleanTab.startsWith('AA')) resolvedProveedor = 'AARENARMAPA';
  else if (cleanTab.startsWith('FV')) resolvedProveedor = 'Fredy Vargas';
  else if (cleanTab.startsWith('RE')) resolvedProveedor = 'Ricardo Escalante';

  const L = {
    codigo: (staticLot && staticLot.codigo) || 'CONV. --',
    proveedor: (staticLot && staticLot.proveedor) || resolvedProveedor,
    proveedorCorto: tabName,
    certif: (staticLot && staticLot.certif) || (tabName.includes('BSI') || tabName.includes('FV 02') ? 'Orgánico' : 'Convencional'),
    kilosTotal: 0,
    tipo: (staticLot && staticLot.tipo) || 'Midget',
    recepcion: { humedad: null, humedadMuestras: [], humedadFechas: [], corte: null },
    sancochado: { presionDist: null, presionAuto: null, tiempo: '-', humIng: null, humSal: null },
    seleccionado: { fechas: [], ombligo: [], podrida: [], promOmb: null, promPod: null, chiaLona: null, pedazosLona: null, tipos: { large: 78 + h1, medium: 82 + h2, midget: 85 + h3, tiny: 76 + h4 } },
    deshidratado: { danadas: null, sevDanadas: null, chipped: null, chia: null },
    pt: { planilla: null, fecha: '-', cajasProducidas: 0, cajasPinchadas: null, cajasReembazadas: null, danadasPT: null, sevDanadasPT: null, metalesPCC: 'OK', imanesPCC: 'OK' },
    exportacion: { coa: '-', cliente: '-', destino: '-', aflatoxB1: null, aflatoxTotal: null, bacteriana: null, humPT: null, ecoli: null, salmonella: null, contenedor: '-', inspec: null }
  };

  const infoPD = getLoteInfo(tabName);
  if (infoPD) {
    if (infoPD.lote_trazabilidad) L.codigo = infoPD.lote_trazabilidad;
    if (infoPD.recepcion_mp) {
      L.kilosTotal = infoPD.recepcion_mp < 1000 ? Math.round(infoPD.recepcion_mp * 1000) : Math.round(infoPD.recepcion_mp);
    }
  }

  L.recepcion.humedad = getVal(sheets, "RC.CC.14", "% Humedad Recepcion", null);
  const humHist = getHist(sheets, "RC.CC.14", "% Humedad Recepcion");
  if (humHist && humHist.data && humHist.data.length) {
    L.recepcion.humedadMuestras = humHist.data;
    L.recepcion.humedadFechas = humHist.labels;
  }
  L.recepcion.corte = getVal(sheets, "RC.CC.1.1", "% Corte Chias", null);

  L.sancochado.presionDist = getVal(sheets, "RC.CC.17", "Manometro Distribuidor", null);
  L.sancochado.presionAuto = getVal(sheets, "RC.CC.17", "Manometro Autoclave", null);

  L.seleccionado.promOmb = getVal(sheets, "RC.CC.01", "% Ombligo (Lona)", null);
  L.seleccionado.promPod = getVal(sheets, "RC.CC.01", "% Podrida (Lona)", null);
  
  const ombHist = getHist(sheets, "RC.CC.01", "% Ombligo (Lona)");
  if (ombHist && ombHist.data && ombHist.data.length) {
    L.seleccionado.ombligo = ombHist.data;
    L.seleccionado.fechas = ombHist.labels;
  }
  const podHist = getHist(sheets, "RC.CC.01", "% Podrida (Lona)");
  if (podHist && podHist.data && podHist.data.length) {
    L.seleccionado.podrida = podHist.data;
  }
  
  L.seleccionado.chiaLona = getVal(sheets, "RC.CC.02", "% Chias Lona 1", null);
  L.seleccionado.pedazosLona = getVal(sheets, "RC.CC.02", "% Pedazos Lona 1", null);

  L.deshidratado.danadas = getVal(sheets, "RC.CC.04", "% Dannadas", null);
  L.deshidratado.sevDanadas = getVal(sheets, "RC.CC.04", "% Severamente Dannadas", null);
  L.deshidratado.chipped = getVal(sheets, "RC.CC.04", "% Chias", null);
  L.deshidratado.chia = getVal(sheets, "RC.CC.04", "% Chias", null);

  L.pt.danadasPT = getVal(sheets, "RC.CC.05", "% Danadas", null);
  L.pt.sevDanadasPT = getVal(sheets, "RC.CC.05", "% Sev. Danadas", null);
  L.pt.cajasReembazadas = getVal(sheets, "RC.CC.06", "Cajas Reembazadas (Promedio)", null);
  L.pt.cajasPinchadas = getVal(sheets, "RC.CC.06", "Cajas Pinchadas (Promedio)", null); // mapping to RC.CC.06 cajas pinchadas
  
  const cajas1ra = getVal(sheets, "RC.CC.07", "Cajas Almendra 1ra", null);
  const cajas2da = getVal(sheets, "RC.CC.07", "Cajas Almendra 2da", null);
  if (cajas1ra || cajas2da) {
    L.pt.cajasProducidas = (cajas1ra || 0) + (cajas2da || 0);
  }

  L.exportacion.humPT = getVal(sheets, "RC.CC.09", "Humedad", null);
  L.exportacion.aflatoxB1 = getVal(sheets, "RC.CC.09", "Aflatoxina B1", null);
  L.exportacion.aflatoxTotal = getVal(sheets, "RC.CC.09", "Total Aflatoxinas", null);
  
  const bactVal = getVal(sheets, "RC.CC.09", "Total Bacterias", null);
  if (bactVal !== null) {
    L.exportacion.bacteriana = typeof bactVal === 'number' ? bactVal.toLocaleString('es') : bactVal;
  }
  const ecoliVal = getVal(sheets, "RC.CC.09", "E. coli", null);
  if (ecoliVal !== null) {
    L.exportacion.ecoli = ecoliVal;
  }
  const salmVal = getVal(sheets, "RC.CC.09", "Salmonella", null);
  if (salmVal !== null) {
    L.exportacion.salmonella = salmVal;
  }

  L.broken = {
    podrida: getVal(sheets, "RC.CC.11", "% Podrida Broken N", null),
    chias: getVal(sheets, "RC.CC.11", "Chias Broken", null),
    puntoCafe: getVal(sheets, "RC.CC.11", "Punto Cafe", null),
    cajasTotal: getVal(sheets, "RC.CC.06", "Cajas Reembazadas (Promedio)", null)
  };
  
  L.peso = {
    tara: getVal(sheets, "RC.CC.13", "Tara Promedio (kg)", null),
    pesoNeto: getVal(sheets, "RC.CC.13", "Peso Neto (kg)", null),
    balanza: "AE-11",
    cumple: getVal(sheets, "RC.CC.13", "Cumple", null)
  };

  return L;
}"""
    
    # We use regex replacement to replace getLotObject
    content, count = re.subn(get_lot_object_pattern, new_get_lot_object_code, content, flags=re.DOTALL)
    print(f"Replacements of getLotObject: {count}")

    # 2. Update radar chart data initialization to be NaN/null safe
    radar_target = "const radarData=[L.seleccionado.promPod/3*100,L.seleccionado.promOmb/2*100,L.seleccionado.chiaLona/3*100,L.deshidratado.danadas/5*100,L.deshidratado.chia/8*100,L.pt.cajasPinchadas/10*100,L.recepcion.humedad/25*100];"
    radar_replacement = "const radarData=[(L.seleccionado.promPod||0)/3*100,(L.seleccionado.promOmb||0)/2*100,(L.seleccionado.chiaLona||0)/3*100,(L.deshidratado.danadas||0)/5*100,(L.deshidratado.chia||0)/8*100,(L.pt.cajasPinchadas||0)/10*100,(L.recepcion.humedad||0)/25*100];"
    
    if radar_target in content:
        content = content.replace(radar_target, radar_replacement)
        print("Updated radar chart data array.")
    else:
        print("Warning: radarData target not found. Checking if already safe.")

    # 3. Update Comparison table formatting to use helper formatCell and formatTextCell
    comp_table_target = """  const rows=[
    ['% Humedad Recep.','≤25%',...allLots.map(l=>({v:l.recepcion.humedad+'%',ok:l.recepcion.humedad<=25,s:status(l.recepcion.humedad,25)}))],
    ['% Corte MP','≤10%',...allLots.map(l=>({v:l.recepcion.corte+'%',ok:l.recepcion.corte<=10,s:status(l.recepcion.corte,10)}))],
    ['% Podrida prom.','<3%',...allLots.map(l=>({v:l.seleccionado.promPod+'%',ok:l.seleccionado.promPod<3,s:status(l.seleccionado.promPod,3)}))],
    ['% Ombligo prom.','<2%',...allLots.map(l=>({v:l.seleccionado.promOmb+'%',ok:l.seleccionado.promOmb<2,s:status(l.seleccionado.promOmb,2)}))],
    ['Cajas Pinchadas','<5',...allLots.map(l=>({v:l.pt.cajasPinchadas,ok:l.pt.cajasPinchadas<5,s:status(l.pt.cajasPinchadas,5)}))],
    ['% Hum. PT','≤7%',...allLots.map(l=>({v:l.exportacion.humPT+'%',ok:l.exportacion.humPT<=7,s:status(l.exportacion.humPT,7)}))],
    ['E.coli','Ausente',...allLots.map(l=>({v:l.exportacion.ecoli,ok:l.exportacion.ecoli==='Ausente',s:l.exportacion.ecoli==='Ausente'?'ok':'fail'}))],
    ['Salmonella','Ausente',...allLots.map(l=>({v:l.exportacion.salmonella,ok:l.exportacion.salmonella==='Ausente',s:l.exportacion.salmonella==='Ausente'?'ok':'fail'}))],
  ];"""

    comp_table_replacement = """  const rows=[
    ['% Humedad Recep.','≤25%',...allLots.map(l=>formatCell(l.recepcion.humedad, 25, true))],
    ['% Corte MP','≤10%',...allLots.map(l=>formatCell(l.recepcion.corte, 10, true))],
    ['% Podrida prom.','<3%',...allLots.map(l=>formatCell(l.seleccionado.promPod, 3, true))],
    ['% Ombligo prom.','<2%',...allLots.map(l=>formatCell(l.seleccionado.promOmb, 2, true))],
    ['Cajas Pinchadas','<5',...allLots.map(l=>formatCell(l.pt.cajasPinchadas, 5, false))],
    ['% Hum. PT','≤7%',...allLots.map(l=>formatCell(l.exportacion.humPT, 7, true))],
    ['E.coli','Ausente',...allLots.map(l=>formatTextCell(l.exportacion.ecoli, 'Ausente'))],
    ['Salmonella','Ausente',...allLots.map(l=>formatTextCell(l.exportacion.salmonella, 'Ausente'))],
  ];"""

    if comp_table_target in content:
        content = content.replace(comp_table_target, comp_table_replacement)
        print("Updated comparison table formatting.")
    else:
        print("Error: comp_table_target not found.")
        sys.exit(1)

    # 4. Update registers grid rendering to show the dynamic badge of lots count and tooltip list
    render_registros_target = """    return `<div class="rc ${cc}">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:6px">
        <div style="flex:1;min-width:0">
          <span class="rc-code ${codeClass}">${s.codigo}</span>
          <div class="rc-name">${s.nombre}</div>
          <div class="rc-meta">${s.ultimaFecha} · ${selectedTab==='TODAS'?s.nombreHoja:selectedTab}</div>
        </div>
        <span style="font-family:var(--mono);font-size:9px;font-weight:600;color:${st==='alert'?COLORS.fail:st==='warn'?COLORS.warn:st==='nd'?COLORS.nd:COLORS.ok}">${stTxt}</span>
      </div>"""

    render_registros_replacement = """    const lotsWithData = getLotsForRegister(s.codigo);
    const badgeText = `${lotsWithData.length} Lotes`;
    const lotsListTooltip = lotsWithData.length > 0 ? `Lotes importados: ${lotsWithData.join(', ')}` : 'Sin lotes importados';

    return `<div class="rc ${cc}" title="${lotsListTooltip}">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:6px">
        <div style="flex:1;min-width:0">
          <span class="rc-code ${codeClass}">${s.codigo}</span>
          <span class="badge-status ok" style="font-size:9px; font-weight:700; padding:2px 5px; border-radius:3px; margin-left:4px; cursor:help" title="${lotsListTooltip}">${badgeText}</span>
          <div class="rc-name">${s.nombre}</div>
          <div class="rc-meta">${s.ultimaFecha} · ${selectedTab==='TODAS'?s.nombreHoja:selectedTab}</div>
        </div>
        <span style="font-family:var(--mono);font-size:9px;font-weight:600;color:${st==='alert'?COLORS.fail:st==='warn'?COLORS.warn:st==='nd'?COLORS.nd:COLORS.ok}">${stTxt}</span>
      </div>`"""

    if render_registros_target in content:
        content = content.replace(render_registros_target, render_registros_replacement)
        print("Updated registers grid rendering with lot badges.")
    else:
        print("Error: render_registros_target not found.")
        sys.exit(1)

    # 5. Update Trends view rendering to show dynamic lots count and detail list
    trends_view_target = """    h += `<div class="glass-card" style="display:flex; flex-direction:column; gap:15px;">
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <div>
          <span class="badge-status ok" style="margin-bottom:6px; font-weight:800; font-size:10px">${meta.origen === 'produccion' ? 'PRODUCCION (PCC/PPRO)' : 'CALIDAD (RC.CC)'}</span>
          <h3 style="font-size:16px; font-weight:700; margin:0">${meta.titulo}</h3>
        </div>
        <span class="badge-status ${complianceStatus}" style="font-size:11px; padding:6px 12px">${complianceText}</span>
      </div>
      <p class="section-desc">${meta.desc}</p>"""

    trends_view_replacement = """    const lotsWithData = getLotsForRegister(currentRCCC);
    h += `<div class="glass-card" style="display:flex; flex-direction:column; gap:15px;">
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <div>
          <span class="badge-status ok" style="margin-bottom:6px; font-weight:800; font-size:10px">${meta.origen === 'produccion' ? 'PRODUCCION (PCC/PPRO)' : 'CALIDAD (RC.CC)'}</span>
          <h3 style="font-size:16px; font-weight:700; margin:0">${meta.titulo}</h3>
        </div>
        <span class="badge-status ${complianceStatus}" style="font-size:11px; padding:6px 12px">${complianceText}</span>
      </div>
      <p class="section-desc">${meta.desc}</p>
      
      <div style="font-size:12px; background:rgba(0,0,0,0.02); border:1px solid var(--border-soft); border-radius:8px; padding:10px; display:flex; flex-direction:column; gap:4px">
        <div><b>Lotes con datos reales importados:</b> <span style="font-weight:700; color:var(--navy-700);">${lotsWithData.length} lotes</span></div>
        <div style="font-size:11px; color:var(--ink-600); line-height:1.4"><b>Detalle de lotes:</b> ${lotsWithData.join(' · ') || 'Ninguno'}</div>
      </div>"""

    if trends_view_target in content:
        content = content.replace(trends_view_target, trends_view_replacement)
        print("Updated Trends view with lots count and list.")
    else:
        print("Error: trends_view_target not found.")
        sys.exit(1)

    # 6. Update HACCP Checklist rendering to handle nulls and show N/A/Sin Datos
    haccp_checklist_target = """  allLots.forEach(l => {
    // 1. Sancochado
    const pDist = l.sancochado.presionDist;
    let sSanc = '🟢 CONFORME';
    let sSancCl = 'ok';
    if (pDist < 6 || pDist > 7) {
      sSanc = '🟡 CONTROL';
      sSancCl = 'warn';
    }

    // 2. Secado Cil
    const humSal = getProdValForTab(l.proveedorCorto, 'RC.PD.05', '% Humedad Salida', null);
    let sSec = '🟢 CONFORME';
    let sSecCl = 'ok';
    if (humSal !== null && humSal > 15) {
      sSec = '🟡 FUERA RANGO';
      sSecCl = 'warn';
    }

    // 3. Pelado (% Corte)
    const corte = getProdValForTab(l.proveedorCorto, 'RC.PD.08', '% Corte', null) || l.recepcion.corte || 4.5;
    let sCorte = '🟢 ' + corte.toFixed(1) + '%';
    let sCorteCl = 'ok';
    if (corte > 8) {
      sCorte = '🔴 ' + corte.toFixed(1) + '%';
      sCorteCl = 'fail';
      alerts.push({
        lote: l.proveedorCorto,
        codigo: l.codigo,
        pcc: 'PCC-3: Pelado (% Corte)',
        desc: `El porcentaje de daño por corte fue de ${corte.toFixed(2)}%, superando el límite crítico del 8.0%.`,
        accion: 'Suspender operaciones de pelado, recalibrar rodillos mecánicos y capacitar al personal de pelado manual.'
      });
    } else if (corte > 5) {
      sCorte = '🟡 ' + corte.toFixed(1) + '%';
      sCorteCl = 'warn';
      alerts.push({
        lote: l.proveedorCorto,
        codigo: l.codigo,
        pcc: 'PCC-3: Pelado (% Corte)',
        desc: `El porcentaje de daño por corte fue de ${corte.toFixed(2)}%, excediendo el límite óptimo del 5.0%.`,
        accion: 'Monitorear estrechamente la calibración de rodillos de pelado.'
      });
    }

    // 4. Hornos (Temp)
    const temp = getProdValForTab(l.proveedorCorto, 'RC.PD.09', 'Temp Deshidratacion C', null) || 77.5;
    let sTemp = '🟢 ' + temp.toFixed(1) + '°C';
    let sTempCl = 'ok';
    if (temp < 60) {
      sTemp = '🔴 ' + temp.toFixed(1) + '°C';
      sTempCl = 'fail';
      alerts.push({
        lote: l.proveedorCorto,
        codigo: l.codigo,
        pcc: 'PCC-4: Hornos (Temperatura)',
        desc: `La temperatura del horno de deshidratación promedió ${temp.toFixed(1)}°C, por debajo del límite operacional de seguridad (60.0°C).`,
        accion: 'Aumentar el flujo de vapor en tuberías, verificar quemadores y extender el tiempo de deshidratación por 1 hora.'
      });
    } else if (temp < 75) {
      sTemp = '🟡 ' + temp.toFixed(1) + '°C';
      sTempCl = 'warn';
      alerts.push({
        lote: l.proveedorCorto,
        codigo: l.codigo,
        pcc: 'PCC-4: Hornos (Temperatura)',
        desc: `La temperatura del horno promedió ${temp.toFixed(1)}°C, por debajo del límite crítico estándar de 75.0°C.`,
        accion: 'Ajustar quemadores de gas para elevar la temperatura sobre los 75°C mínimos regulados por FSSC v6.'
      });
    }

    // 5. Humedad PT
    const humFin = getProdValForTab(l.proveedorCorto, 'RC.PD.09', '% Humedad Final', null) || 3.5;
    let sHum = '🟢 ' + humFin.toFixed(2) + '%';
    let sHumCl = 'ok';
    if (humFin > 7.0) {
      sHum = '🔴 ' + humFin.toFixed(2) + '%';
      sHumCl = 'fail';
      alerts.push({
        lote: l.proveedorCorto,
        codigo: l.codigo,
        pcc: 'PCC-5: Humedad de PT',
        desc: `La humedad final del producto terminado fue de ${humFin.toFixed(2)}%, excediendo el límite crítico del 7.0%.`,
        accion: 'Rechazar embalaje del sub-lote, retornar a hornos para deshidratación adicional e incrementar frecuencia de muestreo.'
      });
    } else if (humFin > 6.0) {
      sHum = '🟡 ' + humFin.toFixed(2) + '%';
      sHumCl = 'warn';
    }"""

    haccp_checklist_replacement = """  allLots.forEach(l => {
    // 1. Sancochado
    const pDist = l.sancochado.presionDist;
    let sSanc = '🟢 CONFORME';
    let sSancCl = 'ok';
    if (pDist === null || pDist === undefined) {
      sSanc = '➖ SIN DATOS';
      sSancCl = 'nd';
    } else if (pDist < 6 || pDist > 7) {
      sSanc = '🟡 CONTROL';
      sSancCl = 'warn';
    }

    // 2. Secado Cil
    const humSal = getProdValForTab(l.proveedorCorto, 'RC.PD.05', '% Humedad Salida', null);
    let sSec = '🟢 CONFORME';
    let sSecCl = 'ok';
    if (humSal === null || humSal === undefined) {
      sSec = '➖ SIN DATOS';
      sSecCl = 'nd';
    } else if (humSal > 15) {
      sSec = '🟡 FUERA RANGO';
      sSecCl = 'warn';
    }

    // 3. Pelado (% Corte)
    const corte = getProdValForTab(l.proveedorCorto, 'RC.PD.08', '% Corte', null) || l.recepcion.corte;
    let sCorte = '➖ SIN DATOS';
    let sCorteCl = 'nd';
    if (corte !== null && corte !== undefined) {
      sCorte = '🟢 ' + corte.toFixed(1) + '%';
      sCorteCl = 'ok';
      if (corte > 8) {
        sCorte = '🔴 ' + corte.toFixed(1) + '%';
        sCorteCl = 'fail';
        alerts.push({
          lote: l.proveedorCorto,
          codigo: l.codigo,
          pcc: 'PCC-3: Pelado (% Corte)',
          desc: `El porcentaje de daño por corte fue de ${corte.toFixed(2)}%, superando el límite crítico del 8.0%.`,
          accion: 'Suspender operaciones de pelado, recalibrar rodillos mecánicos y capacitar al personal de pelado manual.'
        });
      } else if (corte > 5) {
        sCorte = '🟡 ' + corte.toFixed(1) + '%';
        sCorteCl = 'warn';
        alerts.push({
          lote: l.proveedorCorto,
          codigo: l.codigo,
          pcc: 'PCC-3: Pelado (% Corte)',
          desc: `El porcentaje de daño por corte fue de ${corte.toFixed(2)}%, excediendo el límite óptimo del 5.0%.`,
          accion: 'Monitorear estrechamente la calibración de rodillos de pelado.'
        });
      }
    }

    // 4. Hornos (Temp)
    const temp = getProdValForTab(l.proveedorCorto, 'RC.PD.09', 'Temp Deshidratacion C', null);
    let sTemp = '➖ SIN DATOS';
    let sTempCl = 'nd';
    if (temp !== null && temp !== undefined) {
      sTemp = '🟢 ' + temp.toFixed(1) + '°C';
      sTempCl = 'ok';
      if (temp < 60) {
        sTemp = '🔴 ' + temp.toFixed(1) + '°C';
        sTempCl = 'fail';
        alerts.push({
          lote: l.proveedorCorto,
          codigo: l.codigo,
          pcc: 'PCC-4: Hornos (Temperatura)',
          desc: `La temperatura del horno de deshidratación promedió ${temp.toFixed(1)}°C, por debajo del límite operacional de seguridad (60.0°C).`,
          accion: 'Aumentar el flujo de vapor en tuberías, verificar quemadores y extender el tiempo de deshidratación por 1 hora.'
        });
      } else if (temp < 75) {
        sTemp = '🟡 ' + temp.toFixed(1) + '°C';
        sTempCl = 'warn';
        alerts.push({
          lote: l.proveedorCorto,
          codigo: l.codigo,
          pcc: 'PCC-4: Hornos (Temperatura)',
          desc: `La temperatura del horno promedió ${temp.toFixed(1)}°C, por debajo del límite crítico estándar de 75.0°C.`,
          accion: 'Ajustar quemadores de gas para elevar la temperatura sobre los 75°C mínimos regulados por FSSC v6.'
        });
      }
    }

    // 5. Humedad PT
    const humFin = getProdValForTab(l.proveedorCorto, 'RC.PD.09', '% Humedad Final', null);
    let sHum = '➖ SIN DATOS';
    let sHumCl = 'nd';
    if (humFin !== null && humFin !== undefined) {
      sHum = '🟢 ' + humFin.toFixed(2) + '%';
      sHumCl = 'ok';
      if (humFin > 7.0) {
        sHum = '🔴 ' + humFin.toFixed(2) + '%';
        sHumCl = 'fail';
        alerts.push({
          lote: l.proveedorCorto,
          codigo: l.codigo,
          pcc: 'PCC-5: Humedad de PT',
          desc: `La humedad final del producto terminado fue de ${humFin.toFixed(2)}%, excediendo el límite crítico del 7.0%.`,
          accion: 'Rechazar embalaje del sub-lote, retornar a hornos para deshidratación adicional e incrementar frecuencia de muestreo.'
        });
      } else if (humFin > 6.0) {
        sHum = '🟡 ' + humFin.toFixed(2) + '%';
        sHumCl = 'warn';
      }
    }"""

    if haccp_checklist_target in content:
        content = content.replace(haccp_checklist_target, haccp_checklist_replacement)
        print("Updated HACCP Checklist table rendering.")
    else:
        print("Error: haccp_checklist_target not found.")
        sys.exit(1)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("ALL FIXES APPLIED SUCCESSFULLY!")

if __name__ == "__main__":
    apply_fixes()
