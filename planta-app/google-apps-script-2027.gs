/**
 * =========================================================================
 * INGAMA — GOOGLE APPS SCRIPT UNIFICADO (DATOS PRODUCCIÓN 2027)
 * Conecta RC.PD.01, RC.PD.03, RC.PD.05 y RC.PD.07 + Firmas Digitales (1 y 2)
 * =========================================================================
 * Instrucciones:
 * 1. Abre tu archivo RC.PD.01 de "Datos Producción 2027" -> Extensiones -> Apps Script.
 * 2. Reemplaza todo el código por este archivo y guarda (Ctrl+S).
 * 3. Haz clic en "Implementar" -> "Gestionar implementaciones" -> ícono lápiz (Editar)
 *    -> en Versión elige "Nueva versión" -> "Implementar" (mantiene tu misma URL /exec).
 */

const SECRET_TOKEN = 'INGAMA-DRIVE-2026';

// IDs reales de tus archivos en "Datos Producción 2027" y "Datos Calidad 2027"
const SHEET_IDS_2027 = {
  'RC.PD.01': '1Te0Y_BDVk7TeBhW84HIocVK7potDeAD65TAiOiyPykU',
  'RC.PD.02': '1_BuyFsNwZBmGhBY9XzIkfOFTKc2ZsQKaY0kiNkJ4feA',
  'RC.PD.03': '1MHFf_S64MDX3ESzyv1UFwDOWK1SfIHxHKXrAQvaTZ9Q',
  'RC.PD.04': '1IaWUVrat-NDpfNCa1KNiebrxeRdOPHoD6bKqsKg7-vg',
  'RC.PD.05': '1lVguGljb-e1ighSVayAx77yfjol6vy1qP1vkizpGLIc',
  'RC.PD.06': '18P3TbaKX9GjFD3ye2UBtR5iVnK4HFv79V7-knpT3JHg',
  'RC.PD.07': '1z-tkPzDyZ5HG0N3dKcpTmXOj3wPQdxO2ZGzDuPYSX0E',
  'RC.PD.08': '1AxmDDanD0vRUp-fbi6DQYk6tAbKsS-AkVnDdvztRlZs',
  'RC.PD.09': '1M-LHo4FDBtIqMpiHRhjfjHY-spyo8iV5bp6SQ8x8OMc',
  'RC.PD.10': '170fJb9MQcaO4ukgaV-E0OBzsWYbytmK-m1aKH1Xjj2k',
  'RC.PD.11': '1ab92oE9pPxhYukQqN8rO7KqIg_Sl7kVT-hYs5Klpr5s',
  'RC.PD.11.1': '1eqSblamgGFhDz9o2Q9K3enjHrDtnLcVGjIirECCx6Y0',
  'RC.PD.12': '1MX9AlquCYMZVxLDajYopZ9oBtCaGGrl6kNordxlj7Uo',
  'RC.PD.13': '1FktKbcSzJgAaBoC7PFABRAcCivCaaSnLVjVlj9mDh-s',
  'RC.PD.15': '14MbQIZt7f68zgGrcNULH5riLW0s1PB_2jvh4O1nXF3A',
  'RC.CC.1.1': '1Z-DgejXI5w9i_tgGCCdYuLgD5UnjdIhG6ka5wh7DVtI',
  'RC.CC.14': '1a7PhFGAEd4eVlr8GhBCRXhQ6U3Ibt4q05SO52eHaP-0',
  'RC.CC.17': '1c5lq72y6R7k2LAXEi2uahjJ9Ep_hVAYG_vIrihW_rhg',
};

function doPost(e) {
  try {
    const body = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    if (body.token !== SECRET_TOKEN) {
      return jsonOut({ ok: false, error: 'Token inválido' });
    }
    const codigo = body.codigo_registro || 'RC.PD.01';
    const ssId = body.spreadsheet_id || SHEET_IDS_2027[codigo];
    if (!ssId) {
      return jsonOut({ ok: false, error: 'Código de registro no soportado: ' + codigo });
    }
    const ss = SpreadsheetApp.openById(ssId);
    const action = String(body.action || 'upsert').toLowerCase();
    const d = body.datos || {};

    if (action === 'delete') {
      const targetTab = String(body.tab_name || d.cp_numero || d.lote_proveedor || '').trim();
      const delRes = deleteTabSafe(ss, targetTab);
      SpreadsheetApp.flush();
      return jsonOut({ ok: true, action: 'delete', codigo: codigo, spreadsheetId: ssId, tab: targetTab, deleted: delRes.deleted, reason: delRes.reason || '' });
    }

    let tabName = '';
    if (codigo === 'RC.PD.01') tabName = syncRcPd01(ss, d);
    else if (codigo === 'RC.PD.02') tabName = syncRcPd02(ss, d);
    else if (codigo === 'RC.PD.03') tabName = syncRcPd03(ss, d);
    else if (codigo === 'RC.PD.04') tabName = syncRcPd04(ss, d);
    else if (codigo === 'RC.PD.05') tabName = syncRcPd05(ss, d);
    else if (codigo === 'RC.PD.06') tabName = syncRcPd06(ss, d);
    else if (codigo === 'RC.PD.07') tabName = syncRcPd07(ss, d);
    else if (codigo === 'RC.CC.1.1') tabName = syncRcCc1_1(ss, d);
    else if (codigo === 'RC.CC.14') tabName = syncRcCc14(ss, d);
    else if (codigo === 'RC.CC.17') tabName = syncRcCc17(ss, d);
    else return jsonOut({ ok: false, error: 'Sin manejador para ' + codigo });

    SpreadsheetApp.flush();
    return jsonOut({ ok: true, codigo: codigo, spreadsheetId: ssId, tab: tabName });
  } catch (err) {
    return jsonOut({ ok: false, error: String(err && err.message ? err.message : err) });
  }
}

function jsonOut(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

// Elimina de forma segura una pestaña en Drive (nunca borra PLANTILLA ni la última hoja)
function deleteTabSafe(ss, rawName) {
  const name = String(rawName || '').trim();
  if (!name || name.toUpperCase() === 'PLANTILLA' || name.toUpperCase() === 'INICIO') {
    return { deleted: false, reason: 'Pestaña protegida o vacía' };
  }
  const sh = ss.getSheetByName(name) || ss.getSheetByName(name.slice(0, 30));
  if (!sh) return { deleted: false, reason: 'No existe en Drive' };
  if (ss.getSheets().length <= 1) {
    sh.clear();
    sh.getImages().forEach(function (img) { img.remove(); });
    return { deleted: true, reason: 'Última hoja limpiada' };
  }
  ss.deleteSheet(sh);
  return { deleted: true };
}

// Convierte fechas ISO 'YYYY-MM-DD' -> 'DD/MM/YYYY' para Google Drive
function fmtFechaLatam(val) {
  if (!val) return '';
  var m = String(val).match(/^(\d{4})-(\d{2})-(\d{2})/);
  return m ? (m[3] + '/' + m[2] + '/' + m[1]) : String(val);
}

// Escribe fecha exactamente como 'DD/MM/YYYY' sin que Google Sheets invierta mes/día
function putDateLatam(range, val) {
  range.setNumberFormat('@').setValue(fmtFechaLatam(val));
}

// Inserta imagen PNG base64 (firma_control o firma_seguimiento) sobre una celda
function putSignatureImage(sheet, dataUrl, col, row, widthPx, heightPx) {
  if (!dataUrl || String(dataUrl).indexOf('data:image') !== 0) return;
  try {
    const parts = String(dataUrl).split(',');
    if (parts.length < 2) return;
    const bytes = Utilities.base64Decode(parts[1]);
    const blob = Utilities.newBlob(bytes, 'image/png', 'firma.png');
    // Eliminar imágenes previas ancladas en la misma celda para no encimar al editar
    sheet.getImages().forEach(function (img) {
      const a = img.getAnchorCell();
      if (a.getRow() === row && a.getColumn() === col) img.remove();
    });
    const over = sheet.insertImage(blob, col, row, 4, 2);
    over.setWidth(widthPx || 120);
    over.setHeight(heightPx || 36);
  } catch (_) {}
}

function ensureSheetCols(sh, minCols) {
  var maxC = sh.getMaxColumns();
  if (maxC < minCols) {
    sh.insertColumnsAfter(maxC, minCols - maxC);
  }
}

function getOrCreateLotSheet(ss, rawName) {
  const name = String(rawName || 'SIN_LOTE').trim().slice(0, 30) || 'SIN_LOTE';
  let sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    const inicio = ss.getSheetByName('INICIO');
    if (inicio && ss.getSheets().length > 1) {
      try { ss.deleteSheet(inicio); } catch (_) {}
    }
  } else {
    try { sh.getRange(1, 1, sh.getMaxRows(), sh.getMaxColumns()).breakApart(); } catch (_) {}
    sh.clear();
    sh.getImages().forEach(function (img) { img.remove(); });
  }
  ensureSheetCols(sh, 32);
  return sh;
}

// =========================================================================
// 1) RC.PD.01 — Clona la pestaña plantilla oficial y llena el CP + Firmas
// =========================================================================
function syncRcPd01(ss, cp) {
  const tabName = String(cp.cp_numero || '000001').trim();
  let sh = ss.getSheetByName(tabName);
  if (!sh) {
    const tpl = ss.getSheetByName('PLANTILLA') || ss.getSheets()[0];
    sh = tpl.copyTo(ss).setName(tabName);
  }

  sh.getRange('P4').setValue(tabName);
  sh.getRange('A5').setValue('Responsable de Control: ' + (cp.responsable_control || ''));
  sh.getRange('A6').setValue('Responsable de Seguimiento: ' + (cp.responsable_seguimiento || ''));

  const tipo = String(cp.tipo_mp || 'CONVENCIONAL').toUpperCase();
  sh.getRange('E8').setValue(tipo.indexOf('ORG') >= 0);
  sh.getRange('L8').setValue(tipo.indexOf('FAIR') >= 0);
  sh.getRange('P8').setValue(tipo.indexOf('CONV') >= 0);

  sh.getRange('A10').setValue('Lugar de Recepción: ' + (cp.lugar_recepcion || 'Riberalta'));
  putDateLatam(sh.getRange('J10'), cp.fecha_recepcion);
  sh.getRange('O10').setValue(cp.no_deposito || '');

  sh.getRange('C12').setValue(cp.proveedor || '');
  sh.getRange('J12').setValue(cp.lote_proveedor || '');
  sh.getRange('P12').setValue(cp.lote_trazabilidad || '');

  sh.getRange('D14').setValue(cp.departamento || '');
  sh.getRange('I14').setValue(cp.provincia || '');
  sh.getRange('O14').setValue(cp.municipio || '');

  sh.getRange('E16').setValue(cp.guia_transporte || '');
  sh.getRange('J16').setValue(cp.nota_venta || '');
  sh.getRange('B18').setValue(cp.cfo || '');
  sh.getRange('P18').setValue(cp.codigo_certificadora || '');

  sh.getRange('A20').setValue('Nombre del Conductor: ' + (cp.conductor || ''));
  sh.getRange('F20').setValue('C.I.: ' + (cp.ci_conductor || '') + '     Placa: ' + (cp.placa || ''));
  sh.getRange('M20').setValue('Marca: ' + (cp.marca || '') + '     Color: ' + (cp.color || ''));

  const chk = cp.condiciones_transporte || {};
  const etq = chk.etiqueta_docs !== false;
  sh.getRange('I18').setValue(etq); sh.getRange('L18').setValue(etq);
  const f = chk.fisicos !== false, q = chk.quimicos !== false, b = chk.biologicos !== false, et = chk.estado_transporte !== false;
  sh.getRange('B26').setValue(f);  sh.getRange('D26').setValue(!f);
  sh.getRange('F26').setValue(q);  sh.getRange('H26').setValue(!q);
  sh.getRange('J26').setValue(b);  sh.getRange('L26').setValue(!b);
  sh.getRange('N26').setValue(et); sh.getRange('P26').setValue(!et);

  // Limpiar y escribir las hasta 40 pesadas (4 órdenes x 10 filas en filas 31..40)
  sh.getRange('A31:B40').clearContent();
  sh.getRange('D31:E40').clearContent();
  sh.getRange('G31:H40').clearContent();
  sh.getRange('J31:K40').clearContent();

  const pesadas = Array.isArray(cp.pesadas) ? cp.pesadas : [];
  const cols = [[1, 2], [4, 5], [7, 8], [10, 11]];
  for (var o = 0; o < 4; o++) {
    for (var i = 0; i < 10; i++) {
      var p = pesadas[o * 10 + i];
      if (p) {
        sh.getRange(31 + i, cols[o][0]).setValue(Number(p.sacos) || 0);
        sh.getRange(31 + i, cols[o][1]).setValue(Number(p.kg) || 0);
      }
    }
  }

  const res = cp.resumen || {};
  sh.getRange('P38').setValue(Number(res.impurezas) || 0);
  sh.getRange('P39').setValue(Number(res.corte) || 0);
  const pCaja = Number(res.pesoCaja) || 22.6;
  sh.getRange('E43').setValue(pCaja);
  sh.getRange('N43').setValue(pCaja);

  const cumple = chk.cumple_mp !== false;
  sh.getRange('N45').setValue(cumple);
  sh.getRange('P45').setValue(!cumple);

  // Firmas 1 (Control en O5) y 2 (Seguimiento en O6 cuando se autorice)
  putSignatureImage(sh, cp.firma_control, 15, 5, 115, 32);
  putSignatureImage(sh, cp.firma_seguimiento, 15, 6, 115, 32);
  return tabName;
}

// =========================================================================
// 1B) RC.PD.02 — RECEPCIÓN CASTAÑA EN CÁSCARA (ESTRUCTURA OFICIAL 12 COLUMNAS A..L)
// =========================================================================
function cleanCpNumGs(v) {
  return String(v || '').trim().replace(/^P-/i, '');
}
function cleanGuiaNumGs(v) {
  const s = String(v || '').trim();
  if (!s) return '';
  return /^\d+$/.test(s) ? String(parseInt(s, 10)) : s;
}

function syncRcPd02(ss, d) {
  const sh = getOrCreateLotSheet(ss, d.lote_proveedor);
  const cps = Array.isArray(d.cps) ? d.cps : [];

  // Anchos de columna exactos para que luzca idéntico al formato oficial
  const colWidths = [95, 62, 165, 105, 115, 130, 72, 72, 85, 60, 76, 120];
  colWidths.forEach(function (w, i) { sh.setColumnWidth(i + 1, w); });

  // Encabezado oficial idéntico al registro físico/digital (Filas 1 a 3, fondo blanco)
  sh.setRowHeight(1, 24);
  sh.setRowHeight(2, 24);
  sh.setRowHeight(3, 24);
  sh.setRowHeight(4, 34);

  sh.getRange('A1:C1').merge().setValue('BENEFICIADORA')
    .setFontFamily('Times New Roman').setFontSize(11).setFontWeight('bold')
    .setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('A2:C2').merge().setFormula('=IMAGE("https://ingama-planta.vercel.app/logo.png", 1)')
    .setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('A3:C3').merge().setValue('INGAMA')
    .setFontFamily('Arial').setFontSize(12).setFontWeight('bold').setFontColor('#4B5563')
    .setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.setRowHeight(2, 34);
  sh.setRowHeight(3, 20);

  sh.getRange('D1:L1').merge().setValue('REGISTRO')
    .setFontFamily('Times New Roman').setFontSize(11).setFontWeight('bold')
    .setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('D2:K3').merge().setValue('RECEPCION CASTAÑA EN CASCARA')
    .setFontFamily('Times New Roman').setFontSize(12).setFontWeight('bold')
    .setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('L2:L3').merge().setValue('DIGITAL')
    .setBackground('#0EA5E9').setFontColor('#0F172A').setFontFamily('Arial').setFontSize(10).setFontWeight('bold')
    .setHorizontalAlignment('center').setVerticalAlignment('middle');

  sh.getRange('A1:K3').setBackground('#FFFFFF');
  sh.getRange('A1:C1').setFontColor('#000000');
  sh.getRange('D1:L1').setBackground('#FFFFFF').setFontColor('#000000');
  sh.getRange('D2:K3').setFontColor('#000000');
  sh.getRange('A1:L3').setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange('A1:C1').setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange('D1:L1').setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange('A2:C3').setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange('D2:L3').setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  // Fila 4: 12 columnas oficiales A..L (fondo blanco, texto negro en negrita)
  const hdrs = [
    'Fecha\nRecepcion', 'N° Guia', 'PROVEEDOR', 'LOTE\nProveedor', 'LOTE\nTRAZABILIDAD',
    'Municipio de\nProcedencia', 'CP-', 'N°\nSACOS', 'KILOS', 'P/Cja', 'CAJAS', 'CFO'
  ];
  sh.getRange(4, 1, 1, hdrs.length).setValues([hdrs])
    .setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Times New Roman').setFontSize(10)
    .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle').setWrap(true);

  cps.forEach(function (c, idx) {
    const rn = 5 + idx;
    sh.setRowHeight(rn, 21);
    sh.getRange(rn, 1).setNumberFormat('@');
    sh.getRange(rn, 2).setNumberFormat('@');
    sh.getRange(rn, 7).setNumberFormat('@');
    sh.getRange(rn, 1, 1, 12).setValues([[
      fmtFechaLatam(c.fecha),
      cleanGuiaNumGs(c.guia),
      c.proveedor || '',
      c.lote_proveedor || d.lote_proveedor || '',
      c.lote_trazabilidad || d.lote_trazabilidad || '',
      c.municipio || '',
      cleanCpNumGs(c.cp_numero),
      Number(c.sacos) || 0,
      Number(c.neto) || 0,
      Number(c.peso_caja) || 22.6,
      '=IF(J' + rn + '>0, I' + rn + '/J' + rn + ', 0)',
      c.cfo || ''
    ]]).setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Times New Roman').setFontSize(10)
      .setHorizontalAlignment('center').setVerticalAlignment('middle');
    sh.getRange(rn, 8).setNumberFormat('#,##0');
    sh.getRange(rn, 9, 1, 3).setNumberFormat('#,##0.00');
  });

  // Fila TOTAL (amarillo suave idéntico a la plantilla oficial, totales solo en H, I, K)
  const totRow = 5 + cps.length;
  const endR = Math.max(5, totRow - 1);
  sh.setRowHeight(totRow, 22);
  sh.getRange(totRow, 1, 1, 12).clearContent();
  sh.getRange(totRow, 8).setFormula('=SUM(H5:H' + endR + ')').setNumberFormat('#,##0');
  sh.getRange(totRow, 9).setFormula('=SUM(I5:I' + endR + ')').setNumberFormat('#,##0.00');
  sh.getRange(totRow, 11).setFormula('=SUM(K5:K' + endR + ')').setNumberFormat('#,##0.00');
  sh.getRange(totRow, 1, 1, 12)
    .setBackground('#FEF9C3').setFontColor('#000000').setFontFamily('Times New Roman').setFontSize(10)
    .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(4, 1, cps.length + 2, 12).setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  return sh.getName();
}

// =========================================================================
// 2) RC.PD.03 — PRE-LIMPIEZA Y CLASIFICADO (FORMATO OFICIAL 2026 · PESTAÑA POR LOTE)
// =========================================================================
function syncRcPd03(ss, d) {
  const sh = getOrCreateLotSheet(ss, d.lote_proveedor);
  const rows = Array.isArray(d.filas_lote) && d.filas_lote.length
    ? d.filas_lote.map(function (r) { return r.datos_payload || {}; })
    : [d];
  const last = rows[rows.length - 1] || d;
  const cantLote = Number(d.cantidad_kg_lote || last.cantidad_kg_lote) || 0;
  const caract = String(d.caracteristica || last.caracteristica || 'CON').toUpperCase();

  // Anchos de columna exactos (19 columnas A..S)
  const widths = [82, 56, 52, 62, 52, 62, 52, 62, 52, 62, 52, 62, 82, 74, 58, 72, 74, 82, 92];
  widths.forEach(function (w, i) { sh.setColumnWidth(i + 1, w); });

  // Encabezado oficial blanco con logo IG + INGAMA (Filas 1 a 3)
  sh.setRowHeight(1, 22); sh.setRowHeight(2, 34); sh.setRowHeight(3, 20);
  sh.getRange('A1:D1').merge().setValue('BENEFICIADORA')
    .setFontFamily('Arial').setFontSize(11).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('A2:D2').merge().setFormula('=IMAGE("https://ingama-planta.vercel.app/logo.png", 1)')
    .setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('A3:D3').merge().setValue('INGAMA')
    .setFontFamily('Arial').setFontSize(12).setFontWeight('bold').setFontColor('#4B5563')
    .setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('E1:N1').merge().setValue('REGISTRO')
    .setFontFamily('Arial').setFontSize(11).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('E2:N3').merge().setValue('PRE - LIMPIEZA Y CLASIFICADO')
    .setFontFamily('Arial').setFontSize(13).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('O1:S1').merge().setValue('RC.PD.03')
    .setFontFamily('Arial').setFontSize(11).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('O2:S2').merge().setValue('No. Revisión: 01')
    .setFontFamily('Arial').setFontSize(10).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('O3:S3').merge().setValue('Vigente a partir de 15-05-24')
    .setFontFamily('Arial').setFontSize(9).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange('A1:S3').setBackground('#FFFFFF');
  sh.getRange('A1:D1').setFontColor('#000000');
  sh.getRange('E1:S3').setFontColor('#000000');
  sh.getRange('A1:S3').setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange('A1:D1').setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange('A2:D3').setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange('E1:N1').setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange('E2:N3').setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange('O1:S3').setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  // Filas 5 a 9: Datos de control, firmas y lote (idéntico al 2026)
  sh.setRowHeight(5, 32); sh.setRowHeight(6, 20); sh.setRowHeight(7, 32); sh.setRowHeight(8, 22); sh.setRowHeight(9, 22);
  sh.getRange('A5:I5').merge().setValue('Responsable de Control: ' + (d.responsable_control || last.responsable_control || ''));
  sh.getRange('J5:M5').merge().setValue('Firma:');
  sh.getRange('N5:P5').merge().setValue('Lote Proveedor:').setFontWeight('bold');
  sh.getRange('Q5:S5').merge().setValue(d.lote_proveedor || '').setFontWeight('bold').setHorizontalAlignment('center');

  sh.getRange('N6:P6').merge().setValue('Lote Trazabilidad:').setFontWeight('bold');
  sh.getRange('Q6:S6').merge().setValue(d.lote_trazabilidad || last.lote_trazabilidad || '').setFontWeight('bold').setHorizontalAlignment('center');

  sh.getRange('A7:I7').merge().setValue('Responsable de Seguimiento: ' + (d.responsable_seguimiento || last.responsable_seguimiento || ''));
  sh.getRange('J7:M7').merge().setValue('Firma:');
  sh.getRange('N7:P7').merge().setValue('Cantidad Kg').setFontWeight('bold');
  sh.getRange('Q7:S7').merge().setValue(cantLote).setNumberFormat('#,##0.00').setFontWeight('bold').setHorizontalAlignment('center');

  sh.getRange('A8:M8').merge().setValue('Nombre Transportista: ' + (d.transportista || last.transportista || ''));
  sh.getRange('N8:S8').merge().setValue('Características').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('N9').setValue('ORG').setBackground('#548235').setFontColor('#000000').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('O9').setValue(caract === 'ORG').insertCheckboxes().setHorizontalAlignment('center');
  sh.getRange('P9').setValue('FT').setBackground('#C5E0B4').setFontColor('#000000').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('Q9').setValue(caract === 'FT').insertCheckboxes().setHorizontalAlignment('center');
  sh.getRange('R9').setValue('CON').setBackground('#FFE699').setFontColor('#000000').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('S9').setValue(caract !== 'ORG' && caract !== 'FT').insertCheckboxes().setHorizontalAlignment('center');
  sh.getRange('A5:S9').setFontFamily('Arial').setFontSize(9).setVerticalAlignment('middle');
  sh.getRange('A5:M7').setBorder(false, false, true, false, false, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange('N5:S9').setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  // Fila 10: Título de tabla (blanco con borde negro, igual a la imagen)
  sh.getRange('A10:S10').merge().setValue('PRE-LIMPIEZA Y CLASIFICADO')
    .setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial').setFontSize(11)
    .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');

  // Filas 11 y 12: Encabezados agrupados de 2 niveles (gris claro #EDEDED, negrita, bordes negros)
  sh.setRowHeight(11, 24); sh.setRowHeight(12, 26);
  sh.getRange('A11:A12').merge().setValue('FECHA');
  sh.getRange('B11:B12').merge().setValue('No.\nZaranda');
  sh.getRange('C11:D11').merge().setValue('LARGE');    sh.getRange('C12:D12').setValues([['Bolsas', 'Kg']]);
  sh.getRange('E11:F11').merge().setValue('MEDIUM');   sh.getRange('E12:F12').setValues([['Bolsas', 'Kg']]);
  sh.getRange('G11:H11').merge().setValue('MEZCLADA'); sh.getRange('G12:H12').setValues([['Bolsas', 'Kg']]);
  sh.getRange('I11:J11').merge().setValue('MIDGET');   sh.getRange('I12:J12').setValues([['Bolsas', 'Kg']]);
  sh.getRange('K11:L11').merge().setValue('TINNY');    sh.getRange('K12:L12').setValues([['Bolsas', 'Kg']]);
  sh.getRange('M11:M12').merge().setValue('OTROS\n(Ombligos -\nTierra-Cocos)');
  sh.getRange('N11:N12').merge().setValue('Perdida\nPor\nHumedad');
  sh.getRange('O11:O12').merge().setValue('BOLSAS');
  sh.getRange('P11:P12').merge().setValue('KILOS');
  sh.getRange('Q11:Q12').merge().setValue('Producción\nAcumulada\nMPHC Bolsas');
  sh.getRange('R11:R12').merge().setValue('Producción\nAcumulada\nMPHC Kg');
  sh.getRange('S11:S12').merge().setValue('Saldo MPH -\nSin\nClasificar');
  sh.getRange('A11:S12').setBackground('#EDEDED').setFontColor('#000000').setFontFamily('Arial')
    .setFontSize(9).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle').setWrap(true);

  // Filas de datos desde Fila 13 (cada día guardado se añade en la siguiente fila automáticamente)
  const startRow = 13;
  rows.forEach(function (r, idx) {
    const rn = startRow + idx;
    sh.setRowHeight(rn, 21);
    sh.getRange(rn, 1).setNumberFormat('@');
    sh.getRange(rn, 1, 1, 14).setValues([[
      fmtFechaLatam(r.fecha), Number(r.zaranda) || 2,
      Number(r.bLarge) || 0, '=C' + rn + '*60',
      Number(r.bMed) || 0,   '=E' + rn + '*60',
      Number(r.bMez) || 0,   '=G' + rn + '*60',
      Number(r.bMid) || 0,   '=I' + rn + '*60',
      Number(r.bTin) || 0,   '=K' + rn + '*60',
      Number(r.otrosKg) || 0, Number(r.humedadKg) || 0
    ]]);
    sh.getRange(rn, 15).setFormula('=C' + rn + '+E' + rn + '+G' + rn + '+I' + rn + '+K' + rn);
    sh.getRange(rn, 16).setFormula('=D' + rn + '+F' + rn + '+H' + rn + '+J' + rn + '+L' + rn);
    sh.getRange(rn, 17).setFormula(idx === 0 ? '=O' + rn : '=Q' + (rn - 1) + '+O' + rn);
    sh.getRange(rn, 18).setFormula(idx === 0 ? '=P' + rn : '=R' + (rn - 1) + '+P' + rn);
    sh.getRange(rn, 19).setFormula('=IF($Q$7>0, $Q$7-R' + rn + ', 0)');
    sh.getRange(rn, 1, 1, 19).setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial')
      .setFontSize(9).setHorizontalAlignment('center').setVerticalAlignment('middle');
    sh.getRange(rn, 4).setNumberFormat('#,##0');
    sh.getRange(rn, 6).setNumberFormat('#,##0');
    sh.getRange(rn, 8).setNumberFormat('#,##0');
    sh.getRange(rn, 10).setNumberFormat('#,##0');
    sh.getRange(rn, 12).setNumberFormat('#,##0');
    sh.getRange(rn, 16).setNumberFormat('#,##0.00');
    sh.getRange(rn, 18, 1, 2).setNumberFormat('#,##0.00');
  });

  // Fila TOTAL (fondo blanco en negrita, igual a la imagen)
  const totRow = startRow + rows.length;
  const endR = Math.max(startRow, totRow - 1);
  sh.setRowHeight(totRow, 22);
  sh.getRange(totRow, 1, 1, 2).clearContent();
  for (var c = 3; c <= 16; c++) {
    var colLet = columnToLetter(c);
    sh.getRange(totRow, c).setFormula('=SUM(' + colLet + startRow + ':' + colLet + endR + ')');
  }
  sh.getRange(totRow, 16).setNumberFormat('#,##0.00');
  sh.getRange(totRow, 19).setFormula('=S' + endR + '-M' + totRow + '-N' + totRow).setNumberFormat('#,##0.00');
  sh.getRange(totRow, 1, 1, 19).setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial')
    .setFontSize(9).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(10, 1, rows.length + 4, 19).setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  // Bloque oficial: CONDICIONES DE TRANSPORTE con checkboxes reales SI [✓] NO [ ] (idéntico a la imagen)
  const ct = last.condiciones_transporte || d.condiciones_transporte || {};
  const trRow = totRow + 2;
  sh.setRowHeight(trRow, 20);
  sh.setRowHeight(trRow + 1, 26);
  sh.setRowHeight(trRow + 2, 22);
  sh.setRowHeight(trRow + 3, 24);

  sh.getRange(trRow, 1, 1, 16).merge().setValue('CONDICIONES DE TRANSPORTE')
    .setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial').setFontSize(9)
    .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(trRow, 17, 2, 3).merge().setValue('Observaciones')
    .setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial').setFontSize(9)
    .setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(trRow + 2, 17, 2, 3).merge().setValue(ct.observaciones || '')
    .setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial').setFontSize(9)
    .setVerticalAlignment('top').setWrap(true);

  sh.getRange(trRow + 1, 1, 1, 4).merge().setValue('¿Transporte libre de Peligros Físicos?').setWrap(true).setHorizontalAlignment('center');
  sh.getRange(trRow + 1, 5, 1, 4).merge().setValue('¿Transporte libre de Peligros Químicos?').setWrap(true).setHorizontalAlignment('center');
  sh.getRange(trRow + 1, 9, 1, 4).merge().setValue('¿Transporte libre de Peligros Biológicos?').setWrap(true).setHorizontalAlignment('center');
  sh.getRange(trRow + 1, 13, 1, 4).merge().setValue('¿Estado de Transporte?').setWrap(true).setHorizontalAlignment('center');

  const chkVals = [ct.fisicos !== false, ct.quimicos !== false, ct.biologicos !== false, ct.estado_transporte !== false];
  chkVals.forEach(function (v, idx) {
    const colStart = 1 + idx * 4;
    sh.getRange(trRow + 2, colStart).setValue('SI').setHorizontalAlignment('center');
    sh.getRange(trRow + 2, colStart + 1).setValue(v).insertCheckboxes().setHorizontalAlignment('center');
    sh.getRange(trRow + 2, colStart + 2).setValue('NO').setHorizontalAlignment('center');
    sh.getRange(trRow + 2, colStart + 3).setValue(!v).insertCheckboxes().setHorizontalAlignment('center');
  });

  const apto = ct.camion_apto !== false;
  sh.getRange(trRow + 3, 1, 1, 8).merge().setValue('EL CAMIÓN ES APTO PARA TRANSPORTE DE ALIMENTOS:').setFontWeight('bold').setVerticalAlignment('middle');
  sh.getRange(trRow + 3, 9).setValue('SI').setHorizontalAlignment('center');
  sh.getRange(trRow + 3, 10).setValue(apto).insertCheckboxes().setHorizontalAlignment('center');
  sh.getRange(trRow + 3, 11, 1, 2).merge().setValue('NO').setHorizontalAlignment('center');
  sh.getRange(trRow + 3, 13).setValue(!apto).insertCheckboxes().setHorizontalAlignment('center');
  sh.getRange(trRow + 3, 14, 1, 3).merge().setValue('');
  sh.getRange(trRow + 3, 1, 1, 16).setBackground('#EDEDED');

  sh.getRange(trRow, 1, 4, 19).setFontFamily('Arial').setFontSize(9)
    .setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  // Firmas en J5 (Control) y J7 (Seguimiento)
  putSignatureImage(sh, last.firma_control || d.firma_control, 11, 5, 115, 30);
  putSignatureImage(sh, last.firma_seguimiento || d.firma_seguimiento, 11, 7, 115, 30);
  return sh.getName();
}

// Helper compartido: Encabezado oficial INGAMA (BENEFICIADORA + IG + INGAMA | REGISTRO + Título | Código/Rev/Vigencia)
function applyOfficialHeader(sh, totalCols, titleText, codeText, revText, vigText) {
  ensureSheetCols(sh, totalCols);
  sh.setRowHeight(1, 22);
  sh.setRowHeight(2, 34);
  sh.setRowHeight(3, 20);
  var logoCols = Math.min(4, Math.max(3, Math.floor(totalCols * 0.2)));
  var codeCols = Math.min(5, Math.max(3, Math.floor(totalCols * 0.22)));
  var midStart = logoCols + 1;
  var midCols = totalCols - logoCols - codeCols;
  var codeStart = midStart + midCols;

  sh.getRange(1, 1, 1, logoCols).merge().setValue('BENEFICIADORA')
    .setFontFamily('Arial').setFontSize(11).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(2, 1, 1, logoCols).merge().setFormula('=IMAGE("https://ingama-planta.vercel.app/logo.png", 1)')
    .setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(3, 1, 1, logoCols).merge().setValue('INGAMA')
    .setFontFamily('Arial').setFontSize(12).setFontWeight('bold').setFontColor('#4B5563')
    .setHorizontalAlignment('center').setVerticalAlignment('middle');

  sh.getRange(1, midStart, 1, midCols).merge().setValue('REGISTRO')
    .setFontFamily('Arial').setFontSize(11).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(2, midStart, 2, midCols).merge().setValue(titleText)
    .setFontFamily('Arial').setFontSize(12).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');

  sh.getRange(1, codeStart, 1, codeCols).merge().setValue(codeText)
    .setFontFamily('Arial').setFontSize(11).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(2, codeStart, 1, codeCols).merge().setValue(revText || 'No. Revisión: 01')
    .setFontFamily('Arial').setFontSize(10).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(3, codeStart, 1, codeCols).merge().setValue(vigText || 'Vigente a partir de 15-05-24')
    .setFontFamily('Arial').setFontSize(9).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');

  sh.getRange(1, 1, 3, totalCols).setBackground('#FFFFFF');
  sh.getRange(1, 1, 1, logoCols).setFontColor('#000000');
  sh.getRange(1, midStart, 3, midCols + codeCols).setFontColor('#000000');
  sh.getRange(1, 1, 1, logoCols).setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange(2, 1, 2, logoCols).setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange(1, midStart, 1, midCols).setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange(2, midStart, 2, midCols).setBorder(true, true, true, true, false, false, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  sh.getRange(1, codeStart, 3, codeCols).setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);
}

// =========================================================================
// 2B) RC.PD.04 — PRE-LIMPIEZA DIGITAL AUTOMÁTICO (SALDOS RC.PD.03 − RC.PD.05)
// =========================================================================
function syncRcPd04(ss, d) {
  const sh = getOrCreateLotSheet(ss, d.lote_proveedor);
  const dias03 = Array.isArray(d.dias_03) ? d.dias_03 : [];
  const cils05 = Array.isArray(d.cilindros_05) ? d.cilindros_05 : [];
  const maxLen = Math.max(dias03.length, cils05.length, 1);
  const cantLote = Number(d.cantidad_kg_lote) || 0;

  applyOfficialHeader(sh, 17, 'PRE-LIMPIEZA Y CLASIFICADO DIGITAL — SALDOS POR CALIBRE', 'RC.PD.04', 'No. Revisión: 01', 'Vigente a partir del 15-05-24');

  sh.setRowHeight(5, 22);
  sh.getRange('A5:E5').merge().setValue('Lote Proveedor: ' + (d.lote_proveedor || '')).setFontWeight('bold');
  sh.getRange('F5:K5').merge().setValue('Lote Trazabilidad: ' + (d.lote_trazabilidad || '')).setFontWeight('bold');
  sh.getRange('L5:Q5').merge().setValue('Cantidad M.P.H. Lote: ' + cantLote.toFixed(2) + ' kg').setFontWeight('bold').setHorizontalAlignment('right');
  sh.getRange('A5:Q5').setFontFamily('Arial').setFontSize(9).setBackground('#FFFFFF').setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  sh.setRowHeight(6, 22); sh.setRowHeight(7, 24);
  sh.getRange('A6:F6').merge().setValue('ALMENDRA CLASIFICADA RC.PD.03 [Kg]');
  sh.getRange('G6:L6').merge().setValue('INGRESO A CILINDROS RC.PD.05 [Kg]');
  sh.getRange('M6:Q6').merge().setValue('SALDO DISPONIBLE MPHC [Kg]');
  sh.getRange('A7:Q7').setValues([[
    'Fecha 03', 'LARGE', 'MEDIUM', 'MEZCLADA', 'MIDGET', 'TINY',
    'Fecha 05', 'LARGE', 'MEDIUM', 'MEZCLADA', 'MIDGET', 'TINY',
    'LARGE', 'MEDIUM', 'MEZCLADA', 'MIDGET', 'TINY'
  ]]);
  sh.getRange('A6:Q7').setBackground('#EDEDED').setFontColor('#000000').setFontFamily('Arial').setFontSize(9)
    .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle').setWrap(true);

  const startR = 8;
  for (var i = 0; i < maxLen; i++) {
    var rn = startR + i;
    var r3 = dias03[i] || {};
    var c5 = cils05[i] || {};
    sh.setRowHeight(rn, 21);
    sh.getRange(rn, 1).setNumberFormat('@');
    sh.getRange(rn, 7).setNumberFormat('@');
    sh.getRange(rn, 1, 1, 12).setValues([[
      r3.fecha ? fmtFechaLatam(r3.fecha) : '',
      Number(r3.kLarge) || 0, Number(r3.kMed) || 0, Number(r3.kMez) || 0, Number(r3.kMid) || 0, Number(r3.kTin) || 0,
      c5.fecha ? fmtFechaLatam(c5.fecha) : '',
      Number(c5.large) || 0, Number(c5.medium) || 0, Number(c5.mezclada) || 0, Number(c5.midget) || 0, Number(c5.tiny) || 0
    ]]);
    var cols03 = ['B', 'C', 'D', 'E', 'F'];
    var cols05 = ['H', 'I', 'J', 'K', 'L'];
    var colsSd = ['M', 'N', 'O', 'P', 'Q'];
    for (var k = 0; k < 5; k++) {
      var fStr = (i === 0)
        ? ('=' + cols03[k] + rn + '-' + cols05[k] + rn)
        : ('=' + colsSd[k] + (rn - 1) + '+' + cols03[k] + rn + '-' + cols05[k] + rn);
      sh.getRange(rn, 13 + k).setFormula(fStr);
    }
    sh.getRange(rn, 1, 1, 17).setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial')
      .setFontSize(9).setHorizontalAlignment('center').setVerticalAlignment('middle');
    sh.getRange(rn, 2, 1, 5).setNumberFormat('#,##0');
    sh.getRange(rn, 8, 1, 10).setNumberFormat('#,##0');
  }

  var totR = startR + maxLen;
  var endR = totR - 1;
  sh.setRowHeight(totR, 22);
  sh.getRange(totR, 1).setValue('TOTAL 03');
  sh.getRange(totR, 7).setValue('TOTAL 05');
  [2, 3, 4, 5, 6, 8, 9, 10, 11, 12].forEach(function (ci) {
    var L = columnToLetter(ci);
    sh.getRange(totR, ci).setFormula('=SUM(' + L + startR + ':' + L + endR + ')').setNumberFormat('#,##0');
  });
  sh.getRange(totR, 13).setFormula('=B' + totR + '-H' + totR).setNumberFormat('#,##0');
  sh.getRange(totR, 14).setFormula('=C' + totR + '-I' + totR).setNumberFormat('#,##0');
  sh.getRange(totR, 15).setFormula('=D' + totR + '-J' + totR).setNumberFormat('#,##0');
  sh.getRange(totR, 16).setFormula('=E' + totR + '-K' + totR).setNumberFormat('#,##0');
  sh.getRange(totR, 17).setFormula('=F' + totR + '-L' + totR).setNumberFormat('#,##0');
  sh.getRange(totR, 1, 1, 17).setBackground('#FEF9C3').setFontColor('#000000').setFontFamily('Arial')
    .setFontSize(9).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(6, 1, maxLen + 3, 17).setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);
  return sh.getName();
}

// =========================================================================
// 3) RC.PD.05 — CONTROL DE INGRESO DE ALMENDRA A CILINDROS (DISEÑO EXACTO OFICIAL)
// =========================================================================
function syncRcPd05(ss, d) {
  const sh = getOrCreateLotSheet(ss, d.lote_proveedor);
  const rows = Array.isArray(d.filas_lote) && d.filas_lote.length
    ? d.filas_lote.map(function (r) { return r.datos_payload || {}; })
    : [d];
  const last = rows[rows.length - 1] || d;

  // Anchos proporcionados para 28 columnas A..AB
  const w05 = [42, 40, 74, 74, 48, 56, 44, 44, 56, 44, 44, 56, 44, 44, 56, 44, 44, 56, 44, 44, 64, 66, 56, 58, 58, 66, 58, 48];
  w05.forEach(function (w, i) { sh.setColumnWidth(i + 1, w); });

  applyOfficialHeader(sh, 28, 'CONTROL DE INGRESO DE ALMENDRA A CILINDROS', 'RC.PD.05', 'No. Revisión: 01', 'Vigente a partir del: 15-05-2024');

  // Filas 4 y 5: Responsables + Firmas + Lote Proveedor (arriba) y Lote Trazabilidad (abajo) a la derecha de las firmas
  sh.setRowHeight(4, 28); sh.setRowHeight(5, 28);
  sh.getRange('A4:K4').merge().setValue('Responsable de Control: ' + (d.responsable_control || last.responsable_control || ''));
  sh.getRange('L4:U4').merge().setValue('FIRMA:');
  sh.getRange('V4:X4').merge().setValue('Lote Proveedor:').setFontWeight('bold');
  sh.getRange('Y4:AB4').merge().setValue(d.lote_proveedor || '').setFontWeight('bold').setFontColor('#1D4ED8').setHorizontalAlignment('center');

  sh.getRange('A5:K5').merge().setValue('Responsable de Seguimiento: ' + (d.responsable_seguimiento || last.responsable_seguimiento || ''));
  sh.getRange('L5:U5').merge().setValue('FIRMA:');
  sh.getRange('V5:X5').merge().setValue('Lote Trazabilidad:').setFontWeight('bold');
  sh.getRange('Y5:AB5').merge().setValue(d.lote_trazabilidad || '').setFontWeight('bold').setFontColor('#1D4ED8').setHorizontalAlignment('center');

  sh.getRange('A4:AB5').setFontFamily('Arial').setFontSize(9).setBackground('#FFFFFF').setVerticalAlignment('middle')
    .setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  // Encabezados agrupados de 3 niveles (Filas 6, 7, 8) con los colores oficiales exactos
  sh.setRowHeight(6, 22); sh.setRowHeight(7, 26); sh.setRowHeight(8, 28);
  sh.getRange('A6:A8').merge().setValue('Proc.');
  sh.getRange('B6:B8').merge().setValue('Cil.\nUtilizados');
  sh.getRange('C6:C8').merge().setValue('Fecha\nIngreso de\nCilindro');
  sh.getRange('D6:D8').merge().setValue('Fecha y Hora\nsalida de\nCilindro');
  sh.getRange('E6:E8').merge().setValue('P°\nCALDERO');
  sh.getRange('A6:E8').setBackground('#EDEDED');

  sh.getRange('F6:U6').merge().setValue('INGRESO Kg');
  sh.getRange('F7:H7').merge().setValue('LARGE');
  sh.getRange('I7:K7').merge().setValue('MEDIUM');
  sh.getRange('L7:N7').merge().setValue('MEZCLADA');
  sh.getRange('O7:Q7').merge().setValue('MIDGET');
  sh.getRange('R7:T7').merge().setValue('TINY');
  sh.getRange('U7:U8').merge().setValue('TOTAL');
  sh.getRange('F8:T8').setValues([[
    'Peso', '% H\nIngreso', '% H\nSalida',
    'Peso', '% H\nIngreso', '% H\nSalida',
    'Peso', '% H\nIngreso', '% H\nSalida',
    'Peso', '% H\nIngreso', '% H\nSalida',
    'Peso', '% H\nIngreso', '% H\nSalida'
  ]]);
  sh.getRange('F6:U8').setBackground('#FFF2CC');

  sh.getRange('V6:Z6').merge().setValue('SALIDA DE CILINDRO');
  sh.getRange('V7').setValue('LAR -\nMED -\nMID - TINY'); sh.getRange('V8').setValue('Peso');
  sh.getRange('W7').setValue('ALMENDRA\nNEGRA'); sh.getRange('W8').setValue('Kg');
  sh.getRange('X7').setValue('OTRAS\nIMPUREZAS\n- Ombligos'); sh.getRange('X8').setValue('Kg');
  sh.getRange('Y7').setValue('Humedad'); sh.getRange('Y8').setValue('Kg');
  sh.getRange('Z7:Z8').merge().setValue('TOTAL');
  sh.getRange('V6:Z8').setBackground('#E2EFDA');

  sh.getRange('AA6:AB6').merge().setValue('MERMA Kg');
  sh.getRange('AA7:AB7').merge().setValue('MERMA');
  sh.getRange('AA8:AB8').setValues([['Kg', '%']]);
  sh.getRange('AA6:AB8').setBackground('#DDEBF7');

  sh.getRange('A6:AB8').setFontColor('#000000').setFontFamily('Arial').setFontSize(8.5)
    .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle').setWrap(true);

  const cals = ['large', 'medium', 'mezclada', 'midget', 'tiny'];
  const bandColors = ['#FCE4D6', '#FFFFFF', '#E8F1FA', '#F2F2F2'];
  let curRow = 9;
  rows.forEach(function (r, idx) {
    const cils = r.cilindros || {};
    const m = r.metricas || {};
    const bg = bandColors[idx % bandColors.length];
    const rStart = curRow;
    for (var c = 1; c <= 3; c++) {
      var co = cils[c] || {};
      var line = [
        c === 1 ? (r.proceso_numero || (idx + 1)) : '',
        c,
        fmtFechaLatam(r.fecha_ingreso),
        fmtFechaLatam(r.fecha_salida),
        r.presion_caldero || '8-9'
      ];
      cals.forEach(function (k) {
        var cell = co[k] || {};
        var p = Number(cell.peso) || 0;
        line.push(p > 0 ? p : '', cell.h_in !== '' && cell.h_in != null ? (String(cell.h_in).indexOf('%') >= 0 ? cell.h_in : cell.h_in + '%') : '', cell.h_out !== '' && cell.h_out != null ? (String(cell.h_out).indexOf('%') >= 0 ? cell.h_out : cell.h_out + '%') : '');
      });
      sh.setRowHeight(curRow, 20);
      sh.getRange(curRow, 3, 1, 2).setNumberFormat('@');
      sh.getRange(curRow, 1, 1, 20).setValues([line]);
      sh.getRange(curRow, 21).setFormula('=N(F' + curRow + ')+N(I' + curRow + ')+N(L' + curRow + ')+N(O' + curRow + ')+N(R' + curRow + ')').setNumberFormat('#,##0');
      [6, 9, 12, 15, 18].forEach(function (ci) { sh.getRange(curRow, ci).setNumberFormat('#,##0'); });
      curRow++;
    }
    // Combinar verticalmente las 3 filas en SALIDA DE CILINDRO y MERMA (igual a tu imagen!)
    sh.getRange(rStart, 1, 3, 1).merge();
    sh.getRange(rStart, 22, 3, 1).merge().setValue(Number(m.pesoBueno) || 0).setNumberFormat('#,##0.0');
    sh.getRange(rStart, 23, 3, 1).merge().setValue(Number(m.negra) || 0).setNumberFormat('#,##0.0');
    sh.getRange(rStart, 24, 3, 1).merge().setValue(Number(m.impurezas) || 0).setNumberFormat('#,##0.0');
    sh.getRange(rStart, 25, 3, 1).merge().setValue(Number(m.humedadKg) || 0).setNumberFormat('#,##0.0');
    sh.getRange(rStart, 26, 3, 1).merge().setFormula('=SUM(V' + rStart + ':Y' + rStart + ')').setNumberFormat('#,##0.0');
    sh.getRange(rStart, 27, 3, 1).merge().setFormula('=SUM(W' + rStart + ':Y' + rStart + ')').setNumberFormat('#,##0.0');
    sh.getRange(rStart, 28, 3, 1).merge().setFormula('=IF(SUM(U' + rStart + ':U' + (rStart + 2) + ')>0, AA' + rStart + '*100/SUM(U' + rStart + ':U' + (rStart + 2) + '), 0)').setNumberFormat('0.0');
    sh.getRange(rStart, 1, 3, 28).setBackground(bg).setFontColor('#000000').setFontFamily('Arial')
      .setFontSize(9).setHorizontalAlignment('center').setVerticalAlignment('middle');
  });

  const endR = Math.max(9, curRow - 1);
  sh.setRowHeight(curRow, 22);
  sh.getRange(curRow, 1, 1, 5).merge().setValue('TOTAL');
  [6, 9, 12, 15, 18, 21].forEach(function (colIdx) {
    var L = columnToLetter(colIdx);
    sh.getRange(curRow, colIdx).setFormula('=SUM(' + L + '9:' + L + endR + ')').setNumberFormat('#,##0');
  });
  [22, 23, 24, 25, 26, 27].forEach(function (colIdx) {
    var L = columnToLetter(colIdx);
    sh.getRange(curRow, colIdx).setFormula('=SUM(' + L + '9:' + L + endR + ')').setNumberFormat('#,##0.0');
  });
  sh.getRange(curRow, 28).setFormula('=IF(U' + curRow + '>0, AA' + curRow + '*100/U' + curRow + ', 0)').setNumberFormat('0.0');
  sh.getRange(curRow, 1, 1, 28).setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial')
    .setFontSize(9).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(6, 1, (curRow - 5), 28).setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  putSignatureImage(sh, last.firma_control || d.firma_control, 14, 4, 115, 26);
  putSignatureImage(sh, last.firma_seguimiento || d.firma_seguimiento, 14, 5, 115, 26);
  return sh.getName();
}

// =========================================================================
// 3B) RC.PD.06 — SALIDA DE CILINDROS - INGRESO A DEPOSITOS DE MPS (23 COLS A..W)
// =========================================================================
function syncRcPd06(ss, d) {
  const sh = getOrCreateLotSheet(ss, d.lote_proveedor);
  const rows = Array.isArray(d.filas_lote) && d.filas_lote.length
    ? d.filas_lote.map(function (r) { return r.datos_payload || {}; })
    : [d];
  const last = rows[rows.length - 1] || d;
  const caract = String(d.caracteristica || last.caracteristica || 'CON').toUpperCase();

  // 23 columnas A..W: A=Concepto, B..S=D-01..D-09 (Kg,%H), T=D-Po, U=D-TO, V=Merma Humedad, W=TOTAL
  const w06 = [110, 52, 38, 52, 38, 52, 38, 52, 38, 44, 34, 44, 34, 44, 34, 44, 34, 44, 34, 54, 54, 72, 64];
  w06.forEach(function (w, i) { sh.setColumnWidth(i + 1, w); });

  applyOfficialHeader(sh, 23, 'SALIDA DE CILINDROS - INGRESO A DEPOSITOS DE MPS', 'RC.PD.06', 'No. Revisión: 01', 'Vigente a partir del: 15-05-2024');

  sh.setRowHeight(4, 26); sh.setRowHeight(5, 26);
  sh.getRange('A4:N4').merge().setValue('Responsable de Control: ' + (d.responsable_control || last.responsable_control || ''));
  sh.getRange('O4:W4').merge().setValue('Firma:');
  sh.getRange('A5:N5').merge().setValue('Responsable de Seguimiento: ' + (d.responsable_seguimiento || last.responsable_seguimiento || ''));
  sh.getRange('O5:W5').merge().setValue('Firma:');
  sh.getRange('A4:W5').setFontFamily('Arial').setFontSize(9).setBackground('#FFFFFF').setVerticalAlignment('middle')
    .setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  var depColMap = { 'D-01': 2, 'D-02': 4, 'D-03': 6, 'D-04': 8, 'D-05': 10, 'D-06': 12, 'D-07': 14, 'D-08': 16, 'D-09': 18 };
  var curR = 7;
  var totalRowNums = [];

  rows.forEach(function (r) {
    // Barra de lote + fecha salida + checkboxes ORG/FT/CON + hora salida (igual a tu imagen!)
    sh.setRowHeight(curR, 22);
    sh.getRange(curR, 1, 1, 3).merge().setValue('No. Lote trazabilidad').setFontWeight('bold');
    sh.getRange(curR, 4, 1, 2).merge().setValue(d.lote_trazabilidad || '').setFontColor('#1D4ED8').setFontWeight('bold').setHorizontalAlignment('center');
    sh.getRange(curR, 6, 1, 3).merge().setValue('No. Lote Proveedor').setFontWeight('bold');
    sh.getRange(curR, 9, 1, 2).merge().setValue(d.lote_proveedor || '').setFontColor('#1D4ED8').setFontWeight('bold').setHorizontalAlignment('center');
    sh.getRange(curR, 11, 1, 2).merge().setValue('FECHA SALIDA:').setFontWeight('bold');
    sh.getRange(curR, 13, 1, 2).merge().setValue(fmtFechaLatam(r.fecha_salida)).setNumberFormat('@').setFontWeight('bold').setHorizontalAlignment('center');
    sh.getRange(curR, 15).setValue('ORG').setBackground('#C5E0B4').setFontWeight('bold').setHorizontalAlignment('center');
    sh.getRange(curR, 16).setValue(caract === 'ORG').insertCheckboxes().setHorizontalAlignment('center');
    sh.getRange(curR, 17).setValue('FT').setBackground('#E2EFDA').setFontWeight('bold').setHorizontalAlignment('center');
    sh.getRange(curR, 18).setValue(caract === 'FT').insertCheckboxes().setHorizontalAlignment('center');
    sh.getRange(curR, 19).setValue('CON.').setBackground('#FCE4D6').setFontWeight('bold').setHorizontalAlignment('center');
    sh.getRange(curR, 20).setValue(caract !== 'ORG' && caract !== 'FT').insertCheckboxes().setHorizontalAlignment('center');
    sh.getRange(curR, 21, 1, 3).merge().setValue('HORA SALIDA: ' + (r.hora_salida || '')).setFontWeight('bold');
    sh.getRange(curR, 1, 1, 23).setFontFamily('Arial').setFontSize(8.5).setVerticalAlignment('middle')
      .setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);
    curR++;

    // Encabezado de depósitos (2 filas en verde suave #E2EFDA)
    var hRow = curR;
    sh.setRowHeight(hRow, 22); sh.setRowHeight(hRow + 1, 22);
    sh.getRange(hRow, 1).setValue('FECHA INGRESO:');
    sh.getRange(hRow + 1, 1).setValue(fmtFechaLatam(r.fecha_ingreso)).setNumberFormat('@');
    for (var dIdx = 1; dIdx <= 9; dIdx++) {
      var dc = 2 + (dIdx - 1) * 2;
      sh.getRange(hRow, dc, 1, 2).merge().setValue('D - 0' + dIdx);
      sh.getRange(hRow + 1, dc, 1, 2).setValues([['Kg', '% H']]);
    }
    sh.getRange(hRow, 20).setValue('D - Po.'); sh.getRange(hRow + 1, 20).setValue('Kg');
    sh.getRange(hRow, 21).setValue('D - TO'); sh.getRange(hRow + 1, 21).setValue('Kg');
    sh.getRange(hRow, 22, 2, 1).merge().setValue('Merma\nHumedad\nKgs.');
    sh.getRange(hRow, 23, 2, 1).merge().setValue('TOTAL');
    sh.getRange(hRow, 1, 2, 23).setBackground('#E2EFDA').setFontColor('#000000').setFontFamily('Arial').setFontSize(8.5)
      .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle').setWrap(true);
    curR += 2;

    var blockStart = curR;
    var items = [
      { name: 'LARGE', obj: r.large || {}, defDep: 'D-01' },
      { name: 'MEDIUM', obj: r.medium || {}, defDep: 'D-02' },
      { name: 'MIDGET', obj: r.midget || {}, defDep: 'D-03' },
      { name: 'TINY', obj: r.tiny || {}, defDep: 'D-04' },
    ];
    items.forEach(function (it) {
      sh.setRowHeight(curR, 20);
      var rowArr = new Array(23).fill('');
      rowArr[0] = it.name;
      var depKey = String(it.obj.dep || it.defDep).trim();
      var col1 = depColMap[depKey] || depColMap[it.defDep];
      var kgVal = Number(it.obj.kg) || 0;
      if (kgVal > 0) {
        rowArr[col1 - 1] = kgVal;
        rowArr[col1] = (it.obj.h != null && it.obj.h !== '' ? it.obj.h + '%' : '');
      }
      sh.getRange(curR, 1, 1, 23).setValues([rowArr]).setBackground('#FFFFFF').setFontFamily('Arial').setFontSize(9).setHorizontalAlignment('center');
      sh.getRange(curR, 1).setBackground('#E2EFDA').setFontWeight('bold').setHorizontalAlignment('left');
      sh.getRange(curR, 23).setFormula('=SUM(B' + curR + ',D' + curR + ',F' + curR + ',H' + curR + ',J' + curR + ',L' + curR + ',N' + curR + ',P' + curR + ',R' + curR + ')').setNumberFormat('#,##0');
      if (kgVal > 0) sh.getRange(curR, col1).setNumberFormat('#,##0');
      curR++;
    });

    // Filas de mermas: Podrida (col 20), Tierra/Ombligos (col 21), Tierra/cilindro (col 21), Merma Humedad (col 22)
    var mermas = [
      { name: 'Podrida', col: 20, val: Number(r.podrida) || 0 },
      { name: 'Tierra/Ombligos', col: 21, val: Number(r.tierraOmbl) || 0 },
      { name: 'Tierra/cilindro', col: 21, val: Number(r.tierraCil) || 0 },
      { name: 'Merma Humedad', col: 22, val: Number(r.mermaHum) || 0 },
    ];
    mermas.forEach(function (mm) {
      sh.setRowHeight(curR, 20);
      sh.getRange(curR, 1).setValue(mm.name).setBackground('#E2EFDA').setFontWeight('bold').setFontFamily('Arial').setFontSize(9);
      if (mm.val > 0) sh.getRange(curR, mm.col).setValue(mm.val).setNumberFormat('#,##0.0').setHorizontalAlignment('center');
      sh.getRange(curR, 23).setFormula('=' + columnToLetter(mm.col) + curR).setNumberFormat('#,##0').setHorizontalAlignment('center');
      sh.getRange(curR, 2, 1, 22).setFontFamily('Arial').setFontSize(9).setHorizontalAlignment('center');
      curR++;
    });

    // Fila TOTAL en verde suave #E2EFDA
    var blockEnd = curR - 1;
    sh.setRowHeight(curR, 22);
    sh.getRange(curR, 1).setValue('TOTAL').setHorizontalAlignment('left');
    [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 21, 22, 23].forEach(function (ci) {
      var L = columnToLetter(ci);
      sh.getRange(curR, ci).setFormula('=SUM(' + L + blockStart + ':' + L + blockEnd + ')').setNumberFormat('#,##0');
    });
    sh.getRange(curR, 1, 1, 23).setBackground('#E2EFDA').setFontColor('#000000').setFontFamily('Arial').setFontSize(9)
      .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
    sh.getRange(hRow, 1, (curR - hRow + 1), 23).setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);
    totalRowNums.push(curR);
    curR += 2;
  });

  // Fila TOTAL ACUMULADO DEL LOTE (justo debajo del último TOTAL, igual a la plantilla oficial)
  if (totalRowNums.length > 0) {
    var lotTotR = totalRowNums[totalRowNums.length - 1] + 1;
    sh.setRowHeight(lotTotR, 24);
    sh.getRange(lotTotR, 1).setValue('TOTAL LOTE').setHorizontalAlignment('left');
    [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 21, 22, 23].forEach(function (ci) {
      var L = columnToLetter(ci);
      var expr = totalRowNums.map(function (rn) { return L + rn; }).join('+');
      sh.getRange(lotTotR, ci).setFormula('=' + expr).setNumberFormat('#,##0');
    });
    sh.getRange(lotTotR, 1, 1, 23).setBackground('#E2EFDA').setFontColor('#000000').setFontFamily('Arial').setFontSize(9.5)
      .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle')
      .setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

    // Total Bueno (MPS) acumulado del lote debajo de la columna TOTAL
    var buenoR = lotTotR + 1;
    sh.setRowHeight(buenoR, 21);
    sh.getRange(buenoR, 20, 1, 3).merge().setValue('TOTAL BUENO (MPS):')
      .setFontFamily('Arial').setFontSize(8.5).setFontWeight('bold').setFontColor('#1E3A8A').setHorizontalAlignment('right').setVerticalAlignment('middle');
    sh.getRange(buenoR, 23).setFormula('=SUM(B' + lotTotR + ',D' + lotTotR + ',F' + lotTotR + ',H' + lotTotR + ',J' + lotTotR + ',L' + lotTotR + ',N' + lotTotR + ',P' + lotTotR + ',R' + lotTotR + ')')
      .setNumberFormat('#,##0').setFontFamily('Arial').setFontSize(9.5).setFontWeight('bold').setFontColor('#1E3A8A')
      .setHorizontalAlignment('center').setVerticalAlignment('middle');
  }

  putSignatureImage(sh, last.firma_control || d.firma_control, 17, 4, 115, 24);
  putSignatureImage(sh, last.firma_seguimiento || d.firma_seguimiento, 17, 5, 115, 24);
  return sh.getName();
}

// =========================================================================
// 4) RC.PD.07 — INGRESO Y SALIDA DE MPSC A SANCOCHADO (DISEÑO EXACTO OFICIAL)
// =========================================================================
function syncRcPd07(ss, d) {
  const sh = getOrCreateLotSheet(ss, d.lote_proveedor);
  // Combinar Parte 1 (Ingresos automáticos desde RC.PD.06) + Parte 2 (Salidas a Sancochado)
  var rawSalidas = Array.isArray(d.filas_lote) && d.filas_lote.length
    ? d.filas_lote.map(function (r) { return r.datos_payload || {}; })
    : (d.tipo_mov === 'SALIDA' ? [d] : []);
  var ing06 = Array.isArray(d.ingresos_06) ? d.ingresos_06 : [];
  var rows = [];
  if (ing06.length) {
    ing06.forEach(function (x) {
      rows.push({
        tipo_mov: 'INGRESO',
        fecha: x.fecha || '',
        ingreso: { large: Number(x.large) || 0, medium: Number(x.medium) || 0, midget: Number(x.midget) || 0, tiny: Number(x.tiny) || 0 },
        salida: {},
      });
    });
    rawSalidas.forEach(function (r) {
      if (r.tipo_mov !== 'INGRESO') rows.push(r);
    });
  } else {
    rows = rawSalidas.length ? rawSalidas : [d];
  }
  const last = rawSalidas[rawSalidas.length - 1] || d;
  const caract = String(d.caracteristica || last.caracteristica || 'CON').toUpperCase();

  applyOfficialHeader(sh, 30, 'INGRESO Y SALIDA DE MPSC A SANCOCHADO', 'RC.PD.07', 'No. Revisión: 01', 'Fecha 20/11/23');

  // Filas 4 y 5: Responsables y Firmas
  sh.setRowHeight(4, 26); sh.setRowHeight(5, 26);
  sh.getRange('A4:W4').merge().setValue('Responsable de Control: ' + (d.responsable_control || last.responsable_control || ''));
  sh.getRange('X4:AD4').merge().setValue('Firma:');
  sh.getRange('A5:W5').merge().setValue('Responsable de Seguimiento: ' + (d.responsable_seguimiento || last.responsable_seguimiento || ''));
  sh.getRange('X5:AD5').merge().setValue('Firma:');
  sh.getRange('A4:AD5').setFontFamily('Arial').setFontSize(9).setBackground('#FFFFFF').setVerticalAlignment('middle')
    .setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  // Filas 6 y 7: Lote Trazabilidad / Lote Proveedor + CARACTERISTICAS (ORG / FT / CONV checkboxes)
  sh.setRowHeight(6, 22); sh.setRowHeight(7, 22);
  sh.getRange('A6:C6').merge().setValue('No. Lote Trazabilidad').setFontWeight('bold');
  sh.getRange('D6:I6').merge().setValue(d.lote_trazabilidad || '').setFontColor('#1D4ED8').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('A7:C7').merge().setValue('No. Lote Proveedor').setFontWeight('bold');
  sh.getRange('D7:I7').merge().setValue(d.lote_proveedor || '').setFontColor('#1D4ED8').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('J6:V6').merge().setValue('CARACTERISTICAS').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('J7:L7').merge().setValue('ORG').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('M7').setValue(caract === 'ORG').insertCheckboxes().setHorizontalAlignment('center');
  sh.getRange('N7:P7').merge().setValue('FT').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('Q7').setValue(caract === 'FT').insertCheckboxes().setHorizontalAlignment('center');
  sh.getRange('R7:T7').merge().setValue('CONV').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('U7:V7').merge().setValue(caract !== 'ORG' && caract !== 'FT').insertCheckboxes().setHorizontalAlignment('center');
  sh.getRange('A6:V7').setFontFamily('Arial').setFontSize(9).setBackground('#FFFFFF').setVerticalAlignment('middle')
    .setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  // Filas 8 y 9: Encabezados agrupados de 2 niveles (fondo blanco, texto negro en negrita, igual a tu imagen!)
  sh.setRowHeight(8, 22); sh.setRowHeight(9, 32);
  sh.getRange('A8:A9').merge().setValue('FECHA\nING. A\nDEP.');
  sh.getRange('B8:F8').merge().setValue('INGRESO A DEPOSITOS [Kg]');
  sh.getRange('B9:F9').setValues([['LARGE', 'MEDIUM', 'MIDGET', 'TINY', 'TOTAL']]);
  sh.getRange('G8:G9').merge().setValue('Nº\nPlla.');
  sh.getRange('H8:H9').merge().setValue('FECHA\nSANCO\nCH.');
  sh.getRange('I8:Y8').merge().setValue('SALIDA A SANCOCHADO [Kg]');
  sh.getRange('I9:Y9').setValues([[
    'LARGE', '% H', '% Corte', 'Peso de\nCaja',
    'MEDIUM', '% H', '% Corte', 'Peso de\nCaja',
    'MIDGET', '% H', '% Corte', 'Peso de\nCaja',
    'TINY', '% H', '% Corte', 'Peso de\nCaja',
    'TOTAL'
  ]]);
  sh.getRange('Z8:AD8').merge().setValue('SALDOS');
  sh.getRange('Z9:AD9').setValues([['LARGE', 'MEDIUM', 'MIDGET', 'TINY', 'TOTAL']]);
  sh.getRange('A8:AD9').setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial').setFontSize(8.5)
    .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle').setWrap(true);

  const startR = 10;
  rows.forEach(function (r, idx) {
    const rn = startR + idx;
    const isIn = r.tipo_mov === 'INGRESO';
    const ing = r.ingreso || {};
    const sal = r.salida || {};
    const oL = sal.large || {}, oM = sal.medium || {}, oD = sal.midget || {}, oT = sal.tiny || {};
    const vOrBlank = function (n) { var x = Number(n) || 0; return x > 0 ? x : ''; };

    sh.setRowHeight(rn, 20);
    sh.getRange(rn, 1).setNumberFormat('@');
    sh.getRange(rn, 8).setNumberFormat('@');
    sh.getRange(rn, 1, 1, 25).setValues([[
      isIn ? fmtFechaLatam(r.fecha) : '',
      vOrBlank(ing.large), vOrBlank(ing.medium), vOrBlank(ing.midget), vOrBlank(ing.tiny),
      isIn ? '=SUM(B' + rn + ':E' + rn + ')' : '',
      !isIn ? (r.n_plla || '') : '', !isIn ? fmtFechaLatam(r.fecha) : '',
      vOrBlank(oL.kg), oL.kg && oL.h ? oL.h + '%' : '', oL.kg && oL.corte ? oL.corte + '%' : '', oL.kg ? (oL.caja || 22) : '',
      vOrBlank(oM.kg), oM.kg && oM.h ? oM.h + '%' : '', oM.kg && oM.corte ? oM.corte + '%' : '', oM.kg ? (oM.caja || 22) : '',
      vOrBlank(oD.kg), oD.kg && oD.h ? oD.h + '%' : '', oD.kg && oD.corte ? oD.corte + '%' : '', oD.kg ? (oD.caja || 22) : '',
      vOrBlank(oT.kg), oT.kg && oT.h ? oT.h + '%' : '', oT.kg && oT.corte ? oT.corte + '%' : '', oT.kg ? (oT.caja || 22) : '',
      '=N(I' + rn + ')+N(M' + rn + ')+N(Q' + rn + ')+N(U' + rn + ')'
    ]]);

    if (idx === 0) {
      sh.getRange(rn, 26).setFormula('=N(B' + rn + ')-N(I' + rn + ')');
      sh.getRange(rn, 27).setFormula('=N(C' + rn + ')-N(M' + rn + ')');
      sh.getRange(rn, 28).setFormula('=N(D' + rn + ')-N(Q' + rn + ')');
      sh.getRange(rn, 29).setFormula('=N(E' + rn + ')-N(U' + rn + ')');
    } else {
      sh.getRange(rn, 26).setFormula('=Z' + (rn - 1) + '+N(B' + rn + ')-N(I' + rn + ')');
      sh.getRange(rn, 27).setFormula('=AA' + (rn - 1) + '+N(C' + rn + ')-N(M' + rn + ')');
      sh.getRange(rn, 28).setFormula('=AB' + (rn - 1) + '+N(D' + rn + ')-N(Q' + rn + ')');
      sh.getRange(rn, 29).setFormula('=AC' + (rn - 1) + '+N(E' + rn + ')-N(U' + rn + ')');
    }
    sh.getRange(rn, 30).setFormula('=SUM(Z' + rn + ':AC' + rn + ')');
    sh.getRange(rn, 1, 1, 30).setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial')
      .setFontSize(9).setHorizontalAlignment('center').setVerticalAlignment('middle');
    [2, 3, 4, 5, 6, 9, 13, 17, 21, 25, 26, 27, 28, 29, 30].forEach(function (ci) {
      sh.getRange(rn, ci).setNumberFormat('#,##0');
    });
  });

  const totRow = startR + rows.length;
  const endR = Math.max(startR, totRow - 1);
  sh.setRowHeight(totRow, 22);
  sh.getRange(totRow, 1).setValue('');
  [2, 3, 4, 5, 6, 9, 13, 17, 21, 25].forEach(function (colIdx) {
    var L = columnToLetter(colIdx);
    sh.getRange(totRow, colIdx).setFormula('=SUM(' + L + startR + ':' + L + endR + ')').setNumberFormat('#,##0');
  });
  sh.getRange(totRow, 1, 1, 30).setBackground('#FFFFFF').setFontColor('#000000').setFontFamily('Arial')
    .setFontSize(9).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(8, 1, rows.length + 3, 30).setBorder(true, true, true, true, true, true, '#000000', SpreadsheetApp.BorderStyle.SOLID);

  // Fila oficial final: Kilos y % Merma en Depósito (justo debajo de TOTAL, igual a la plantilla 2026)
  var mermaR = totRow + 1;
  sh.setRowHeight(mermaR, 21);
  sh.getRange(mermaR, 1, 1, 4).merge().setValue('Kilos y % Merma en Depósito')
    .setFontFamily('Arial').setFontSize(8.5).setFontWeight('bold').setHorizontalAlignment('left').setVerticalAlignment('middle');
  sh.getRange(mermaR, 5).setFormula('=F' + totRow + '-Y' + totRow).setNumberFormat('#,##0')
    .setFontFamily('Arial').setFontSize(9).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');
  sh.getRange(mermaR, 6).setFormula('=IF(F' + totRow + '>0, (F' + totRow + '-Y' + totRow + ')/F' + totRow + ', 0)').setNumberFormat('0.00%')
    .setFontFamily('Arial').setFontSize(9).setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle');

  putSignatureImage(sh, last.firma_control || d.firma_control, 25, 4, 115, 24);
  putSignatureImage(sh, last.firma_seguimiento || d.firma_seguimiento, 25, 5, 115, 24);
  return sh.getName();
}

// =========================================================================
// 5) RC.CC.1.1 — CONTROL DE CALIDAD % CORTE (CHÍAS) — PPRO-01 (SIN FIRMA)
// =========================================================================
function syncRcCc1_1(ss, d) {
  const sh = getOrCreateLotSheet(ss, d.lote_proveedor);
  const rows = Array.isArray(d.filas_lote) && d.filas_lote.length
    ? d.filas_lote.map(function (r) { return r.datos_payload || {}; })
    : [d];

  sh.getRange('A1:C1').merge().setValue('BENEFICIADORA INGAMA').setFontWeight('bold');
  sh.getRange('D1:J1').merge().setValue('REGISTRO — CONTROL DE CALIDAD % CORTE (CHÍAS)').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('K1:M1').merge().setValue('CÓDIGO: RC.CC.1.1 · Rev. 01').setFontWeight('bold').setHorizontalAlignment('right');
  sh.getRange('A1:M1').setBackground('#0A2463').setFontColor('#FFFFFF');
  sh.getRange('A2:M2').merge().setValue('Lote Prov.: ' + (d.lote_proveedor || '') + ' | Lote Traz.: ' + (d.lote_trazabilidad || '') + ' | PPRO-01 Tolerancia < 10%')
    .setBackground('#EEF3FC').setFontWeight('bold');

  const hdrs = [
    'Fecha', 'Nº CP', 'Nº Bolsas', 'Nº Bolsas Muestra (10%)',
    'Muestra 1', 'Muestra 2', 'Muestra 3', 'Muestra 4', 'Total %', 'Tolerancia <10%',
    'NOMBRE DEL PROVEEDOR', 'RESPONSABLE', 'OBSERVACIONES'
  ];
  sh.getRange(4, 1, 1, hdrs.length).setValues([hdrs])
    .setBackground('#0A2463').setFontColor('#FFFFFF').setFontWeight('bold').setHorizontalAlignment('center');

  rows.forEach(function (r, idx) {
    const rn = 5 + idx;
    sh.getRange(rn, 1).setNumberFormat('@');
    sh.getRange(rn, 2).setNumberFormat('@');
    sh.getRange(rn, 1, 1, 13).setValues([[
      fmtFechaLatam(r.fecha),
      r.cp_numero || '',
      Number(r.bolsas) || 0,
      Number(r.bolsas_muestra) || 0,
      Number(r.m1) || 0,
      Number(r.m2) || 0,
      Number(r.m3) || 0,
      Number(r.m4) || 0,
      '=SUM(E' + rn + ':H' + rn + ')',
      '=I' + rn + '-10',
      r.proveedor || '',
      r.responsable_control || 'Elmo F. Espinoza Trujillo',
      r.observaciones || ''
    ]]);
  });

  const totRow = 5 + rows.length;
  const endR = Math.max(5, totRow - 1);
  sh.getRange(totRow, 1, 1, 2).merge().setValue('PROMEDIO / TOTAL (' + rows.length + ' CPs)');
  sh.getRange(totRow, 3).setFormula('=SUM(C5:C' + endR + ')');
  sh.getRange(totRow, 4).setFormula('=SUM(D5:D' + endR + ')');
  sh.getRange(totRow, 9).setFormula('=AVERAGE(I5:I' + endR + ')').setNumberFormat('0.00');
  sh.getRange(totRow, 10).setFormula('=I' + totRow + '-10').setNumberFormat('0.00');
  sh.getRange(totRow, 1, 1, 13).setBackground('#E8F0FE').setFontWeight('bold');
  sh.getRange(4, 1, rows.length + 2, 13).setBorder(true, true, true, true, true, true);
  return sh.getName();
}

// =========================================================================
// 6) RC.CC.14 — CONTROL % HUMEDAD DE LA MPH ALMACENADA (PPRO-02 ≤ 25%)
// =========================================================================
function syncRcCc14(ss, d) {
  const sh = getOrCreateLotSheet(ss, d.lote_proveedor);
  const rows = Array.isArray(d.filas_lote) && d.filas_lote.length
    ? d.filas_lote.map(function (r) { return r.datos_payload || {}; })
    : [d];
  const last = rows[rows.length - 1] || d;

  sh.getRange('A1:L1').merge().setValue('BENEFICIADORA INGAMA — CONTROL DE % DE HUMEDAD DE LA MPH ALMACENADA (PPRO-02 · RC.CC.14 · Rev. 02)')
    .setBackground('#0A2463').setFontColor('#FFFFFF').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('A2:D2').merge().setValue('Resp. Control: ' + (last.responsable_control || d.responsable_control || 'Elmo F. Espinoza Trujillo'));
  sh.getRange('E2:F2').merge().setValue('Firma Control:');
  sh.getRange('G2:J2').merge().setValue('Resp. Seguimiento: ' + (last.responsable_seguimiento || d.responsable_seguimiento || ''));
  sh.getRange('K2:L2').merge().setValue('Firma Seg.:');
  sh.setRowHeight(2, 40);
  sh.getRange('A2:L2').setBackground('#EEF3FC').setFontWeight('bold');
  sh.getRange('A3:L3').merge().setValue('Lote Prov.: ' + (d.lote_proveedor || '') + ' | Lote Traz.: ' + (d.lote_trazabilidad || '') + ' | Límite Permitido: ≤ 25.0%')
    .setBackground('#F8FAFC').setFontWeight('bold');

  const hdrs = [
    'Fecha Recepción', '% Humedad Recep.', 'Proveedor / Lote',
    'ORG', 'CONV.', 'FT', 'Nº Dep. Almacenado',
    'Fecha Control', 'Fecha Salida Proceso', '% Humedad Control/Salida', 'Dictamen (≤25%)', 'Observaciones'
  ];
  sh.getRange(4, 1, 1, hdrs.length).setValues([hdrs])
    .setBackground('#0A2463').setFontColor('#FFFFFF').setFontWeight('bold').setHorizontalAlignment('center');

  rows.forEach(function (r, idx) {
    const rn = 5 + idx;
    const car = String(r.caracteristica || 'CON').toUpperCase();
    const isRec = (r.modo || 'RECEPCION') === 'RECEPCION';
    sh.getRange(rn, 1).setNumberFormat('@');
    sh.getRange(rn, 8).setNumberFormat('@');
    sh.getRange(rn, 9).setNumberFormat('@');
    const hVal = Number(r.humedad_pct) || 0;
    sh.getRange(rn, 1, 1, 12).setValues([[
      isRec ? fmtFechaLatam(r.fecha_recepcion || r.fecha) : '',
      isRec ? hVal : '',
      r.proveedor || d.lote_proveedor || '',
      car === 'ORG' ? 'X' : '0',
      car === 'CON' ? 'X' : '0',
      car === 'FT' ? 'X' : '0',
      r.no_deposito || '2',
      !isRec ? fmtFechaLatam(r.fecha_control || r.fecha) : '',
      !isRec && r.fecha_salida ? fmtFechaLatam(r.fecha_salida) : '',
      !isRec ? hVal : '',
      hVal <= 25 ? 'CONFORME' : 'ALERTA >25%',
      r.observaciones || ''
    ]]);
  });

  const totRow = 5 + rows.length;
  const endR = Math.max(5, totRow - 1);
  sh.getRange(totRow, 1).setValue('PROMEDIO %H');
  sh.getRange(totRow, 2).setFormula('=IFERROR(AVERAGE(B5:B' + endR + '), "")').setNumberFormat('0.00');
  sh.getRange(totRow, 10).setFormula('=IFERROR(AVERAGE(J5:J' + endR + '), "")').setNumberFormat('0.00');
  sh.getRange(totRow, 1, 1, 12).setBackground('#E8F0FE').setFontWeight('bold');
  sh.getRange(4, 1, rows.length + 2, 12).setBorder(true, true, true, true, true, true);

  putSignatureImage(sh, last.firma_control || d.firma_control, 5, 2, 115, 34);
  putSignatureImage(sh, last.firma_seguimiento || d.firma_seguimiento, 11, 2, 115, 34);
  return sh.getName();
}

// =========================================================================
// 7) RC.CC.17 — CONTROL DEL SANCOCHADO EN AUTOCLAVE (16 COLUMNAS OFICIALES)
// =========================================================================
function syncRcCc17(ss, d) {
  const sh = getOrCreateLotSheet(ss, d.lote_proveedor);
  const rows = Array.isArray(d.filas_lote) && d.filas_lote.length
    ? d.filas_lote.map(function (r) { return r.datos_payload || {}; })
    : [d];
  const last = rows[rows.length - 1] || d;

  sh.getRange('A1:P1').merge().setValue('BENEFICIADORA INGAMA — CONTROL DEL SANCOCHADO DE ALMENDRA EN CÁSCARA (AUTOCLAVE · RC.CC.17 · Rev. 02)')
    .setBackground('#0A2463').setFontColor('#FFFFFF').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('A2:F2').merge().setValue('Resp. Control: ' + (last.responsable_control || d.responsable_control || 'Elmo F. Espinoza Trujillo'));
  sh.getRange('G2:H2').merge().setValue('Firma Control:');
  sh.getRange('I2:N2').merge().setValue('Resp. Seguimiento: ' + (last.responsable_seguimiento || d.responsable_seguimiento || ''));
  sh.getRange('O2:P2').merge().setValue('Firma Seg.:');
  sh.setRowHeight(2, 40);
  sh.getRange('A2:P2').setBackground('#EEF3FC').setFontWeight('bold');
  sh.getRange('A3:P3').merge().setValue('Lote Prov.: ' + (d.lote_proveedor || '') + ' | Lote Traz.: ' + (d.lote_trazabilidad || ''))
    .setBackground('#F8FAFC').setFontWeight('bold');

  const hdrs = [
    'FECHA', 'Plla', 'Hora', 'Tipo de Almendra', 'Kilos', '% H de Ingreso', '% de Corte',
    'Manómetro Distribuidor', 'Manómetro Autoclave', 'Número de Purga', 'Tiempo (Min:Seg)',
    'Kilos por Bolsa', 'Kilos por Carga', 'Bolsas de Ingreso', 'Bolsas de Salida', 'Observaciones'
  ];
  sh.getRange(4, 1, 1, hdrs.length).setValues([hdrs])
    .setBackground('#0A2463').setFontColor('#FFFFFF').setFontWeight('bold').setHorizontalAlignment('center');

  rows.forEach(function (r, idx) {
    const rn = 5 + idx;
    sh.getRange(rn, 1).setNumberFormat('@');
    sh.getRange(rn, 3).setNumberFormat('@');
    sh.getRange(rn, 11).setNumberFormat('@');
    sh.getRange(rn, 1, 1, 16).setValues([[
      fmtFechaLatam(r.fecha),
      r.planilla_num || '',
      r.hora || '',
      r.tipo_almendra || '',
      Number(r.kilos_planilla) || 0,
      (Number(r.humedad_ingreso) || 0) + '%',
      (Number(r.corte_pct) || 0) + '%',
      r.manometro_dist || '7 bar',
      r.manometro_auto || '4 bar',
      Number(r.num_purga) || 2,
      r.tiempo || '',
      Number(r.kg_por_bolsa) || 50,
      '=L' + rn + '*N' + rn,
      Number(r.bolsas_ingreso) || 0,
      Number(r.bolsas_salida) || 0,
      r.observaciones || ''
    ]]);
  });

  const totRow = 5 + rows.length;
  const endR = Math.max(5, totRow - 1);
  sh.getRange(totRow, 1, 1, 4).merge().setValue('TOTAL CARGAS (' + rows.length + ')');
  sh.getRange(totRow, 13).setFormula('=SUM(M5:M' + endR + ')');
  sh.getRange(totRow, 14).setFormula('=SUM(N5:N' + endR + ')');
  sh.getRange(totRow, 15).setFormula('=SUM(O5:O' + endR + ')');
  sh.getRange(totRow, 1, 1, 16).setBackground('#E8F0FE').setFontWeight('bold');
  sh.getRange(4, 1, rows.length + 2, 16).setBorder(true, true, true, true, true, true);

  putSignatureImage(sh, last.firma_control || d.firma_control, 7, 2, 115, 34);
  putSignatureImage(sh, last.firma_seguimiento || d.firma_seguimiento, 15, 2, 115, 34);
  return sh.getName();
}

function columnToLetter(column) {
  var temp, letter = '';
  while (column > 0) {
    temp = (column - 1) % 26;
    letter = String.fromCharCode(temp + 65) + letter;
    column = (column - temp - 1) / 26;
  }
  return letter;
}
