// Script principal: panel con selección por fuente y lote
// Operaciones de lote incluyen RC.PD.02 -> RC.PD.13
// + Consolidación automática hacia RC.PD.01 desde el link externo (14E6s93...)
//   leyendo la lista desde RC.PD.02!G6:G15 y trayendo por cada pestaña encontrada
//   el bloque A1:P[N] (filas dinámicas) pegándolo uno debajo del otro en RC.PD.01.
//
// AJUSTE IMPORTANTE:
// - Para no dañar el modelo ni mover celdas combinadas,
//   YA NO se limpia ni se rompen merges de todo el rango grande.
// - Ahora se trabaja SOLO BLOQUE POR BLOQUE.
// - Cada bloque destino se limpia de forma local y luego se replican sus merges.
//
// OBJETIVO:
// - Mantener fórmulas si la celda tiene fórmula
// - Mantener números como números
// - Mantener texto como texto
// - Mantener texto sin formato como texto sin formato
// - Mantener checkboxes y su marca
// - Mantener validaciones, notas, merges, estilos, alturas y anchos

const SOURCES = [
  { label: "RC.PD.01", id: "14E6s93GykPGqpVJH9f4gyKiXYV5yutpIvWOAFF7OmYg" },
  { label: "RC.PD.02", id: "1_aWiCwHrAx1bHpJ3twchTRwX0sCRtmwglVkPE7WrN04" },
  { label: "RC.PD.03", id: "1Ueb02r1KKiCSlsgr0DFm4LJNLSvHwMtpjsnMmLf82d8" },
  { label: "RC.PD.04", id: "1fOGAkJ1Yes7WDPusEEjbt71LBw6SP72bReHnCa44wKE" },
  { label: "RC.PD.05", id: "1l_WaU1PekIp_Cyk79jGhEGhtZkWJ0X6pOnupCnAhSQQ" },
  { label: "RC.PD.06", id: "17KcWzCQeIyGdsn9YNTjPNtqd7dq1kcB7aQVIGqXKyL8" },
  { label: "RC.PD.07", id: "1z7zUKc2-kS2BZA6e7Wakzuk0tgoBeV5_F8quvTu2qrA" },
  { label: "RC.PD.08", id: "1D9R19nsSb0bhqBgEWBCEbeDDdyOmpams8sLMhCAqdf4" },
  { label: "RC.PD.09", id: "1Ruel5WGlQtLjHIdXsX3LhV6bI3VaxiI4rk_C5qCNvlU" },
  { label: "RC.PD.10", id: "1IadQ8KERDI8rvKLBKervoSyaotP2Opdtu_n3FmgTJT4" },
  { label: "RC.PD.11", id: "1Ld8XA13BnSBYoJ6uMsQiptu7v_t4uKFdXwfBwtnFYaI" },
  { label: "RC.PD.12", id: "1W5eGAe2LOzIrQax_wLI386oZpDXQiAdp9rGgWxdqLQ4" },
  { label: "RC.PD.13", id: "1p9v0jkbcKgul_Ba40-2166b0vOucHh53U3qbp6aib0M" }
];

const EXTERNAL_RC_PD_01_ID = "14E6s93GykPGqpVJH9f4gyKiXYV5yutpIvWOAFF7OmYg";
const PAD_LEN_FOR_EXTERNAL_SHEETNAMES = 6;

const CONTROL_TIMESTAMP_CELL = "C3";

function onOpen() {
  try {
    SpreadsheetApp.getUi()
      .createMenu("RC.PD Panel")
      .addItem("Abrir Panel", "showSidebar")
      .addToUi();
  } catch (e) {
    // Sin contexto UI (ejecución manual desde el editor) — se omite silenciosamente
  }
}

function showSidebar() {
  const html = HtmlService.createHtmlOutputFromFile("RC_PD_Sidebar")
    .setTitle("RC.PD Panel");
  SpreadsheetApp.getUi().showSidebar(html);
}

/**
 * Busca una pestaña en un spreadsheet ignorando espacios al inicio/fin y
 * diferencias de non-breaking space (\u00A0). Devuelve Sheet o null.
 */
function _getSheetByNameNorm_(ss, name) {
  if (!name) return null;
  // Intento 1: Coincidencia exacta (ultra rápida, 1 sola llamada a la API)
  const exact = ss.getSheetByName(name);
  if (exact) return exact;

  // Intento 2: Coincidencia normalizada (fallback si hay espacios raros o no-breaking spaces)
  const norm = String(name).replace(/\u00A0/g, " ").trim().toLowerCase();
  return ss.getSheets().find(sh => String(sh.getName()).replace(/\u00A0/g, " ").trim().toLowerCase() === norm) || null;
}

function pullSheetToMaster(label, sheetName) {
  try {
    const src = SOURCES.find(s => s.label === label);
    if (!src) return { success: false, error: "Fuente no configurada para " + label };

    const srcSS = SpreadsheetApp.openById(src.id);
    const sourceSheet = _getSheetByNameNorm_(srcSS, sheetName);
    if (!sourceSheet) return { success: false, error: "La pestaña '" + sheetName + "' no existe en el origen." };

    const master = SpreadsheetApp.getActiveSpreadsheet();
    const existingMasterSheet = master.getSheetByName(label);

    const tempSheet = sourceSheet.copyTo(master);
    // "Copy of [sheetName]" nunca colisiona con label → tmpName intermedio eliminado (−2 API calls/hoja)
    if (existingMasterSheet) {
      let targetIndex = null;
      try { targetIndex = existingMasterSheet.getIndex(); } catch (e) { targetIndex = null; }
      if (targetIndex !== null) {
        master.setActiveSheet(tempSheet);
        master.moveActiveSheet(targetIndex);
      }
      master.deleteSheet(existingMasterSheet);
    }

    try {
      tempSheet.setName(label);
    } catch (e) {
      return { success: false, error: "No se pudo renombrar la hoja copiada a '" + label + "'. Mensaje: " + e.message };
    }

    // tempSheet ya fue renombrado a label → usarlo directamente (evita getSheetByName extra)
    try { tempSheet.getRange(CONTROL_TIMESTAMP_CELL).setValue(new Date()); } catch (e) {}
    try { master.setActiveSheet(tempSheet); SpreadsheetApp.flush(); } catch (_e_) {}

    return { success: true, message: "Pestaña copiada y reemplazada en '" + label + "'." };
  } catch (e) {
    return { success: false, error: e.message || String(e) };
  }
}

function getAllUniqueSheetNames() {
  try {
    const set = new Set();
    const rcPd02 = SOURCES.find(s => s.label === "RC.PD.02");
    if (!rcPd02) return { success: false, error: "RC.PD.02 no está configurada" };

    const ss = SpreadsheetApp.openById(rcPd02.id);
    ss.getSheets().forEach(sh => set.add(sh.getName()));

    const arr = Array.from(set).sort((a,b) => a.localeCompare(b, undefined, {sensitivity: 'base'}));
    return { success: true, names: arr };
  } catch (e) {
    return { success: false, error: e.message || String(e) };
  }
}

function getSourcesContainingSheet(sheetName) {
  try {
    const result = [];
    // RC.PD: verificar si tiene la pestaña del lote
    SOURCES.forEach(src => {
      try {
        const ss = SpreadsheetApp.openById(src.id);
        if (_getSheetByNameNorm_(ss, sheetName)) result.push(src.label);
      } catch (e) {
        Logger.log("getSourcesContainingSheet PD error: " + src.label + ": " + e.message);
      }
    });
    // CC Grupo 1 (lote en nombre de pestaña): verificar si tiene la pestaña (normalizado)
    const CC_G1_LABELS = ["RC.CC.01","RC.CC.1.1","RC.CC.06","RC.CC.08","RC.CC.09","RC.CC.10","RC.CC.14","RC.CC.17"];
    CC_SOURCES.filter(s => CC_G1_LABELS.includes(s.label)).forEach(src => {
      try {
        const ss = SpreadsheetApp.openById(src.id);
        if (_getSheetByNameNorm_(ss, sheetName)) result.push(src.label);
      } catch (e) {
        Logger.log("getSourcesContainingSheet CC1 error: " + src.label + ": " + e.message);
      }
    });
    // CC Grupo 2 (lote en celda/tab híbrido): siempre se intentará consolidar
    // RC.CC.07 ya no va aquí — está en Grupo 1 (copyTo por nombre de pestaña)
    ["RC.CC.02","RC.CC.04","RC.CC.05","RC.CC.11","RC.CC.13"].forEach(label => {
      if (CC_SOURCES.find(s => s.label === label)) result.push(label + " (consolida)");
    });
    return { success: true, sources: result };
  } catch (e) {
    return { success: false, error: e.message || String(e) };
  }
}

/**
 * Paso A1a: RC.PD.02–13 (copyTo directo por nombre de pestaña).
 * Separado de A1b para garantizar que cada paso quede bajo el límite de 6 min:
 * 12 × ~8s = ~96s máx ≈ 1.6 min holgado.
 */
function pullLotePasoA1a(sheetName) {
  const results = [];
  // RC.PD.02-13 (índice 1 en adelante; RC.PD.01 → Paso B)
  for (let i = 1; i < SOURCES.length; i++) {
    const src = SOURCES[i];
    try {
      const r = pullSheetToMaster(src.label, sheetName);
      if (r.success) {
        results.push({ label: src.label, ok: true, message: r.message });
      } else if (!String(r.error || "").includes("no existe en el origen")) {
        results.push({ label: src.label, ok: false, message: r.error || "error" });
      }
    } catch (e) {
      results.push({ label: src.label, ok: false, message: "Error: " + e.message });
    }
  }
  SpreadsheetApp.flush();
  return { success: true, results: results };
}

/**
 * Paso A1b: RC.CC Grupo 1 (copyTo directo por nombre de pestaña).
 * Separado de A1a para garantizar que cada paso quede bajo el límite de 6 min:
 * 9 × ~8s = ~72s máx ≈ 1.2 min holgado.
 */
function pullLotePasoA1b(sheetName) {
  const results = [];
  const CC_GRUPO1 = ["RC.CC.01","RC.CC.1.1","RC.CC.06","RC.CC.07","RC.CC.08","RC.CC.09","RC.CC.10","RC.CC.14","RC.CC.17"];
  for (let i = 0; i < CC_SOURCES.length; i++) {
    const src = CC_SOURCES[i];
    if (!CC_GRUPO1.includes(src.label)) continue;
    try {
      const r = pullCCSheetToMaster(src.label, sheetName);
      if (r.success) {
        results.push({ label: src.label, ok: true, message: r.message });
      } else if (!String(r.error || "").includes("no existe en ")) {
        results.push({ label: src.label, ok: false, message: r.error || "error" });
      }
    } catch (e) {
      results.push({ label: src.label, ok: false, message: "Error: " + e.message });
    }
  }
  SpreadsheetApp.flush();
  return { success: true, results: results };
}

/**
 * Paso A2a: RC.CC.04 + RC.CC.11 (consolidación por nombre canónico de pestaña).
 * Separado de A2b (RC.CC.05) porque CC.05 puede tener 8+ tabs coincidentes
 * y necesita su propio margen de 6 min.
 */
function pullLotePasoA2a(sheetName) {
  const master  = SpreadsheetApp.getActiveSpreadsheet();
  const results = [];
  const _dims_ = {
    "RC.CC.04": { fixedRows: 37, fixedCols: 15, maxTabIndex: null },
    "RC.CC.11": { fixedRows: 27, fixedCols: 25, maxTabIndex: 21 }
  };
  ["RC.CC.04", "RC.CC.11"].forEach(function(label) {
    const src = CC_SOURCES.find(function(s) { return s.label === label; });
    if (!src) return;
    try {
      const cfg = _dims_[label];
      const srcSS = SpreadsheetApp.openById(src.id);
      const dst   = _prepararTabDestino_(master, label);
      try { master.setActiveSheet(dst); SpreadsheetApp.flush(); } catch (_e_) {}
      const state = { writeRow: 1, widthsCopied: false };
      _consolidarPorNombreTab_(srcSS, sheetName, dst, state, cfg.fixedRows, cfg.fixedCols, cfg.maxTabIndex);
      const m = state.matched || 0;
      results.push({ label: label, ok: true,
        message: m > 0 ? m + " hoja(s), " + (state.writeRow - 1) + " filas."
                       : "Sin coincidencias para '" + sheetName + "'." });
    } catch (e) {
      results.push({ label: label, ok: false, message: e.message });
    }
  });
  SpreadsheetApp.flush();
  return { success: true, results: results };
}

/**
 * Paso A2b: RC.CC.05 solo (PLLs por rango numérico).
 * RC.CC.05 puede coincidir con 8+ tabs por lote → necesita su propia ejecución.
 * Cada tab match: copyTo (~6s) + escribirBloque (~8s) = ~14s × 8 = ~112s máx.
 */
function pullLotePasoA2b(sheetName) {
  const master  = SpreadsheetApp.getActiveSpreadsheet();
  const results = [];
  const src = CC_SOURCES.find(function(s) { return s.label === "RC.CC.05"; });
  if (src) {
    try {
      const srcSS = SpreadsheetApp.openById(src.id);
      const dst   = _prepararTabDestino_(master, "RC.CC.05");
      try { master.setActiveSheet(dst); SpreadsheetApp.flush(); } catch (_e_) {}
      const state = { writeRow: 1, widthsCopied: false };
      _consolidarPorNombreTab_(srcSS, sheetName, dst, state, null, null, null);
      const m = state.matched || 0;
      results.push({ label: "RC.CC.05", ok: true,
        message: m > 0 ? m + " hoja(s), " + (state.writeRow - 1) + " filas."
                       : "Sin coincidencias para '" + sheetName + "'." });
    } catch (e) {
      results.push({ label: "RC.CC.05", ok: false, message: e.message });
    }
  }
  SpreadsheetApp.flush();
  return { success: true, results: results };
}

/**
 * Paso B1: RC.PD.01 únicamente.
 * Separado de B2 porque el fallback (consolidarRC_PD_01_desdeLink) puede
 * copiar hasta 10 hojas = ~150s — necesita su propio margen de 6 min.
 *
 * Intenta primero copyTo directo (pestaña = nombre del lote).
 * Si no existe esa pestaña en RC.PD.01, recae en consolidarRC_PD_01_desdeLink
 * que lee la lista desde RC.PD.02!G6:G15.
 */
function pullLotePasoB1(sheetName) {
  const results = [];
  try {
    const rDirect = pullSheetToMaster("RC.PD.01", sheetName);
    if (rDirect.success) {
      results.push({ label: "RC.PD.01", ok: true, message: rDirect.message });
    } else if (String(rDirect.error || "").includes("no existe en el origen")) {
      const r = consolidarRC_PD_01_desdeLink();
      results.push({ label: "RC.PD.01", ok: r.success,
        message: r.success ? r.message : (r.error || "error") });
    } else {
      results.push({ label: "RC.PD.01", ok: false, message: rDirect.error || "error" });
    }
  } catch (e) {
    results.push({ label: "RC.PD.01", ok: false, message: e.message });
  }
  SpreadsheetApp.flush();
  return { success: true, results: results };
}

/**
 * Paso B2: RC.CC.02 + RC.CC.13 (lote identificado por celda interna).
 * Separado de B1 para que la posible consolidación lenta de RC.PD.01
 * no acumule tiempo con estos dos registros.
 *
 * NOTA: RC.CC.04/05/11/07 NO van aquí — ya cubiertos por Pasos A.
 */
function pullLotePasoB2(sheetName) {
  const master  = SpreadsheetApp.getActiveSpreadsheet();
  const results = [];

  // ── RC.CC.02: lote en celda C7 ─────────────────────────────────────────────
  try {
    const src = CC_SOURCES.find(function(s) { return s.label === "RC.CC.02"; });
    if (src) {
      const srcSS = SpreadsheetApp.openById(src.id);
      const dst   = _prepararTabDestino_(master, "RC.CC.02");
      try { master.setActiveSheet(dst); SpreadsheetApp.flush(); } catch (_e_) {}
      const state = { writeRow: 1, widthsCopied: false };
      _consolidarPorCelda_(srcSS, "RC.CC.02", sheetName, "C7",
                           1, 1, 19, 100, dst, state, null, null);
      const m = state.matched || 0;
      results.push({ label: "RC.CC.02", ok: true,
        message: m > 0 ? m + " hoja(s), " + (state.writeRow - 1) + " filas."
                       : "Sin coincidencias — lote '" + sheetName + "' no encontrado en C7." });
    }
  } catch (e) {
    results.push({ label: "RC.CC.02", ok: false, message: e.message });
  }

  // ── RC.CC.13: lote en celda D9 ─────────────────────────────────────────────
  try {
    const src13 = CC_SOURCES.find(function(s) { return s.label === "RC.CC.13"; });
    if (src13) {
      const srcSS13 = SpreadsheetApp.openById(src13.id);
      const dst13   = _prepararTabDestino_(master, "RC.CC.13");
      try { master.setActiveSheet(dst13); SpreadsheetApp.flush(); } catch (_e_) {}
      const state13 = { writeRow: 1, widthsCopied: false };
      _consolidarPorCelda_(srcSS13, "RC.CC.13", sheetName, "D9",
                           1, 1, null, null, dst13, state13, null, null);
      const m13 = state13.matched || 0;
      results.push({ label: "RC.CC.13", ok: true,
        message: m13 > 0 ? m13 + " hoja(s), " + (state13.writeRow - 1) + " filas."
                         : "Sin coincidencias — lote '" + sheetName + "' no encontrado en D9." });
    }
  } catch (e) {
    results.push({ label: "RC.CC.13", ok: false, message: e.message });
  }

  SpreadsheetApp.flush();

  // RESTAURAR FORMULAS AUTOMATICAMENTE
  try {
    restaurarFormulasInformes();
  } catch(e) {
    Logger.log("Error al restaurar formulas al final del paso B2: " + e.message);
  }

  return { success: true, results: results };
}

// pullLotePorCelda mantenida como alias para compatibilidad con llamadas directas desde editor
function pullLotePorCelda(sheetName) {
  const r1 = pullLotePasoB1(sheetName);
  const r2 = pullLotePasoB2(sheetName);
  return { success: true, results: (r1.results || []).concat(r2.results || []) };
}

function pushMasterToSource(label, sheetName) {
  try {
    const master = SpreadsheetApp.getActiveSpreadsheet();
    const masterSheet = master.getSheetByName(label);
    if (!masterSheet) return { success: false, error: "La hoja '" + label + "' no existe en el master." };

    const src = SOURCES.find(s => s.label === label);
    if (!src) return { success: false, error: "Fuente no configurada para " + label };

    const srcSS = SpreadsheetApp.openById(src.id);
    const temp = masterSheet.copyTo(srcSS);

    const tmpName = makeSafeSheetName("__tmp__push__" + label + "__" + Date.now());
    try { temp.setName(tmpName); } catch (e) {}

    const existing = srcSS.getSheetByName(sheetName);
    if (existing) srcSS.deleteSheet(existing);

    try {
      temp.setName(sheetName);
    } catch (e) {
      return { success: false, error: "No se pudo renombrar la hoja copiada en el origen: " + e.message };
    }

    return { success: true, message: "Sincronizado master → origen: " + label + " → " + sheetName };
  } catch (e) {
    return { success: false, error: e.message || String(e) };
  }
}

function makeSafeSheetName(name) {
  const cleaned = name.replace(/[\\\/\?\*\[\]\:]/g, "-");
  return cleaned.substring(0, 100);
}

/* =========================
   CONSOLIDACIÓN RESPETANDO TIPOS
   ========================= */

function _padLeftZeros_(value, len) {
  const s = String(value);
  if (s.length >= len) return s;
  return ("0".repeat(len - s.length)) + s;
}

function _normalizeExternalSheetName_(s) {
  const cleaned = String(s || "").replace(/\u00A0/g, " ").trim();
  if (!cleaned) return "";
  if (/^\d+$/.test(cleaned) && cleaned.length < PAD_LEN_FOR_EXTERNAL_SHEETNAMES) {
    return _padLeftZeros_(cleaned, PAD_LEN_FOR_EXTERNAL_SHEETNAMES);
  }
  return cleaned;
}

function _copyColumnWidths_(srcSheet, dstSheet, srcStartCol, dstStartCol, numCols) {
  for (let j = 0; j < numCols; j++) {
    dstSheet.setColumnWidth(dstStartCol + j, srcSheet.getColumnWidth(srcStartCol + j));
  }
}

/**
 * Normaliza valores texto->número de forma segura, preservando leading zeros
 */
function _normalizeValues_(vals) {
  if (!vals) return vals;
  for (var r = 0; r < vals.length; r++) {
    for (var c = 0; c < vals[r].length; c++) {
      var val = vals[r][c];
      if (typeof val !== 'string' || val.trim() === '') continue;
      var s = val.trim();
      if (s.length > 1 && s[0] === '0' && s[1] !== '.') continue;
      var p;
      if      (/^-?\d+(\.\d+)?$/.test(s)) p = Number(s);
      else if (/^-?\d+,\d+$/.test(s))     p = Number(s.replace(',', '.'));
      else continue;
      if (!isNaN(p)) vals[r][c] = p;
    }
  }
  return vals;
}

function consolidarRC_PD_01_desdeLink() {
  try {
    const master = SpreadsheetApp.getActiveSpreadsheet();

    const listSheet = master.getSheetByName("RC.PD.02");
    if (!listSheet) return { success: false, error: "No existe la hoja 'RC.PD.02' en la hoja base." };

    const names = listSheet.getRange("G6:G15").getDisplayValues().flat()
      .map(v => _normalizeExternalSheetName_(v))
      .filter(v => v !== "");

    const extSS = SpreadsheetApp.openById(EXTERNAL_RC_PD_01_ID);

    // Normalizar también las claves del mapa para que coincidan con los nombres normalizados
    const map = {};
    extSS.getSheets().forEach(sh => {
      map[_normalizeExternalSheetName_(sh.getName())] = sh;
    });

    const numCols = 16; // A:P = ancho fijo del formulario RC.PD.01

    const found   = [];
    const missing = [];

    // Preparar hoja destino: limpia contenido, formato y filas sobrantes del lote anterior
    const target = _prepararTabDestino_(master, "RC.PD.01");
    try { master.setActiveSheet(target); SpreadsheetApp.flush(); } catch (_e_) {}

    let writeRow     = 1;
    let widthsCopied = false;

    // ── Pre-cachear todas las hojas encontradas antes del loop ───────────────────
    // Evita N interleaves copyTo→format→delete. Todas las copies del mismo SS externo
    // se hacen primero en lote, luego _escribirBloque_ las reutiliza vía ssCache.
    const _pd01Cache_ = new Map();
    const _namesToCopy_ = names.filter(function(n) { return !!map[n]; });
    if (_namesToCopy_.length > 0) {
      const _sheetMapPD01_ = {};
      _namesToCopy_.forEach(function(normName) {
        const _sh_ = map[normName];
        try {
          const _lc_ = _sh_.copyTo(master);
          const _origName_ = _sh_.getName();
          try { _lc_.setName('__ssc__pd01__' + _origName_.slice(0, 20)); } catch(_e_) {}
          _sheetMapPD01_[_origName_] = _lc_;
        } catch(_e_) {}
      });
      _pd01Cache_.set(EXTERNAL_RC_PD_01_ID, { sheets: _sheetMapPD01_ });
    }

    names.forEach(function(name) {
      const srcSh = map[name];
      if (!srcSh) { missing.push(name); return; }

      const srcNumRows = 45; // A1:P45 — rango fijo del formulario RC.PD.01
      const wrote = _escribirBloque_(srcSh, 1, 1, srcNumRows, numCols,
                                     target, writeRow, 1, !widthsCopied, _pd01Cache_);
      if (!widthsCopied) widthsCopied = true;
      found.push(name);
      writeRow += wrote;
      // Navegar a RC.PD.01 después de cada bloque pegado (live-view B1-fallback)
      try { master.setActiveSheet(target); SpreadsheetApp.flush(); } catch(_e_) {}
    });

    // Limpiar hojas del caché RC.PD.01
    if (_pd01Cache_.has(EXTERNAL_RC_PD_01_ID)) {
      const _ePD01_ = _pd01Cache_.get(EXTERNAL_RC_PD_01_ID);
      Object.keys(_ePD01_.sheets).forEach(function(k) {
        try { master.deleteSheet(_ePD01_.sheets[k]); } catch(_ce_) {}
      });
    }

    return {
      success: true,
      message: "Consolidado RC.PD.01 OK. Encontradas: " + found.length +
               " | Bloques pegados: " + found.length + " | Filas totales: " + (writeRow - 1) + ".",
      foundSheets:   found,
      missingSheets: missing,
      blocksWritten: found.length,
      rowsWritten:   writeRow - 1,
      namesRead:     names
    };
  } catch (e) {
    return { success: false, error: e.message || String(e) };
  }
}

/* =========================
   RC.CC — CONTROL DE CALIDAD
   Estructura paralela a RC.PD:
   - Cada fuente CC = un registro (RC.CC.01, RC.CC.02, ...)
   - Cada pestaña dentro = un lote de proveedor ("RG 01-CV", etc.)
   - Al jalar un lote, el master recibe pestañas "RC.CC.01", "RC.CC.06", etc.
   - Nombres distintos a RC.PD → no hay conflicto
   ========================= */

const CC_SOURCES = [
  { label: "RC.CC.01",  id: "1d0prT3LWszhEhg4zvmgBxQf4bxrLz_e7kF8AAhNijcE" },
  { label: "RC.CC.1.1", id: "1YhGfSrQ3YtOL535wnerlmCYNxPni8ThzX41WDfy-Fs4" },
  { label: "RC.CC.02",  id: "180CSHCjVKgng9xKAYFTthUfNr_qhNKeGuEXjIPF7tLU" },
  { label: "RC.CC.04",  id: "1HHW21Eql5j_AlgWrEg92hquBqkEo6t7wCiqpZ2fO_8g" },
  { label: "RC.CC.05",  id: "19tAPT8hR8gUziLQNxVL5V0eo866C4IUr9ljzXWI5mnA" },
  { label: "RC.CC.06",  id: "1Azuyxj2TNKLmNzqx6QvYCLHTlF9v7xr3CJkK0_mt0uI" },
  { label: "RC.CC.07",  id: "1o9WflLxWc2CzcMb_kbXVAq7aGCvfWDx-aVqKAkDsRR0" },
  { label: "RC.CC.08",  id: "1QEiNvG3e4qz9REdlro3O5_7oI26uwy92VwpHFabgCPM" },
  { label: "RC.CC.09",  id: "1UNmL2BFzyBM-MXShC5lpxaMOstnkLh3NO8lXJeQyK5o" },
  { label: "RC.CC.10",  id: "1OKBjSUd7rIdDkHs2fh6Jmp2vudXVcLjtBcq43r7J4CU" },
  { label: "RC.CC.11",  id: "1apbRKPoVq8OXEYfGviZXBRkMvGc-W9Rdy--9RwDXVwI" },
  { label: "RC.CC.13",  id: "1xCVOvIesYySTqYB9qbroVoJtCHhfgPd6Wo0xg5ceZq0" },
  { label: "RC.CC.14",  id: "16mBCHcPztf_YGDI_zqmU5idmzllhw40-rIpyleZgLI0" },
  { label: "RC.CC.17",  id: "1ZRXfyPBLpqDc0ycwpEG_nkhWd36kCT78calkszVeSvs" },
];

/** Copia la pestaña loteName del registro ccLabel al master
 *  con el nombre ccLabel (p.ej. "RC.CC.06")
 *  — paralelo a pullSheetToMaster() */
function pullCCSheetToMaster(ccLabel, loteName) {
  try {
    const src = CC_SOURCES.find(s => s.label === ccLabel);
    if (!src) return { success: false, error: "Fuente CC no configurada: " + ccLabel };

    const srcSS = SpreadsheetApp.openById(src.id);
    const sourceSheet = _getSheetByNameNorm_(srcSS, loteName);
    if (!sourceSheet) return { success: false, error: "La pestaña '" + loteName + "' no existe en " + ccLabel };

    const master = SpreadsheetApp.getActiveSpreadsheet();
    const existingMasterSheet = master.getSheetByName(ccLabel);
    const tempSheet = sourceSheet.copyTo(master);
    // "Copy of [loteName]" nunca colisiona con ccLabel → tmpName intermedio eliminado (−2 API calls/hoja)
    if (existingMasterSheet) {
      let targetIndex = null;
      try { targetIndex = existingMasterSheet.getIndex(); } catch (e) {}
      if (targetIndex !== null) {
        master.setActiveSheet(tempSheet);
        master.moveActiveSheet(targetIndex);
      }
      master.deleteSheet(existingMasterSheet);
    }

    try {
      tempSheet.setName(ccLabel);
    } catch (e) {
      return { success: false, error: "No se pudo renombrar a '" + ccLabel + "': " + e.message };
    }
    try { master.setActiveSheet(tempSheet); SpreadsheetApp.flush(); } catch (_e_) {}

    return { success: true, message: "'" + loteName + "' de " + ccLabel + " copiado al master." };
  } catch (e) {
    return { success: false, error: e.message || String(e) };
  }
}

/* =========================
   CONSOLIDACIÓN RC.CC — REGISTROS CON LOTE EN CELDA
   Para registros donde el nombre del lote NO está en el nombre de la pestaña
   sino en una celda específica dentro de cada hoja.
   Se apilan los bloques encontrados uno debajo del otro en una pestaña
   del master con el nombre del REGISTRO (ej: "RC.CC.02").
   ========================= */

/**
 * Escribe un bloque (srcSheet, rango) al destino dstSheet en writeRow.
 * Estrategia: copia srcSheet completa al master como hoja temporal (mismo SS),
 * luego opera intra-SS → DataValidation (checkboxes), bordes, merges y formatos
 * se copian con plena fidelidad, igual que pullSheetToMaster / pullCCSheetToMaster.
 *
 * Optimización de caché: si se pasa `ssCache` (Map de ssId → Sheet temporal ya copiada
 * en el master), la copia del SS externo se reutiliza entre bloques del mismo SS.
 * Esto evita N copyTo por cada hoja coincidente del mismo spreadsheet externo.
 *
 * @param {Map|null} ssCache - cache opcional { ssId → {tmpSS, sheets} } manejado externamente
 * @returns número de filas escritas
 */
function _escribirBloque_(srcSheet, srcStartRow, srcStartCol, srcNumRows, numCols,
                          dstSheet, writeRow, dstStartCol, copyWidths, ssCache) {
  // ── Obtener _tmpSh_ PRIMERO — convierte getMaxRows/Cols de cross-SS a intra-SS ──
  // Al mover la adquisición aquí, podemos usar _tmpSh_ (copia local en el mismo SS)
  // para las lecturas de dimensión, evitando 2 llamadas cross-SS por bloque.
  var master = dstSheet.getParent();
  var _srcSheetName_ = srcSheet.getName();
  var _srcSsId_ = null;
  try { _srcSsId_ = srcSheet.getParent().getId(); } catch(_e_) {}

  var _tmpSh_ = null;
  var _usedCache_ = false;
  if (ssCache && _srcSsId_ && ssCache.has(_srcSsId_)) {
    // Reutilizar hoja del SS externo ya copiado al master (mismo SS → intra-SS)
    var _cachedEntry_ = ssCache.get(_srcSsId_);
    try {
      _tmpSh_ = _cachedEntry_.sheets[_srcSheetName_] || null;
      if (_tmpSh_) _usedCache_ = true;
    } catch(_e_) { _tmpSh_ = null; }
  }
  if (!_tmpSh_) {
    try { _tmpSh_ = srcSheet.copyTo(master); } catch(_ce_) {}
  }

  // ── Clamp a dimensiones reales — usar _tmpSh_ (intra-SS) para evitar cross-SS ──
  var _dimSh_ = _tmpSh_ || srcSheet;
  var shMaxR = _dimSh_.getMaxRows();
  var shMaxC = _dimSh_.getMaxColumns();
  // Si srcNumRows / numCols llega null/undefined, leer desde _dimSh_ ya disponible
  // (intra-SS cuando _tmpSh_ existe → evita llamadas getLastRow/getLastColumn cross-SS)
  if (srcNumRows === null || srcNumRows === undefined) {
    try { srcNumRows = (_dimSh_.getLastRow() || 1); } catch(_lre_) { srcNumRows = shMaxR; }
  }
  if (numCols === null || numCols === undefined) {
    try { numCols = (_dimSh_.getLastColumn() || 1); } catch(_lce_) { numCols = shMaxC; }
  }
  var actualRows = Math.max(1, Math.min(srcNumRows, shMaxR - srcStartRow + 1));
  var actualCols = Math.max(1, Math.min(numCols,    shMaxC - srcStartCol + 1));

  // ── Expandir hoja destino si no tiene suficientes filas/columnas ─────────────
  var _dstMaxR_ = dstSheet.getMaxRows();
  var _dstMaxC_ = dstSheet.getMaxColumns();
  var _neededR_ = writeRow + actualRows - 1;
  var _neededC_ = dstStartCol + actualCols - 1;
  if (_neededR_ > _dstMaxR_) {
    try { dstSheet.insertRowsAfter(_dstMaxR_, _neededR_ - _dstMaxR_); } catch(_e_) {}
  }
  if (_neededC_ > _dstMaxC_) {
    try { dstSheet.insertColumnsAfter(_dstMaxC_, _neededC_ - _dstMaxC_); } catch(_e_) {}
  }

  var dstRange = dstSheet.getRange(writeRow, dstStartCol, actualRows, actualCols);
  try { dstRange.breakApart(); } catch(_e_) {}

  if (_tmpSh_) {
    var tmpRange = _tmpSh_.getRange(srcStartRow, srcStartCol, actualRows, actualCols);

    // Paso 1: Formato completo intra-SS (bordes, fondos, fuentes, merges)
    try {
      tmpRange.copyTo(dstRange, SpreadsheetApp.CopyPasteType.PASTE_FORMAT, false);
    } catch(_fe_) {
      try { dstRange.setBackgrounds(tmpRange.getBackgrounds());                   } catch(_e_) {}
      try { dstRange.setFontColors(tmpRange.getFontColors());                     } catch(_e_) {}
      try { dstRange.setFontWeights(tmpRange.getFontWeights());                   } catch(_e_) {}
      try { dstRange.setFontSizes(tmpRange.getFontSizes());                       } catch(_e_) {}
      try { dstRange.setFontFamilies(tmpRange.getFontFamilies());                 } catch(_e_) {}
      try { dstRange.setFontStyles(tmpRange.getFontStyles());                     } catch(_e_) {}
      try { dstRange.setHorizontalAlignments(tmpRange.getHorizontalAlignments()); } catch(_e_) {}
      try { dstRange.setVerticalAlignments(tmpRange.getVerticalAlignments());     } catch(_e_) {}
      try { dstRange.setWraps(tmpRange.getWraps());                               } catch(_e_) {}
      try { dstRange.setWrapStrategies(tmpRange.getWrapStrategies());             } catch(_e_) {}
    }
    // WrapStrategy explícito post-PASTE_FORMAT (OVERFLOW/WRAP/CLIP)
    try { dstRange.setWrapStrategies(tmpRange.getWrapStrategies()); } catch(_e_) {}

    // Paso 1b: DataValidation / checkboxes — intra-SS: funciona con plena fidelidad
    try {
      tmpRange.copyTo(dstRange, SpreadsheetApp.CopyPasteType.PASTE_DATA_VALIDATION, false);
    } catch(_dve_) {}

    // PASTE_FORMAT re-aplicó merges → soltar antes de setValues
    try { dstRange.breakApart(); } catch(_ba2_) {}

    // Paso 2: Valores con normalización texto→número (preserva leading zeros como texto)
    var _vals_;
    try { _vals_ = tmpRange.getValues(); } catch(_gve_) {}
    if (_vals_) {
      _vals_ = _normalizeValues_(_vals_);
      try { dstRange.setValues(_vals_); } catch(_sve_) {}
    }

    // Paso 3: Merges backup (PASTE_FORMAT los copió; este es el seguro)
    try {
      var merges = tmpRange.getMergedRanges();
      merges.forEach(function(mg) {
        var relR1 = mg.getRow()        - srcStartRow;
        var relC1 = mg.getColumn()     - srcStartCol;
        var relR2 = mg.getLastRow()    - srcStartRow;
        var relC2 = mg.getLastColumn() - srcStartCol;
        if (relR1 < 0 || relC1 < 0 || relR2 >= actualRows || relC2 >= actualCols) return;
        try {
          dstSheet.getRange(
            writeRow   + relR1, dstStartCol + relC1,
            relR2 - relR1 + 1,  relC2 - relC1 + 1
          ).merge();
        } catch(_me_) {}
      });
    } catch(_e_) {}

    // Paso 4: Restaurar bordes completos — breakApart() puede haber limpiado
    // bordes interiores y exteriores de celdas combinadas. Un segundo PASTE_FORMAT
    // los restaura sin tocar valores (ya escritos). La temp sigue existiendo → intra-SS.
    try {
      tmpRange.copyTo(dstRange, SpreadsheetApp.CopyPasteType.PASTE_FORMAT, false);
    } catch(_fe2_) {}
    // Restaurar wrap strategy (PASTE_FORMAT puede resetear OVERFLOW/WRAP/CLIP)
    try { dstRange.setWrapStrategies(tmpRange.getWrapStrategies()); } catch(_e_) {}

    // ── Anchos de columna: PASTE_COLUMN_WIDTHS (1 llamada intra-SS) ──────────────
    // Reemplaza N lecturas getColumnWidth + N escrituras setColumnWidth → 1 API call.
    if (copyWidths) {
      try {
        tmpRange.copyTo(dstRange, SpreadsheetApp.CopyPasteType.PASTE_COLUMN_WIDTHS, false);
      } catch(_cwe_) {
        // Fallback manual si PASTE_COLUMN_WIDTHS no esta disponible
        for (var _pcw_ = 0; _pcw_ < actualCols; _pcw_++) {
          try { dstSheet.setColumnWidth(dstStartCol + _pcw_, _tmpSh_.getColumnWidth(srcStartCol + _pcw_)); } catch(_e_) {}
        }
      }
    }

    // ── Alturas de fila: lectura 2-puntos + setRowHeights batch ──────────────────
    // Lee 1ra y ultima fila. Si iguales: formulario uniforme -> 1 llamada setRowHeights.
    // Si difieren: leer todas N -> agrupar consecutivas iguales -> setRowHeights por grupo.
    // Para plantillas FSSC uniformes: de N*2 llamadas -> 2-3 llamadas por bloque.
    var _firstH_ = 21;
    try { _firstH_ = _tmpSh_.getRowHeight(srcStartRow) || 21; } catch(_e_) {}
    var _lastH_ = _firstH_;
    if (actualRows > 1) {
      try { _lastH_ = _tmpSh_.getRowHeight(srcStartRow + actualRows - 1) || 21; } catch(_e_) {}
    }
    if (_firstH_ === _lastH_) {
      // Todas las filas tienen la misma altura -- 1 sola llamada API
      if (_firstH_ !== 21) {
        try { dstSheet.setRowHeights(writeRow, actualRows, _firstH_); } catch(_e_) {}
      }
    } else {
      // Alturas mixtas -- leer todas y aplicar en grupos consecutivos
      var _allH_ = [_firstH_];
      for (var _phi_ = 1; _phi_ < actualRows - 1; _phi_++) {
        try { _allH_.push(_tmpSh_.getRowHeight(srcStartRow + _phi_) || 21); } catch(_e_) { _allH_.push(21); }
      }
      _allH_.push(_lastH_);
      var _rhi_ = 0;
      while (_rhi_ < _allH_.length) {
        var _rh_ = _allH_[_rhi_] || 21;
        var _cnt_ = 1;
        while (_rhi_ + _cnt_ < _allH_.length && (_allH_[_rhi_ + _cnt_] || 21) === _rh_) _cnt_++;
        if (_rh_ !== 21) {
          try { dstSheet.setRowHeights(writeRow + _rhi_, _cnt_, _rh_); } catch(_e_) {}
        }
        _rhi_ += _cnt_;
      }
    }

    // Limpieza: eliminar hoja temporal solo si NO viene del cache
    // (las hojas del cache las elimina quien llama, al final del loop)
    if (!_usedCache_) {
      try { master.deleteSheet(_tmpSh_); } catch(_de_) {}
    }

  } else {
    // ── Fallback cross-SS (si copyTo del sheet entero fallo) ─────────────────────
    var srcRange = srcSheet.getRange(srcStartRow, srcStartCol, actualRows, actualCols);
    try {
      srcRange.copyTo(dstRange, SpreadsheetApp.CopyPasteType.PASTE_FORMAT, false);
    } catch(_fe_) {
      try { dstRange.setNumberFormats(srcRange.getNumberFormats());               } catch(_e_) {}
      try { dstRange.setBackgrounds(srcRange.getBackgrounds());                   } catch(_e_) {}
      try { dstRange.setFontColors(srcRange.getFontColors());                     } catch(_e_) {}
      try { dstRange.setFontWeights(srcRange.getFontWeights());                   } catch(_e_) {}
      try { dstRange.setFontSizes(srcRange.getFontSizes());                       } catch(_e_) {}
      try { dstRange.setFontFamilies(srcRange.getFontFamilies());                 } catch(_e_) {}
      try { dstRange.setFontStyles(srcRange.getFontStyles());                     } catch(_e_) {}
      try { dstRange.setHorizontalAlignments(srcRange.getHorizontalAlignments()); } catch(_e_) {}
      try { dstRange.setVerticalAlignments(srcRange.getVerticalAlignments());     } catch(_e_) {}
      try { dstRange.setWraps(srcRange.getWraps());                               } catch(_e_) {}
      try { dstRange.setWrapStrategies(srcRange.getWrapStrategies());             } catch(_e_) {}
    }
    try { dstRange.setWrapStrategies(srcRange.getWrapStrategies()); } catch(_e_) {}
    try { dstRange.breakApart(); } catch(_ba2_) {}
    var _vals2_;
    try { _vals2_ = srcRange.getValues(); } catch(_gve_) {}
    if (_vals2_) {
      _vals2_ = _normalizeValues_(_vals2_);
      try { dstRange.setValues(_vals2_); } catch(_sve_) {}
    }
    try {
      var merges2 = srcRange.getMergedRanges();
      merges2.forEach(function(mg) {
        var relR1 = mg.getRow()        - srcStartRow;
        var relC1 = mg.getColumn()     - srcStartCol;
        var relR2 = mg.getLastRow()    - srcStartRow;
        var relC2 = mg.getLastColumn() - srcStartCol;
        if (relR1 < 0 || relC1 < 0 || relR2 >= actualRows || relC2 >= actualCols) return;
        try {
          dstSheet.getRange(
            writeRow   + relR1, dstStartCol + relC1,
            relR2 - relR1 + 1,  relC2 - relC1 + 1
          ).merge();
        } catch(_me_) {}
      });
    } catch(_e_) {}
    // Fallback: anchos y alturas cross-SS
    if (copyWidths) {
      _copyColumnWidths_(srcSheet, dstSheet, srcStartCol, dstStartCol, actualCols);
    }
    for (var _rhi2_ = 0; _rhi2_ < actualRows; _rhi2_++) {
      try {
        var _rh2_ = srcSheet.getRowHeight(srcStartRow + _rhi2_) || 21;
        if (_rh2_ !== 21) dstSheet.setRowHeight(writeRow + _rhi2_, _rh2_);
      } catch(_e_) {}
    }
  }
  return actualRows;
}

/**
 * Prepara (o recrea) la pestaña destino en el master con masterTabName.
 * Devuelve la Sheet destino.
 */
function _prepararTabDestino_(master, masterTabName) {
  const existing = master.getSheetByName(masterTabName);
  if (existing) {
    existing.clear(); // clearContents + clearFormats en una sola llamada API (−1 call por pestaña)
    // Eliminar filas sobrantes del lote anterior para que no queden datos viejos
    // cuando el nuevo lote tiene menos filas. Se deja 1 fila mínima (Sheets lo exige).
    const maxRow = existing.getMaxRows();
    if (maxRow > 1) {
      try { existing.deleteRows(2, maxRow - 1); } catch(_e_) {}
    }
    try { existing.setRowHeight(1, 21); } catch(_rhe_) {} // reset fila sobrante a default
    return existing;
  }
  return master.insertSheet(masterTabName);
}

/**
 * Normaliza nombre de lote: quita &nbsp;, puntos, colapsa espacios, lowercase.
 * "RG. 01-CV" → "rg 01-cv" == "rg 01-cv"
 * Definida globalmente para que _consolidarPorNombreTab_ y _consolidarPorCelda_ la compartan.
 */
function _nLote_(s) {
  return String(s || "").replace(/\u00A0/g, " ").replace(/\./g, "").replace(/\s+/g, " ").trim().toLowerCase();
}

/**
 * Helpers para identificar el lote en RC.CC.05 (tabs con nombre "PLL N" o "PLLn LOTE").
 * Implementa la misma lógica que canonical_tab_name + pll_number + lote_by_range del scraper.
 */
function _canonicalLoteFromTabName_(tabName) {
  var n = String(tabName || '').toUpperCase().replace(/[^A-Z0-9\s]/g, ' ').replace(/\s+/g, ' ');
  var c = String(tabName || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (/\bRG\s*01\s*CV\b/.test(n) || c.indexOf('RG01CV') !== -1) return 'RG 01-CV';
  if (/\bRG\s*02\s*CV\b/.test(n) || c.indexOf('RG02CV') !== -1) return 'RG 02-CV';
  if (/\bRG\s*03\s*CV\b/.test(n) || c.indexOf('RG03CV') !== -1) return 'RG 03-CV';
  if (/\bRG\s*04\s*CV\b/.test(n) || c.indexOf('RG04CV') !== -1) return 'RG 04-CV';
  if (/\bDA\s*01\s*CV\b/.test(n) || c.indexOf('DA01CV') !== -1) return 'DA 01-CV';
  if (/\bBSI\s*01\b/.test(n)    || c.indexOf('BSI01')  !== -1) return 'BSI 01';
  if (/\bAA\s*01\s*26\b/.test(n)|| c.indexOf('AA0126') !== -1) return 'AA 01-26';
  if (/\bAA\s*02\s*26\b/.test(n)|| c.indexOf('AA0226') !== -1) return 'AA 02-26';
  if (/\bAA\s*03\s*26\b/.test(n)|| c.indexOf('AA0326') !== -1) return 'AA 03-26';
  if (/\bFV\s*01\s*CV\b/.test(n) || c.indexOf('FV01CV') !== -1) return 'FV 01-CV';
  return null;
}

function _pllNumber_(tabName) {
  var m = String(tabName || '').match(/PLL\s*0*(\d+)/i);
  if (!m) m = String(tabName || '').match(/^(\d+)$/);
  return m ? parseInt(m[1], 10) : null;
}

function _loteByPllRange_(num) {
  // Rango según la distribución actual de lotes en RC.CC.05 y RC.CC.11
  if (num <= 8)  return 'RG 01-CV';
  if (num <= 14) return 'RG 02-CV';
  if (num <= 21) return 'BSI 01';
  if (num <= 28) return 'DA 01-CV';
  return null; // PLLs 29+ sin identificador → omitir
}

/**
 * Consolidación híbrida para RC.CC.05 (tabs numéricos "PLL N" con lote
 * embebido en nombre ó determinado por rango numérico).
 * Usa _canonicalLoteFromTabName_ primero; si falla, usa _loteByPllRange_.
 */
function _consolidarPorNombreTab_(srcSS, loteName, dstSheet, state, fixedRows, fixedCols, maxTabIndex) {
  var loteNorm = _nLote_(loteName);
  if (!state.matched) state.matched = 0;
  var sheets = srcSS.getSheets();

  // ── Caché de SS externo: copiar TODAS las hojas coincidentes de una vez ───────
  // Primero identificamos cuáles hojas coinciden, luego las copiamos de una sola
  // vez al master. Así evitamos N copyTo independientes por el mismo SS externo.
  var master = dstSheet.getParent();
  var ssCache = (state._ssCache_ = state._ssCache_ || new Map());
  var srcSsId = null;
  try { srcSsId = srcSS.getId(); } catch(_e_) {}

  // Pre-identificar hojas coincidentes para saber si necesitamos precachear
  var coincidentes = [];
  sheets.forEach(function(sh, idx) {
    var tabIndex = idx + 1;
    var tabName = sh.getName();
    var canonical = _canonicalLoteFromTabName_(tabName);
    if (!canonical) {
      var pllNum = _pllNumber_(tabName);
      if (pllNum !== null) canonical = _loteByPllRange_(pllNum);
    }
    if (!canonical || _nLote_(canonical) !== loteNorm) return;
    coincidentes.push({ sh: sh, idx: idx, tabIndex: tabIndex, tabName: tabName });
  });

  // Si hay más de 1 coincidencia y no está en caché, precachear TODO el SS externo
  // de una sola vez usando copyTo de cada hoja coincidente al master
  if (coincidentes.length > 1 && srcSsId && !ssCache.has(srcSsId)) {
    var sheetMap = {};
    coincidentes.forEach(function(item) {
      try {
        var localCopy = item.sh.copyTo(master);
        try { localCopy.setName('__ssc__' + srcSsId.slice(-6) + '__' + item.tabName.slice(0, 20)); } catch(_e_) {}
        sheetMap[item.tabName] = localCopy;
      } catch(_e_) {}
    });
    ssCache.set(srcSsId, { sheets: sheetMap });
  }

  coincidentes.forEach(function(item) {
    var sh = item.sh;
    var tabIndex = item.tabIndex;
    // Usar dims fijas si se pasaron y la pestaña está dentro del límite (o sin límite)
    var useFixed = (fixedRows !== null && fixedRows !== undefined) &&
                   (maxTabIndex === null || maxTabIndex === undefined || tabIndex <= maxTabIndex);
    var lastRow = useFixed ? fixedRows : null;
    var lastCol = (fixedCols !== null && fixedCols !== undefined && useFixed) ? fixedCols : null;
    var wrote = _escribirBloque_(sh, 1, 1, lastRow, lastCol,
                                dstSheet, state.writeRow, 1, !state.widthsCopied, ssCache);
    if (!state.widthsCopied) state.widthsCopied = true;
    state.writeRow += wrote;
    state.matched++;
    // Navegar a la hoja destino después de cada bloque escrito (live-view A2a / A2b)
    try { master.setActiveSheet(dstSheet); SpreadsheetApp.flush(); } catch(_e_) {}
  });

  // Limpiar hojas temporales del caché creadas en este llamado
  if (srcSsId && ssCache.has(srcSsId)) {
    var entry = ssCache.get(srcSsId);
    Object.keys(entry.sheets).forEach(function(k) {
      try { master.deleteSheet(entry.sheets[k]); } catch(_e_) {}
    });
    ssCache.delete(srcSsId);
  }
}

/**
 * Lee en UNA sola llamada HTTP el valor de `rangeFn` de TODAS las hojas del SS,
 * usando el Advanced Google Sheets Service (Sheets API v4).
 * Devuelve null si el servicio no está habilitado o falla → fallback hoja a hoja.
 *
 * Para habilitarlo: Apps Script → Servicios → "Google Sheets API" → Añadir.
 *
 * @param {string}          ssId    - ID del spreadsheet
 * @param {Sheet[]}         sheets  - hojas del SS ya abierto
 * @param {string|function} rangeFn - celda/rango fijo "C7" o función (sh,i)=>rngStr
 * @returns {ValueRange[]|null} array paralelo a sheets, o null si no disponible
 */
function _batchGetAllCells_(ssId, sheets, rangeFn) {
  if (typeof Sheets === 'undefined' || !Sheets || !Sheets.Spreadsheets || !Sheets.Spreadsheets.Values) {
    return null; // Advanced Sheets API no habilitada → fallback por hoja
  }
  try {
    const ranges = sheets.map((sh, i) => {
      const r = (typeof rangeFn === 'function') ? rangeFn(sh, i) : rangeFn;
      return "'" + sh.getName().replace(/'/g, "\\'") + "'!" + r;
    });
    const res = Sheets.Spreadsheets.Values.batchGet(ssId, {
      ranges: ranges,
      valueRenderOption: 'FORMATTED_VALUE'
    });
    return (res && res.valueRanges) ? res.valueRanges : null;
  } catch(e) {
    return null; // Error inesperado → fallback individual
  }
}

/**
 * Consolidación genérica: para una fuente CC dada, recorre todas sus hojas,
 * lee loteCell (ej: "C7") y si su valor normalizado == loteName, copia el bloque.
 * Para RC.CC.11: hojas 1–21 → celda D4 / A1:Y27; hojas 22+ → tab name (copyTo).
 *
 * @param {SpreadsheetApp.Spreadsheet} srcSS   - sheet externo abierto
 * @param {string}  ccLabel      - "RC.CC.02", etc.
 * @param {string}  loteName     - nombre del lote a buscar
 * @param {string}  loteCell     - celda donde leer el lote (ej: "C7")
 * @param {number}  srcStartRow  - 1
 * @param {number}  srcStartCol  - 1
 * @param {number}  numCols      - nro de columnas del bloque
 * @param {number|null} fixedRows - nro fijo de filas; null = variable (última fila con datos en col A)
 * @param {SpreadsheetApp.Sheet} dstSheet - hoja destino en el master
 * @param {Object}  state        - { writeRow, widthsCopied } — modificado en lugar
 * @param {number}  maxTabIndex  - índice máximo de pestaña del grupo (para RC.CC.11: 21)
 *                                 null = sin límite
 * @param {function|null} fallbackFn - si la hoja supera maxTabIndex, llamar esta función
 */
function _consolidarPorCelda_(srcSS, ccLabel, loteName, loteCell,
                               srcStartRow, srcStartCol, numCols, fixedRows,
                               dstSheet, state, maxTabIndex, fallbackFn) {
  const sheets = srcSS.getSheets();
  const loteNorm = _nLote_(loteName);
  if (!state.matched) state.matched = 0;  // contador de hojas que coincidieron

  // ── Caché de SS externo: igual que en _consolidarPorNombreTab_ ─────────────
  const master = dstSheet.getParent();
  const ssCache = (state._ssCache_ = state._ssCache_ || new Map());
  let srcSsId = null;
  try { srcSsId = srcSS.getId(); } catch(_e_) {}

  // ── Batch: 1 HTTP call para leer la celda del lote de TODAS las hojas ────────
  // Si Advanced Sheets Service está activo → _batchGetAllCells_ devuelve array
  // paralelo a sheets[]. Si no → null → fallback al getDisplayValue() individual.
  const _batchVals_ = _batchGetAllCells_(srcSsId, sheets, loteCell);

  // Primero identificar todas las hojas coincidentes (lectura de celda, sin copyTo aún)
  const coincidentes = [];
  sheets.forEach((sh, idx) => {
    const tabIndex = idx + 1;
    if (maxTabIndex !== null && tabIndex > maxTabIndex) {
      if (fallbackFn) fallbackFn(sh, tabIndex);
      return;
    }
    let cellVal = "";
    if (_batchVals_) {
      // Batch disponible: sin llamada cross-SS adicional
      cellVal = String((((_batchVals_[idx] || {}).values || [['']])[0] || [''])[0] || '');
    } else {
      try { cellVal = String(sh.getRange(loteCell).getDisplayValue()); } catch(e) { return; }
    }
    if (_nLote_(cellVal) !== loteNorm) return;
    coincidentes.push({ sh, tabIndex });
  });

  // Precachear si hay más de 1 coincidencia
  if (coincidentes.length > 1 && srcSsId && !ssCache.has(srcSsId)) {
    const sheetMap = {};
    coincidentes.forEach(item => {
      try {
        const localCopy = item.sh.copyTo(master);
        const sname = item.sh.getName();
        try { localCopy.setName('__ssc__' + srcSsId.slice(-6) + '__' + sname.slice(0, 20)); } catch(_e_) {}
        sheetMap[sname] = localCopy;
      } catch(_e_) {}
    });
    ssCache.set(srcSsId, { sheets: sheetMap });
  }

  coincidentes.forEach(item => {
    const sh = item.sh;
    state.matched++;
    const numRows = (fixedRows !== null) ? fixedRows : null;
    const resolvedCols = (numCols === null) ? null : numCols;
    const wrote = _escribirBloque_(
      sh, srcStartRow, srcStartCol, numRows, resolvedCols,
      dstSheet, state.writeRow, 1, !state.widthsCopied, ssCache
    );
    if (!state.widthsCopied) state.widthsCopied = true;
    state.writeRow += wrote;
    // Navegar a la hoja destino después de cada bloque escrito (live-view B2)
    try { master.setActiveSheet(dstSheet); SpreadsheetApp.flush(); } catch(_e_) {}
  });

  // Limpiar hojas temporales del caché creadas en este llamado
  if (srcSsId && ssCache.has(srcSsId)) {
    const entry = ssCache.get(srcSsId);
    Object.keys(entry.sheets).forEach(k => {
      try { master.deleteSheet(entry.sheets[k]); } catch(_e_) {}
    });
    ssCache.delete(srcSsId);
  }
}

/**
 * DIAGNÓSTICO — ejecutar manualmente desde el editor de Apps Script:
 *   1. Abre https://script.google.com → abre este proyecto
 *   2. Pon el nombre del lote en la línea `loteName = ...` abajo
 *   3. Run → diagnosticarCCGrupo2
 *   4. Ver resultado en Apps Script → Executions → View log
 *
 * Muestra cada hoja de cada fuente CC grupo 2, el valor que encontró
 * en la celda de lote correspondiente y si coincide o no con el lote buscado.
 */
function diagnosticarCCGrupo2(loteName) {
  if (!loteName) {
    // ← Pon aquí el nombre exacto del lote tal como aparece en el dropdown:
    loteName = "PON_AQUI_EL_NOMBRE_DEL_LOTE";
  }
  const loteNorm = _nLote_(loteName);
  const out = [
    "==============================",
    "DIAGNÓSTICO CC GRUPO 2",
    "Lote buscado :  '" + loteName + "'",
    "Normalizado  :  '" + loteNorm + "'",
    "==============================", ""
  ];

  const configs = [
    { label: "RC.CC.02", loteCell: "C7" },
    // RC.CC.04/05/11 se identifican por nombre de pestaña (_consolidarPorNombreTab_ en Paso A)
    // → no aplica diagnóstico por celda para estos registros
    { label: "RC.CC.13", loteCell: "D9" },
  ];

  configs.forEach(function(cfg) {
    const src = CC_SOURCES.find(function(s) { return s.label === cfg.label; });
    if (!src) { out.push("--- " + cfg.label + ": no está en CC_SOURCES ---\n"); return; }
    out.push("--- " + cfg.label + " (lote en celda " + cfg.loteCell + ") ---");
    try {
      const ss = SpreadsheetApp.openById(src.id);
      var matches = 0;
      ss.getSheets().forEach(function(sh, i) {
        try {
          var raw   = sh.getRange(cfg.loteCell).getDisplayValue();
          var norm  = String(raw).replace(/\u00A0/g, " ").trim();
          var hit   = _nLote_(raw) === loteNorm ? "  ← COINCIDE" : "";
          if (hit) matches++;
          out.push("  [" + (i+1) + "] \"" + sh.getName() + "\"  =>  '" + norm + "'" + hit);
        } catch(e) {
          out.push("  [" + (i+1) + "] \"" + sh.getName() + "\"  =>  ERROR: " + e.message);
        }
      });
      out.push("  → Coincidencias: " + matches + "\n");
    } catch(e) {
      out.push("  ERROR abriendo " + cfg.label + ": " + e.message + "\n");
    }
  });

  // RC.CC.07 ya está en Grupo 1 (copyTo por nombre de pestaña en pullLotePasoA1)
  // → no requiere diagnóstico de consolida aquí

  const report = out.join("\n");
  Logger.log(report);
  return report;
}

// ── Informe de jalada: abre modal SOBRE la hoja de Sheets ─────────────────────
function mostrarInformeJalada(lote, resultsJson) {
  const results = JSON.parse(resultsJson);

  // Clasificar resultados
  const okPD = [], okCC = [], warn = [], err = [];
  results.forEach(function(r) {
    if (!r.ok) {
      err.push(r);
    } else if (r.message && r.message.indexOf('Sin coincidencias') !== -1) {
      warn.push(r);
    } else if (r.label && r.label.indexOf('RC.PD') !== -1) {
      okPD.push(r);
    } else {
      okCC.push(r);
    }
  });

  function esc(s) {
    return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  }

  function box(cls, icon, title, items, emptyMsg, showMsg) {
    var h = '<div class="rp-box">';
    h += '<div class="rp-hdr ' + cls + '">' + icon + ' ' + title + ' (' + items.length + ')</div>';
    h += '<div class="rp-body ' + cls + '">';
    if (items.length === 0) {
      h += '<div class="rp-item rp-empty">' + emptyMsg + '</div>';
    } else {
      items.forEach(function(r) {
        var msg = showMsg ? ('<br><span class="rp-sub">' + esc(r.message) + '</span>') : '';
        h += '<div class="rp-item"><b>' + esc(r.label) + '</b>' + msg + '</div>';
      });
    }
    h += '</div></div>';
    return h;
  }

  var body = '<div class="rp-title">\uD83D\uDCCB Informe \u2014 &ldquo;' + esc(lote) + '&rdquo;</div>';
  body += '<div class="rp-grid">';
  body += box('ok',   '\u2705', 'RC.PD jalados',     okPD, 'Ninguno encontrado',       true);
  body += box('ok',   '\u2705', 'RC.CC jalados',     okCC, 'Ninguno encontrado',       true);
  body += '<div class="rp-col-right">';
  body += box('warn', '\u26A0\uFE0F', 'Sin coincidencias', warn, 'Todos con coincidencia \u2713', false);
  body += box('err',  '\u274C', 'Errores',           err,  'Sin errores \u2713',        true);
  body += '</div></div>';

  var css = '<style>' +
    'body{font-family:Arial,sans-serif;font-size:12px;margin:12px;padding:0}' +
    '.rp-title{font-weight:700;font-size:13px;margin-bottom:10px;color:#333;' +
      'padding:6px 8px;background:#f1f3f4;border-radius:6px;text-align:center}' +
    '.rp-grid{display:flex;gap:6px;align-items:stretch;height:calc(100vh - 60px)}' +
    '.rp-box{border-radius:6px;overflow:hidden;border:1px solid #ddd;' +
      'display:flex;flex-direction:column}' +
    '.rp-grid > .rp-box{flex:1}' +
    '.rp-col-right{flex:1;display:flex;flex-direction:column;gap:6px}' +
    '.rp-col-right .rp-box{flex:1;min-height:0}' +
    '.rp-hdr{padding:5px 7px;font-weight:700;font-size:11px;text-align:center}' +
    '.rp-hdr.ok{background:#34a853;color:#fff}' +
    '.rp-hdr.warn{background:#f9ab00;color:#fff}' +
    '.rp-hdr.err{background:#d93025;color:#fff}' +
    '.rp-body{padding:5px 7px 7px;flex:1;overflow-y:auto}' +
    '.rp-body.ok{background:#e6f4ea}' +
    '.rp-body.warn{background:#fef9e7}' +
    '.rp-body.err{background:#fce8e6}' +
    '.rp-item{padding:2px 0;line-height:1.45}' +
    '.rp-item b{color:#222}' +
    '.rp-empty{color:#aaa;font-style:italic;font-size:11px}' +
    '.rp-sub{color:#555;font-size:10px}' +
    '</style>';

  var html = HtmlService.createHtmlOutput(css + body)
    .setWidth(640)
    .setHeight(420);

  SpreadsheetApp.getUi().showModalDialog(html, 'Informe de jalada \u2014 ' + lote);
}


function _getReportSheetByPrefix_(master, sName) {
  if (!sName) return null;
  const match = sName.match(/^(RC\.TR\.\d+)/i);
  if (!match) return master.getSheetByName(sName);
  
  const prefix = match[1].toUpperCase();
  const sheets = master.getSheets();
  for (let i = 0; i < sheets.length; i++) {
    const name = sheets[i].getName().trim().toUpperCase().replace(/\u00A0/g, " ");
    if (name.indexOf(prefix) === 0) {
      return sheets[i];
    }
  }
  return null;
}


function _a1ToCoords_(a1) {
  var cleaned = a1.replace(/\$/g, "").split(":")[0];
  var match = cleaned.match(/^([A-Z]+)(\d+)$/i);
  if (!match) return { row: 1, col: 1 };
  
  var colStr = match[1].toUpperCase();
  var row = parseInt(match[2], 10);
  
  var col = 0;
  for (var i = 0; i < colStr.length; i++) {
    col = col * 26 + (colStr.charCodeAt(i) - 64);
  }
  return { row: row, col: col };
}


function restaurarFormulasInformes() {
  const master = SpreadsheetApp.getActiveSpreadsheet();
  let totalRestored = 0;
  
  Object.keys(REPORT_FORMULAS_DATA).forEach(function(sName) {
    const sheet = _getReportSheetByPrefix_(master, sName);
    if (!sheet) {
      Logger.log("Hoja de informe no encontrada para restauración: " + sName);
      return;
    }
    
    // Normalizar el nombre de la hoja si tiene espacios o diferencias
    if (sheet.getName() !== sName) {
      try {
        sheet.setName(sName);
        Logger.log("Hoja de informe renombrada a nombre limpio: " + sName);
      } catch(e) {
        Logger.log("No se pudo renombrar " + sheet.getName() + " a " + sName + ": " + e.message);
      }
    }
    
    const items = REPORT_FORMULAS_DATA[sName];
    if (items.length === 0) return;
    
    // Convertir celdas A1 a coordenadas y agrupar por columna
    const colGroups = {};
    items.forEach(function(item) {
      const coords = _a1ToCoords_(item.cell);
      if (!colGroups[coords.col]) {
        colGroups[coords.col] = [];
      }
      colGroups[coords.col].push({ row: coords.row, formula: item.formula });
    });
    
    // Para cada columna, agrupar las filas contiguas en segmentos
    Object.keys(colGroups).forEach(function(colStr) {
      const col = parseInt(colStr, 10);
      const rowItems = colGroups[col];
      
      // Ordenar por fila
      rowItems.sort(function(a, b) { return a.row - b.row; });
      
      const segments = [];
      let currentSeg = [rowItems[0]];
      
      for (let i = 1; i < rowItems.length; i++) {
        const prevItem = rowItems[i - 1];
        const currItem = rowItems[i];
        if (currItem.row === prevItem.row + 1) {
          currentSeg.push(currItem);
        } else {
          segments.push(currentSeg);
          currentSeg = [currItem];
        }
      }
      segments.push(currentSeg);
      
      // Escribir cada segmento de fórmulas en lote
      segments.forEach(function(seg) {
        const startRow = seg[0].row;
        const numRows = seg.length;
        
        // Asegurar tamaño de la hoja
        const currentMaxRows = sheet.getMaxRows();
        const currentMaxCols = sheet.getMaxColumns();
        if (currentMaxRows < startRow + numRows - 1) {
          try { sheet.insertRowsAfter(currentMaxRows, (startRow + numRows - 1) - currentMaxRows); } catch(e) {}
        }
        if (currentMaxCols < col) {
          try { sheet.insertColumnsAfter(currentMaxCols, col - currentMaxCols); } catch(e) {}
        }
        
        // Construir matriz de fórmulas de 2D (numRows x 1)
        const segmentFormulas = [];
        seg.forEach(function(cellItem) {
          segmentFormulas.push([cellItem.formula]);
        });
        
        // Escribir las fórmulas
        try {
          const range = sheet.getRange(startRow, col, numRows, 1);
          range.setFormulas(segmentFormulas);
          totalRestored += numRows;
        } catch(e) {
          Logger.log("Error al escribir rango de fórmulas en " + sName + " (Col " + col + ", Fila " + startRow + "): " + e.message);
        }
      });
    });
  });
  
  return { success: true, count: totalRestored };
}


const REPORT_FORMULAS_DATA = {
  "RC.TR.01": [
    { cell: "L10", formula: "=+RC.PD.12!U8" },
    { cell: "L11", formula: "=+RC.PD.12!G8" },
  ],
  "RC.TR.02 PRODUCCION": [
    { cell: "G10", formula: "=+RC.PD.11!D22" },
    { cell: "J10", formula: "=+RC.PD.12!U8" },
    { cell: "N10", formula: "=+RC.PD.12!G8" },
    { cell: "C14", formula: "=+RC.PD.02!A46" },
    { cell: "D14", formula: "=RC.PD.02!$B$46" },
    { cell: "E14", formula: "=+RC.PD.02!C46" },
    { cell: "I14", formula: "=+RC.PD.02!H46" },
    { cell: "J14", formula: "=+RC.PD.02!I46" },
    { cell: "K14", formula: "=+RC.PD.02!J46" },
    { cell: "M14", formula: "=+RC.PD.02!K46" },
    { cell: "N14", formula: "=+RC.PD.02!L46" },
    { cell: "C15", formula: "=+RC.PD.02!A47" },
    { cell: "D15", formula: "=RC.PD.02!$B$46" },
    { cell: "E15", formula: "=+RC.PD.02!C47" },
    { cell: "I15", formula: "=+RC.PD.02!H47" },
    { cell: "J15", formula: "=+RC.PD.02!I47" },
    { cell: "K15", formula: "=+RC.PD.02!J47" },
    { cell: "M15", formula: "=+RC.PD.02!K47" },
    { cell: "N15", formula: "=+RC.PD.02!L47" },
    { cell: "C16", formula: "=+RC.PD.02!A48" },
    { cell: "D16", formula: "=RC.PD.02!$B$46" },
    { cell: "E16", formula: "=+RC.PD.02!C48" },
    { cell: "I16", formula: "=+RC.PD.02!H48" },
    { cell: "J16", formula: "=+RC.PD.02!I48" },
    { cell: "K16", formula: "=+RC.PD.02!J48" },
    { cell: "M16", formula: "=+RC.PD.02!K48" },
    { cell: "N16", formula: "=+RC.PD.02!L48" },
    { cell: "C17", formula: "=+RC.PD.02!A49" },
    { cell: "D17", formula: "=RC.PD.02!$B$46" },
    { cell: "E17", formula: "=+RC.PD.02!C49" },
    { cell: "I17", formula: "=+RC.PD.02!H49" },
    { cell: "J17", formula: "=+RC.PD.02!I49" },
    { cell: "K17", formula: "=+RC.PD.02!J49" },
    { cell: "M17", formula: "=+RC.PD.02!K49" },
    { cell: "N17", formula: "=+RC.PD.02!L49" },
    { cell: "C18", formula: "=+RC.PD.02!A50" },
    { cell: "D18", formula: "=RC.PD.02!$B$46" },
    { cell: "E18", formula: "=+RC.PD.02!C50" },
    { cell: "I18", formula: "=+RC.PD.02!H50" },
    { cell: "J18", formula: "=+RC.PD.02!I50" },
    { cell: "K18", formula: "=+RC.PD.02!J50" },
    { cell: "M18", formula: "=+RC.PD.02!K50" },
    { cell: "N18", formula: "=+RC.PD.02!L50" },
    { cell: "C19", formula: "=+RC.PD.02!A51" },
    { cell: "D19", formula: "=RC.PD.02!$B$46" },
    { cell: "E19", formula: "=+RC.PD.02!C51" },
    { cell: "I19", formula: "=+RC.PD.02!H51" },
    { cell: "J19", formula: "=+RC.PD.02!I51" },
    { cell: "K19", formula: "=+RC.PD.02!J51" },
    { cell: "M19", formula: "=+RC.PD.02!K51" },
    { cell: "N19", formula: "=+RC.PD.02!L51" },
    { cell: "C20", formula: "=+RC.PD.02!A52" },
    { cell: "D20", formula: "=RC.PD.02!$B$46" },
    { cell: "E20", formula: "=+RC.PD.02!C52" },
    { cell: "I20", formula: "=+RC.PD.02!H52" },
    { cell: "J20", formula: "=+RC.PD.02!I52" },
    { cell: "K20", formula: "=+RC.PD.02!J52" },
    { cell: "M20", formula: "=+RC.PD.02!K52" },
    { cell: "N20", formula: "=+RC.PD.02!L52" },
    { cell: "C21", formula: "=+RC.PD.02!A53" },
    { cell: "D21", formula: "=RC.PD.02!$B$46" },
    { cell: "E21", formula: "=+RC.PD.02!C53" },
    { cell: "I21", formula: "=+RC.PD.02!H53" },
    { cell: "J21", formula: "=+RC.PD.02!I53" },
    { cell: "K21", formula: "=+RC.PD.02!J53" },
    { cell: "M21", formula: "=+RC.PD.02!K53" },
    { cell: "N21", formula: "=+RC.PD.02!L53" },
    { cell: "K22", formula: "=SUM(K14:K21)" },
    { cell: "N22", formula: "=SUM(N14:N21)" },
    { cell: "E27", formula: "=+K22" },
    { cell: "I29", formula: "=+D69" },
    { cell: "C30", formula: "=+'RC.PD.03'!B16" },
    { cell: "E30", formula: "=+'RC.PD.03'!Q16" },
    { cell: "H30", formula: "=+RC.PD.08!F11" },
    { cell: "I30", formula: "=+D70" },
    { cell: "J30", formula: "=+RC.PD.08!E14" },
    { cell: "C31", formula: "=+'RC.PD.03'!B17" },
    { cell: "E31", formula: "=+'RC.PD.03'!Q17" },
    { cell: "H31", formula: "=+RC.PD.08!F38" },
    { cell: "I31", formula: "=+D71" },
    { cell: "J31", formula: "=+RC.PD.08!E40" },
    { cell: "C32", formula: "=+'RC.PD.03'!B18" },
    { cell: "E32", formula: "=+'RC.PD.03'!Q18" },
    { cell: "H32", formula: "=+RC.PD.08!F62" },
    { cell: "I32", formula: "=+D72" },
    { cell: "J32", formula: "=+RC.PD.08!E65" },
    { cell: "C33", formula: "=+'RC.PD.03'!B19" },
    { cell: "E33", formula: "=+'RC.PD.03'!Q19" },
    { cell: "H33", formula: "=+RC.PD.08!F89" },
    { cell: "I33", formula: "=+D73" },
    { cell: "J33", formula: "=+RC.PD.08!E91" },
    { cell: "C34", formula: "=+'RC.PD.03'!B20" },
    { cell: "E34", formula: "=+'RC.PD.03'!Q20" },
    { cell: "H34", formula: "=+RC.PD.08!F114" },
    { cell: "I34", formula: "=+D74" },
    { cell: "J34", formula: "=+RC.PD.08!E116" },
    { cell: "C35", formula: "=+'RC.PD.03'!B21" },
    { cell: "E35", formula: "=+'RC.PD.03'!Q21" },
    { cell: "H35", formula: "=+RC.PD.08!F139" },
    { cell: "I35", formula: "=+D75" },
    { cell: "J35", formula: "=+RC.PD.08!E141" },
    { cell: "D36", formula: "=+E30+E31+E32+E33+E34+E35" },
    { cell: "F36", formula: "=+K22-D36" },
    { cell: "H36", formula: "=+RC.PD.08!F165" },
    { cell: "I36", formula: "=+D76" },
    { cell: "J36", formula: "=+RC.PD.08!E167" },
    { cell: "H37", formula: "=+RC.PD.08!C188" },
    { cell: "I37", formula: "=+D77" },
    { cell: "J37", formula: "=+RC.PD.08!E190" },
    { cell: "J38", formula: "=SUM(J30:J37)" },
    { cell: "J39", formula: "=+E78-J38" },
    { cell: "I42", formula: "=+I29" },
    { cell: "H43", formula: "=+H30" },
    { cell: "I43", formula: "=+I30" },
    { cell: "J43", formula: "=+RC.PD.08!K19+RC.PD.08!K25" },
    { cell: "C44", formula: "=+RC.PD.05!F31" },
    { cell: "E44", formula: "=+RC.PD.05!X31+RC.PD.05!X32+RC.PD.05!X33" },
    { cell: "H44", formula: "=+H31" },
    { cell: "I44", formula: "=+I31" },
    { cell: "J44", formula: "=+RC.PD.08!K44+RC.PD.08!K50" },
    { cell: "C45", formula: "=+RC.PD.05!F34" },
    { cell: "E45", formula: "=+RC.PD.05!X34+RC.PD.05!X35+RC.PD.05!X36" },
    { cell: "H45", formula: "=+H32" },
    { cell: "I45", formula: "=+I32" },
    { cell: "J45", formula: "=+RC.PD.08!K69+RC.PD.08!K75" },
    { cell: "C46", formula: "=+RC.PD.05!F37" },
    { cell: "E46", formula: "=+RC.PD.05!X37+RC.PD.05!X38+RC.PD.05!X39" },
    { cell: "H46", formula: "=+H33" },
    { cell: "I46", formula: "=+I33" },
    { cell: "J46", formula: "=+RC.PD.08!K95+RC.PD.08!K101" },
    { cell: "C47", formula: "=+RC.PD.05!F40" },
    { cell: "E47", formula: "=+RC.PD.05!X40+RC.PD.05!X41+RC.PD.05!X42" },
    { cell: "H47", formula: "=+H34" },
    { cell: "I47", formula: "=+I34" },
    { cell: "J47", formula: "=+RC.PD.08!K120+RC.PD.08!K126" },
    { cell: "C48", formula: "=+RC.PD.05!F43" },
    { cell: "E48", formula: "=+RC.PD.05!X43+RC.PD.05!X44+RC.PD.05!X45" },
    { cell: "H48", formula: "=+H35" },
    { cell: "I48", formula: "=+I35" },
    { cell: "J48", formula: "=+RC.PD.08!K145+RC.PD.08!K151" },
    { cell: "C49", formula: "=+RC.PD.05!F46" },
    { cell: "E49", formula: "=+RC.PD.05!X46+RC.PD.05!X57+RC.PD.05!X58" },
    { cell: "H49", formula: "=+H36" },
    { cell: "I49", formula: "=+I36" },
    { cell: "J49", formula: "=+RC.PD.08!K171+RC.PD.08!K177" },
    { cell: "E50", formula: "=SUM(E44:E49)" },
    { cell: "H50", formula: "=+H37" },
    { cell: "I50", formula: "=+I37" },
    { cell: "J50", formula: "=+RC.PD.08!K194+RC.PD.08!K200" },
    { cell: "J51", formula: "=SUM(J43:J50)" },
    { cell: "K51", formula: "=+J51*100/J38" },
    { cell: "J52", formula: "=+J38-J51" },
    { cell: "K52", formula: "=+J52*100/J38" },
    { cell: "I55", formula: "=+I42" },
    { cell: "C56", formula: "=+RC.PD.07!B44" },
    { cell: "E56", formula: "=+RC.PD.07!G44" },
    { cell: "H56", formula: "=RC.PD.09!C13" },
    { cell: "I56", formula: "=+I43" },
    { cell: "J56", formula: "=RC.PD.09!C47" },
    { cell: "C57", formula: "=+RC.PD.07!B45" },
    { cell: "E57", formula: "=+RC.PD.07!G45" },
    { cell: "H57", formula: "=RC.PD.09!K13" },
    { cell: "I57", formula: "=+I44" },
    { cell: "J57", formula: "=RC.PD.09!I47" },
    { cell: "C58", formula: "=+RC.PD.07!B46" },
    { cell: "E58", formula: "=+RC.PD.07!G46" },
    { cell: "H58", formula: "=RC.PD.09!C66" },
    { cell: "I58", formula: "=+I45" },
    { cell: "J58", formula: "=RC.PD.09!C100" },
    { cell: "C59", formula: "=+RC.PD.07!B47" },
    { cell: "E59", formula: "=+RC.PD.07!G47" },
    { cell: "H59", formula: "=RC.PD.09!K66" },
    { cell: "I59", formula: "=+I46" },
    { cell: "J59", formula: "=RC.PD.09!I100" },
    { cell: "C60", formula: "=+RC.PD.07!B48" },
    { cell: "E60", formula: "=+RC.PD.07!G48" },
    { cell: "H60", formula: "=RC.PD.09!C119" },
    { cell: "I60", formula: "=+I47" },
    { cell: "J60", formula: "=RC.PD.09!C153" },
    { cell: "C61", formula: "=+RC.PD.06!O82" },
    { cell: "E61", formula: "=+RC.PD.06!X85+RC.PD.06!X86+RC.PD.06!X87+RC.PD.06!X88" },
    { cell: "H61", formula: "=RC.PD.09!K119" },
    { cell: "I61", formula: "=+I48" },
    { cell: "J61", formula: "=RC.PD.09!I153" },
    { cell: "E62", formula: "=SUM(E56:E61)" },
    { cell: "H62", formula: "=RC.PD.09!C172" },
    { cell: "I62", formula: "=+I49" },
    { cell: "J62", formula: "=RC.PD.09!C206" },
    { cell: "F63", formula: "=+E50-E62" },
    { cell: "H63", formula: "=RC.PD.09!K172" },
    { cell: "I63", formula: "=+I50" },
    { cell: "J63", formula: "=RC.PD.09!I206" },
    { cell: "J64", formula: "=+RC.PD.10!E15" },
    { cell: "J65", formula: "=SUM(J55:J64)" },
    { cell: "J66", formula: "=+J51-J65" },
    { cell: "K66", formula: "=+J66*100/J51" },
    { cell: "I69", formula: "=+I55" },
    { cell: "C70", formula: "=+RC.PD.07!I49" },
    { cell: "D70", formula: "=+RC.PD.07!H49" },
    { cell: "E70", formula: "=+RC.PD.07!Z49" },
    { cell: "H70", formula: "=+RC.PD.10!B15" },
    { cell: "I70", formula: "=+I56" },
    { cell: "J70", formula: "=+K70*L70" },
    { cell: "K70", formula: "=+RC.PD.10!AE15" },
    { cell: "C71", formula: "=+RC.PD.07!I50" },
    { cell: "D71", formula: "=+RC.PD.07!H50" },
    { cell: "E71", formula: "=+RC.PD.07!Z50" },
    { cell: "H71", formula: "=+RC.PD.10!B16" },
    { cell: "I71", formula: "=+I57" },
    { cell: "J71", formula: "=+K71*L71" },
    { cell: "K71", formula: "=+RC.PD.10!AE16" },
    { cell: "C72", formula: "=+RC.PD.07!I51" },
    { cell: "D72", formula: "=+RC.PD.07!H51" },
    { cell: "E72", formula: "=+RC.PD.07!Z51" },
    { cell: "H72", formula: "=+RC.PD.10!B17" },
    { cell: "I72", formula: "=+I58" },
    { cell: "J72", formula: "=+K72*L72" },
    { cell: "K72", formula: "=+RC.PD.10!AE17" },
    { cell: "N72", formula: "=+RC.PD.10!AB24" },
    { cell: "C73", formula: "=+RC.PD.07!I52" },
    { cell: "D73", formula: "=+RC.PD.07!H52" },
    { cell: "E73", formula: "=+RC.PD.07!Z52" },
    { cell: "H73", formula: "=+RC.PD.10!B18" },
    { cell: "I73", formula: "=+I59" },
    { cell: "J73", formula: "=+K73*L73" },
    { cell: "K73", formula: "=+RC.PD.10!AE18" },
    { cell: "N73", formula: "=+RC.PD.10!AD24" },
    { cell: "C74", formula: "=+RC.PD.07!I53" },
    { cell: "D74", formula: "=+RC.PD.07!H53" },
    { cell: "E74", formula: "=+RC.PD.07!Z53" },
    { cell: "H74", formula: "=+RC.PD.10!B19" },
    { cell: "I74", formula: "=+I60" },
    { cell: "J74", formula: "=+K74*L74" },
    { cell: "K74", formula: "=+RC.PD.10!AE19" },
    { cell: "N74", formula: "=+RC.PD.10!AC22" },
    { cell: "C75", formula: "=+RC.PD.07!I54" },
    { cell: "D75", formula: "=+RC.PD.07!H54" },
    { cell: "E75", formula: "=+RC.PD.07!Z54" },
    { cell: "H75", formula: "=+RC.PD.10!B20" },
    { cell: "I75", formula: "=+I61" },
    { cell: "J75", formula: "=+K75*L75" },
    { cell: "K75", formula: "=+RC.PD.10!AE20" },
    { cell: "N75", formula: "=+RC.PD.10!AF23" },
    { cell: "C76", formula: "=+RC.PD.07!I55" },
    { cell: "D76", formula: "=+RC.PD.07!H55" },
    { cell: "E76", formula: "=+RC.PD.07!Z55" },
    { cell: "H76", formula: "=+RC.PD.10!B21" },
    { cell: "I76", formula: "=+I62" },
    { cell: "J76", formula: "=+K76*L76" },
    { cell: "K76", formula: "=+RC.PD.10!AE21" },
    { cell: "N76", formula: "=SUM(N72:N75)" },
    { cell: "C77", formula: "=+RC.PD.07!I56" },
    { cell: "D77", formula: "=+RC.PD.07!H56" },
    { cell: "E77", formula: "=+RC.PD.07!Z56" },
    { cell: "H77", formula: "=+RC.PD.10!B22" },
    { cell: "I77", formula: "=+I63" },
    { cell: "J77", formula: "=+K77*L77" },
    { cell: "K77", formula: "=+RC.PD.10!AE22" },
    { cell: "E78", formula: "=+E70+E71+E72+E73+E74+E75+E76+E77" },
    { cell: "J78", formula: "=+K70+K71+K72+K73+K74+K75+K76+K77" },
    { cell: "E79", formula: "=+E62-E78" },
    { cell: "J79", formula: "=+J70+J71+J72+J73+J74+J75+J76+J77" },
    { cell: "J80", formula: "=+J65-J79" },
    { cell: "L80", formula: "=+J80*100/J65" },
    { cell: "C84", formula: "=+RC.PD.11!B13" },
    { cell: "D84", formula: "=+RC.PD.11!C13" },
    { cell: "E84", formula: "=+RC.PD.11!D13" },
    { cell: "F84", formula: "=+RC.PD.11!G13+RC.PD.11!J13+RC.PD.11!M13+RC.PD.11!G24+RC.PD.11!J24+RC.PD.11!M24+RC.PD.11!O24" },
    { cell: "G84", formula: "=+F84*20" },
    { cell: "C85", formula: "=+RC.PD.11!B14" },
    { cell: "D85", formula: "=+RC.PD.11!C14" },
    { cell: "E85", formula: "=+RC.PD.11!D14" },
    { cell: "F85", formula: "=+RC.PD.11!G14+RC.PD.11!J14+RC.PD.11!M14+RC.PD.11!G25+RC.PD.11!J25+RC.PD.11!M25+RC.PD.11!O25" },
    { cell: "G85", formula: "=+F85*20" },
    { cell: "C86", formula: "=+RC.PD.11!B15" },
    { cell: "D86", formula: "=+RC.PD.11!C15" },
    { cell: "E86", formula: "=+RC.PD.11!D15" },
    { cell: "F86", formula: "=+RC.PD.11!G15+RC.PD.11!J15+RC.PD.11!M15+RC.PD.11!G26+RC.PD.11!J26+RC.PD.11!M26+RC.PD.11!O26" },
    { cell: "G86", formula: "=+F86*20" },
    { cell: "C87", formula: "=+RC.PD.11!B16" },
    { cell: "D87", formula: "=+RC.PD.11!C16" },
    { cell: "E87", formula: "=+RC.PD.11!D16" },
    { cell: "F87", formula: "=+RC.PD.11!G16+RC.PD.11!J16+RC.PD.11!M16+RC.PD.11!G27+RC.PD.11!J27+RC.PD.11!M27+RC.PD.11!O27" },
    { cell: "G87", formula: "=+F87*20" },
    { cell: "C88", formula: "=+RC.PD.11!B17" },
    { cell: "D88", formula: "=+RC.PD.11!C17" },
    { cell: "E88", formula: "=+RC.PD.11!D17" },
    { cell: "F88", formula: "=+RC.PD.11!G17+RC.PD.11!J17+RC.PD.11!M17+RC.PD.11!G28+RC.PD.11!J28+RC.PD.11!M28+RC.PD.11!O28" },
    { cell: "G88", formula: "=+F88*20" },
    { cell: "C89", formula: "=+RC.PD.11!B18" },
    { cell: "D89", formula: "=+RC.PD.11!C18" },
    { cell: "E89", formula: "=+RC.PD.11!D18" },
    { cell: "F89", formula: "=+RC.PD.11!G18+RC.PD.11!J18+RC.PD.11!M18+RC.PD.11!G29+RC.PD.11!J29+RC.PD.11!M29+RC.PD.11!O29" },
    { cell: "G89", formula: "=+F89*20" },
    { cell: "C90", formula: "=+RC.PD.11!B19" },
    { cell: "D90", formula: "=+RC.PD.11!C19" },
    { cell: "E90", formula: "=+RC.PD.11!D19" },
    { cell: "F90", formula: "=+RC.PD.11!G19+RC.PD.11!J19+RC.PD.11!M19+RC.PD.11!G30+RC.PD.11!J30+RC.PD.11!M30+RC.PD.11!O30" },
    { cell: "G90", formula: "=+F90*20" },
    { cell: "C91", formula: "=+RC.PD.11!B20" },
    { cell: "D91", formula: "=+RC.PD.11!C20" },
    { cell: "E91", formula: "=+RC.PD.11!D20" },
    { cell: "F91", formula: "=+RC.PD.11!G20+RC.PD.11!J20+RC.PD.11!M20+RC.PD.11!G31+RC.PD.11!J31+RC.PD.11!M31+RC.PD.11!O31" },
    { cell: "G91", formula: "=+F91*20" },
    { cell: "F92", formula: "=SUM(F84:F91)" },
    { cell: "G92", formula: "=SUM(G84:G91)" },
    { cell: "E96", formula: "=+RC.PD.12!F13+RC.PD.12!I13+RC.PD.12!L13+RC.PD.12!R13+RC.PD.12!U13+RC.PD.12!X13" },
    { cell: "G96", formula: "=+E96-F96" },
    { cell: "C97", formula: "=+RC.PD.12!B14" },
    { cell: "E97", formula: "=+RC.PD.12!D14+RC.PD.12!G14+RC.PD.12!J14+RC.PD.12!P14+RC.PD.12!S14+RC.PD.12!V14" },
    { cell: "F97", formula: "=+RC.PD.12!E14+RC.PD.12!H14+RC.PD.12!K14+RC.PD.12!Q14+RC.PD.12!T14+RC.PD.12!W14" },
    { cell: "G97", formula: "=+G96+E97-F97" },
    { cell: "H97", formula: "=+RC.PD.12!Z14" },
    { cell: "C98", formula: "=+RC.PD.12!B15" },
    { cell: "E98", formula: "=+RC.PD.12!D15+RC.PD.12!G15+RC.PD.12!J15+RC.PD.12!P15+RC.PD.12!S15+RC.PD.12!V15" },
    { cell: "F98", formula: "=+RC.PD.12!E15+RC.PD.12!H15+RC.PD.12!K15+RC.PD.12!Q15+RC.PD.12!T15+RC.PD.12!W15" },
    { cell: "G98", formula: "=+G97+E98-F98" },
    { cell: "H98", formula: "=+RC.PD.12!Z15" },
    { cell: "C99", formula: "=+RC.PD.12!B16" },
    { cell: "D99", formula: "=+RC.PD.12!C16" },
    { cell: "E99", formula: "=+RC.PD.12!D16+RC.PD.12!G16+RC.PD.12!J16+RC.PD.12!P16+RC.PD.12!S16+RC.PD.12!V16" },
    { cell: "F99", formula: "=+RC.PD.12!E16+RC.PD.12!H16+RC.PD.12!K16+RC.PD.12!Q16+RC.PD.12!T16+RC.PD.12!W16" },
    { cell: "G99", formula: "=+G98+E99-F99" },
    { cell: "H99", formula: "=+RC.PD.12!Z16" },
    { cell: "C100", formula: "=+RC.PD.12!B17" },
    { cell: "D100", formula: "=+RC.PD.12!C17" },
    { cell: "E100", formula: "=+RC.PD.12!D17+RC.PD.12!G17+RC.PD.12!J17+RC.PD.12!P17+RC.PD.12!S17+RC.PD.12!V17" },
    { cell: "F100", formula: "=+RC.PD.12!E17+RC.PD.12!H17+RC.PD.12!K17+RC.PD.12!Q17+RC.PD.12!T17+RC.PD.12!W17" },
    { cell: "G100", formula: "=+G99+E100-F100" },
    { cell: "H100", formula: "=+RC.PD.12!Z17" },
    { cell: "C101", formula: "=+RC.PD.12!B18" },
    { cell: "D101", formula: "=+RC.PD.12!C18" },
    { cell: "E101", formula: "=+RC.PD.12!D18+RC.PD.12!G18+RC.PD.12!J18+RC.PD.12!P18+RC.PD.12!S18+RC.PD.12!V18" },
    { cell: "F101", formula: "=+RC.PD.12!E18+RC.PD.12!H18+RC.PD.12!K18+RC.PD.12!Q18+RC.PD.12!T18+RC.PD.12!W18" },
    { cell: "G101", formula: "=+G100+E101-F101" },
    { cell: "H101", formula: "=+RC.PD.12!Z18" },
    { cell: "C102", formula: "=+RC.PD.12!B19" },
    { cell: "D102", formula: "=+RC.PD.12!C19" },
    { cell: "E102", formula: "=+RC.PD.12!D19+RC.PD.12!G19+RC.PD.12!J19+RC.PD.12!P19+RC.PD.12!S19+RC.PD.12!V19" },
    { cell: "F102", formula: "=+RC.PD.12!E19+RC.PD.12!H19+RC.PD.12!K19+RC.PD.12!Q19+RC.PD.12!T19+RC.PD.12!W19" },
    { cell: "G102", formula: "=+G101+E102-F102" },
    { cell: "H102", formula: "=+RC.PD.12!Z19" },
    { cell: "C103", formula: "=+RC.PD.12!B20" },
    { cell: "D103", formula: "=+RC.PD.12!C20" },
    { cell: "E103", formula: "=+RC.PD.12!D20+RC.PD.12!G20+RC.PD.12!J20+RC.PD.12!P20+RC.PD.12!S20+RC.PD.12!V20" },
    { cell: "F103", formula: "=+RC.PD.12!E20+RC.PD.12!H20+RC.PD.12!K20+RC.PD.12!Q20+RC.PD.12!T20+RC.PD.12!W20" },
    { cell: "G103", formula: "=+G102+E103-F103" },
    { cell: "H103", formula: "=+RC.PD.12!Z20" },
    { cell: "C104", formula: "=+RC.PD.12!B21" },
    { cell: "D104", formula: "=+RC.PD.12!C21" },
    { cell: "E104", formula: "=+RC.PD.12!D21+RC.PD.12!G21+RC.PD.12!J21+RC.PD.12!P21+RC.PD.12!S21+RC.PD.12!V21" },
    { cell: "F104", formula: "=+RC.PD.12!E21+RC.PD.12!H21+RC.PD.12!K21+RC.PD.12!Q21+RC.PD.12!T21+RC.PD.12!W21" },
    { cell: "G104", formula: "=+G103+E104-F104" },
    { cell: "H104", formula: "=+RC.PD.12!Z21" },
    { cell: "C105", formula: "=+RC.PD.12!B22" },
    { cell: "D105", formula: "=+RC.PD.12!C22" },
    { cell: "E105", formula: "=+RC.PD.12!D22+RC.PD.12!G22+RC.PD.12!J22+RC.PD.12!P22+RC.PD.12!S22+RC.PD.12!V22" },
    { cell: "F105", formula: "=+RC.PD.12!E22+RC.PD.12!H22+RC.PD.12!K22+RC.PD.12!Q22+RC.PD.12!T22+RC.PD.12!W22" },
    { cell: "G105", formula: "=+G104+E105-F105" },
    { cell: "H105", formula: "=+RC.PD.12!Z22" },
    { cell: "C106", formula: "=+RC.PD.12!B23" },
    { cell: "D106", formula: "=+RC.PD.12!C23" },
    { cell: "E106", formula: "=+RC.PD.12!D23+RC.PD.12!G23+RC.PD.12!J23+RC.PD.12!P23+RC.PD.12!S23+RC.PD.12!V23" },
    { cell: "F106", formula: "=+RC.PD.12!E23+RC.PD.12!H23+RC.PD.12!K23+RC.PD.12!Q23+RC.PD.12!T23+RC.PD.12!W23" },
    { cell: "G106", formula: "=+G105+E106-F106" },
    { cell: "H106", formula: "=+RC.PD.12!Z23" },
    { cell: "G107", formula: "=+RC.PD.12!Y23" },
    { cell: "C111", formula: "=+'RC.PD.13'!D10" },
    { cell: "D111", formula: "=+'RC.PD.13'!J6" },
    { cell: "E111", formula: "=+'RC.PD.13'!H10" },
    { cell: "F111", formula: "=+'RC.PD.13'!B15" },
    { cell: "G111", formula: "=+'RC.PD.13'!D15" },
    { cell: "H111", formula: "=+'RC.PD.13'!E15" },
    { cell: "F112", formula: "=+'RC.PD.13'!B16" },
    { cell: "G112", formula: "=+'RC.PD.13'!D16" },
    { cell: "H112", formula: "=+'RC.PD.13'!E16" },
    { cell: "F116", formula: "=+C111" },
  ],
  "RC.TR.03 CALIDAD": [
    { cell: "E10", formula: "=+RC.PD.11!D22" },
    { cell: "H10", formula: "=+RC.PD.12!U8" },
    { cell: "L10", formula: "=+RC.PD.12!G8" },
    { cell: "B16", formula: "=+RC.PD.02!A46" },
    { cell: "C16", formula: "=+'RC.CC.1.1'!I6" },
    { cell: "B17", formula: "=+RC.PD.02!A47" },
    { cell: "C17", formula: "=+'RC.CC.1.1'!I7" },
    { cell: "B18", formula: "=+RC.PD.02!A48" },
    { cell: "C18", formula: "=+'RC.CC.1.1'!I8" },
    { cell: "B19", formula: "=+RC.PD.02!A49" },
    { cell: "C19", formula: "=+'RC.CC.1.1'!I9" },
    { cell: "B20", formula: "=+RC.PD.02!A50" },
    { cell: "C20", formula: "=+'RC.CC.1.1'!I10" },
    { cell: "B21", formula: "=+RC.PD.02!A51" },
    { cell: "C21", formula: "=+'RC.CC.1.1'!I11" },
    { cell: "B22", formula: "=+RC.PD.02!A52" },
    { cell: "C22", formula: "=+'RC.CC.1.1'!I12" },
    { cell: "B23", formula: "=+RC.PD.02!A53" },
    { cell: "C23", formula: "=+'RC.CC.1.1'!I13" },
    { cell: "B27", formula: "=+B15" },
    { cell: "B28", formula: "=+'RC.CC.14'!J22" },
    { cell: "C28", formula: "=+'RC.CC.14'!K22" },
    { cell: "B31", formula: "=+B27" },
    { cell: "B32", formula: "=+'RC.PD.03'!B16" },
    { cell: "B33", formula: "=+'RC.PD.03'!B17" },
    { cell: "B34", formula: "=+'RC.PD.03'!B18" },
    { cell: "B35", formula: "=+'RC.PD.03'!B19" },
    { cell: "B36", formula: "=+'RC.PD.03'!B20" },
    { cell: "B40", formula: "=+B31" },
    { cell: "C40", formula: "=+C31" },
    { cell: "B41", formula: "=+'RC.TR.02 PRODUCCION'!C44" },
    { cell: "B42", formula: "=+'RC.TR.02 PRODUCCION'!C45" },
    { cell: "B43", formula: "=+'RC.TR.02 PRODUCCION'!C46" },
    { cell: "B44", formula: "=+'RC.TR.02 PRODUCCION'!C47" },
    { cell: "B45", formula: "=+'RC.TR.02 PRODUCCION'!C48" },
    { cell: "B50", formula: "=+B31" },
    { cell: "B51", formula: "=+RC.PD.07!B44" },
    { cell: "C51", formula: "=+RC.CC.01!K44" },
    { cell: "D51", formula: "=+RC.CC.01!L44" },
    { cell: "B52", formula: "=+RC.PD.07!B45" },
    { cell: "C52", formula: "=+RC.CC.01!K45" },
    { cell: "D52", formula: "=+RC.CC.01!L45" },
    { cell: "B53", formula: "=+RC.PD.07!B46" },
    { cell: "C53", formula: "=+RC.CC.01!K46" },
    { cell: "D53", formula: "=+RC.CC.01!L46" },
    { cell: "B54", formula: "=+RC.PD.07!B47" },
    { cell: "C54", formula: "=+RC.CC.01!K47" },
    { cell: "D54", formula: "=+RC.CC.01!L47" },
    { cell: "B55", formula: "=+RC.PD.07!B48" },
    { cell: "C55", formula: "=+RC.CC.01!K48" },
    { cell: "D55", formula: "=+RC.CC.01!L48" },
    { cell: "B60", formula: "=+B50" },
    { cell: "C60", formula: "=+C31" },
    { cell: "B61", formula: "=+RC.PD.07!I49" },
    { cell: "C61", formula: "=+RC.CC.17!I38" },
    { cell: "B62", formula: "=+RC.PD.07!I50" },
    { cell: "C62", formula: "=+RC.CC.17!I39" },
    { cell: "B63", formula: "=+RC.PD.07!I51" },
    { cell: "C63", formula: "=+RC.CC.17!I40" },
    { cell: "B64", formula: "=+RC.PD.07!I52" },
    { cell: "C64", formula: "=+RC.CC.17!I41" },
    { cell: "B65", formula: "=+RC.PD.07!I53" },
    { cell: "C65", formula: "=+RC.CC.17!I42" },
    { cell: "B66", formula: "=+RC.PD.07!I54" },
    { cell: "C66", formula: "=+RC.CC.17!I43" },
    { cell: "B67", formula: "=+RC.PD.07!I55" },
    { cell: "C67", formula: "=+RC.CC.17!I44" },
    { cell: "B68", formula: "=+RC.PD.07!I56" },
    { cell: "C68", formula: "=+RC.CC.17!I45" },
    { cell: "B70", formula: "=+B60" },
    { cell: "B71", formula: "=+'RC.TR.02 PRODUCCION'!H43" },
    { cell: "C71", formula: "=+RC.CC.02!D716" },
    { cell: "D71", formula: "=+RC.CC.02!I716" },
    { cell: "B72", formula: "=+'RC.TR.02 PRODUCCION'!H44" },
    { cell: "C72", formula: "=+RC.CC.02!D717" },
    { cell: "D72", formula: "=+RC.CC.02!I717" },
    { cell: "B73", formula: "=+'RC.TR.02 PRODUCCION'!H45" },
    { cell: "C73", formula: "=+RC.CC.02!D718" },
    { cell: "D73", formula: "=+RC.CC.02!I718" },
    { cell: "B74", formula: "=+'RC.TR.02 PRODUCCION'!H46" },
    { cell: "C74", formula: "=+RC.CC.02!D719" },
    { cell: "D74", formula: "=+RC.CC.02!I719" },
    { cell: "B75", formula: "=+'RC.TR.02 PRODUCCION'!H47" },
    { cell: "C75", formula: "=+RC.CC.02!D720" },
    { cell: "D75", formula: "=+RC.CC.02!I720" },
    { cell: "B76", formula: "=+'RC.TR.02 PRODUCCION'!H48" },
    { cell: "C76", formula: "=+RC.CC.02!D721" },
    { cell: "D76", formula: "=+RC.CC.02!I721" },
    { cell: "B77", formula: "=+'RC.TR.02 PRODUCCION'!H49" },
    { cell: "C77", formula: "=+RC.CC.02!D722" },
    { cell: "D77", formula: "=+RC.CC.02!I722" },
    { cell: "B78", formula: "=+'RC.TR.02 PRODUCCION'!H50" },
    { cell: "C78", formula: "=+RC.CC.02!D723" },
    { cell: "D78", formula: "=+RC.CC.02!I723" },
    { cell: "B82", formula: "=+B71" },
    { cell: "C82", formula: "=RC.PD.09!E18" },
    { cell: "D82", formula: "=+'RC.TR.02 PRODUCCION'!H56" },
    { cell: "E82", formula: "=RC.PD.09!E42" },
    { cell: "B83", formula: "=+B72" },
    { cell: "C83", formula: "=RC.PD.09!L18" },
    { cell: "D83", formula: "=+'RC.TR.02 PRODUCCION'!H57" },
    { cell: "E83", formula: "=RC.PD.09!L42" },
    { cell: "B84", formula: "=+B73" },
    { cell: "C84", formula: "=RC.PD.09!E71" },
    { cell: "D84", formula: "=+'RC.TR.02 PRODUCCION'!H58" },
    { cell: "E84", formula: "=RC.PD.09!E95" },
    { cell: "B85", formula: "=+B74" },
    { cell: "C85", formula: "=RC.PD.09!L71" },
    { cell: "D85", formula: "=+'RC.TR.02 PRODUCCION'!H59" },
    { cell: "E85", formula: "=RC.PD.09!L95" },
    { cell: "B86", formula: "=+B75" },
    { cell: "C86", formula: "=RC.PD.09!E124" },
    { cell: "D86", formula: "=+'RC.TR.02 PRODUCCION'!H60" },
    { cell: "E86", formula: "=RC.PD.09!E148" },
    { cell: "B87", formula: "=+B76" },
    { cell: "C87", formula: "=RC.PD.09!L124" },
    { cell: "D87", formula: "=+'RC.TR.02 PRODUCCION'!H61" },
    { cell: "E87", formula: "=RC.PD.09!L148" },
    { cell: "B88", formula: "=+B77" },
    { cell: "C88", formula: "=RC.PD.09!E177" },
    { cell: "D88", formula: "=+'RC.TR.02 PRODUCCION'!H62" },
    { cell: "E88", formula: "=RC.PD.09!E201" },
    { cell: "B89", formula: "=+B78" },
    { cell: "C89", formula: "=RC.PD.09!L177" },
    { cell: "D89", formula: "=+'RC.TR.02 PRODUCCION'!H63" },
    { cell: "E89", formula: "=RC.PD.09!L201" },
    { cell: "B91", formula: "=+B70" },
    { cell: "C91", formula: "=+C60" },
    { cell: "B92", formula: "=+B103" },
    { cell: "B93", formula: "=+B104" },
    { cell: "B94", formula: "=+B105" },
    { cell: "B95", formula: "=+B106" },
    { cell: "B96", formula: "=+B107" },
    { cell: "B97", formula: "=+B108" },
    { cell: "B98", formula: "=+B109" },
    { cell: "B99", formula: "=+B110" },
    { cell: "B102", formula: "=+B91" },
    { cell: "C102", formula: "=+C91" },
    { cell: "B103", formula: "=+'RC.TR.02 PRODUCCION'!H70" },
    { cell: "B104", formula: "=+'RC.TR.02 PRODUCCION'!H71" },
    { cell: "B105", formula: "=+'RC.TR.02 PRODUCCION'!H72" },
    { cell: "B106", formula: "=+'RC.TR.02 PRODUCCION'!H73" },
    { cell: "B107", formula: "=+'RC.TR.02 PRODUCCION'!H74" },
    { cell: "B108", formula: "=+'RC.TR.02 PRODUCCION'!H75" },
    { cell: "B109", formula: "=+'RC.TR.02 PRODUCCION'!H76" },
    { cell: "B110", formula: "=+'RC.TR.02 PRODUCCION'!H77" },
    { cell: "B113", formula: "=+B102" },
    { cell: "B114", formula: "=+B92" },
    { cell: "C114", formula: "=+'RC.CC.05'!G267" },
    { cell: "D114", formula: "=+'RC.CC.05'!I267" },
    { cell: "B115", formula: "=+B93" },
    { cell: "C115", formula: "=+'RC.CC.05'!G268" },
    { cell: "D115", formula: "=+'RC.CC.05'!I268" },
    { cell: "B116", formula: "=+B94" },
    { cell: "C116", formula: "=+'RC.CC.05'!G269" },
    { cell: "D116", formula: "=+'RC.CC.05'!I269" },
    { cell: "B117", formula: "=+B95" },
    { cell: "C117", formula: "=+'RC.CC.05'!G270" },
    { cell: "D117", formula: "=+'RC.CC.05'!I270" },
    { cell: "B118", formula: "=+B96" },
    { cell: "C118", formula: "=+'RC.CC.05'!G271" },
    { cell: "D118", formula: "=+'RC.CC.05'!I271" },
    { cell: "B119", formula: "=+B97" },
    { cell: "C119", formula: "=+'RC.CC.05'!G272" },
    { cell: "D119", formula: "=+'RC.CC.05'!I272" },
    { cell: "B120", formula: "=+B98" },
    { cell: "C120", formula: "=+'RC.CC.05'!G273" },
    { cell: "D120", formula: "=+'RC.CC.05'!I273" },
    { cell: "B121", formula: "=+B99" },
    { cell: "C121", formula: "=+'RC.CC.05'!G274" },
    { cell: "D121", formula: "=+'RC.CC.05'!I274" },
    { cell: "B123", formula: "=+B113" },
    { cell: "C123", formula: "=+'RC.CC.11'!C43:D43" },
    { cell: "D123", formula: "=+'RC.CC.11'!E43" },
    { cell: "E123", formula: "=+'RC.CC.11'!G43" },
    { cell: "B124", formula: "=+B114" },
    { cell: "C124", formula: "=+'RC.CC.11'!C44:D44" },
    { cell: "D124", formula: "=+'RC.CC.11'!E44" },
    { cell: "E124", formula: "=+'RC.CC.11'!G44" },
    { cell: "B125", formula: "=+B115" },
    { cell: "C125", formula: "=+'RC.CC.11'!C45:D45" },
    { cell: "D125", formula: "=+'RC.CC.11'!E45" },
    { cell: "E125", formula: "=+'RC.CC.11'!G45" },
    { cell: "B126", formula: "=+B116" },
    { cell: "C126", formula: "=+'RC.CC.11'!C46:D46" },
    { cell: "D126", formula: "=+'RC.CC.11'!E46" },
    { cell: "E126", formula: "=+'RC.CC.11'!G46" },
    { cell: "B127", formula: "=+B117" },
    { cell: "C127", formula: "=+'RC.CC.11'!C47:D47" },
    { cell: "D127", formula: "=+'RC.CC.11'!E47" },
    { cell: "E127", formula: "=+'RC.CC.11'!G47" },
    { cell: "B128", formula: "=+B118" },
    { cell: "C128", formula: "=+'RC.CC.11'!C48:D48" },
    { cell: "D128", formula: "=+'RC.CC.11'!E48" },
    { cell: "E128", formula: "=+'RC.CC.11'!G48" },
    { cell: "B129", formula: "=+B119" },
    { cell: "C129", formula: "=+'RC.CC.11'!C49:D49" },
    { cell: "D129", formula: "=+'RC.CC.11'!E49" },
    { cell: "E129", formula: "=+'RC.CC.11'!G49" },
    { cell: "B130", formula: "=+B120" },
    { cell: "C130", formula: "=+'RC.CC.11'!C50:D50" },
    { cell: "D130", formula: "=+'RC.CC.11'!E50" },
    { cell: "E130", formula: "=+'RC.CC.11'!G50" },
    { cell: "B131", formula: "=+B121" },
    { cell: "C131", formula: "=+'RC.CC.11'!C51:D51" },
    { cell: "D131", formula: "=+'RC.CC.11'!E51" },
    { cell: "E131", formula: "=+'RC.CC.11'!G51" },
    { cell: "B133", formula: "=+B113" },
    { cell: "C133", formula: "=+C91" },
    { cell: "B134", formula: "=+B114" },
    { cell: "C134", formula: "='RC.CC.13'!C193" },
    { cell: "B135", formula: "=+B115" },
    { cell: "C135", formula: "='RC.CC.13'!C194" },
    { cell: "B136", formula: "=+B116" },
    { cell: "C136", formula: "='RC.CC.13'!C195" },
    { cell: "B137", formula: "=+B117" },
    { cell: "C137", formula: "='RC.CC.13'!C196" },
    { cell: "B138", formula: "=+B118" },
    { cell: "C138", formula: "='RC.CC.13'!C197" },
    { cell: "B139", formula: "=+B119" },
    { cell: "C139", formula: "='RC.CC.13'!C198" },
    { cell: "B140", formula: "=+B120" },
    { cell: "C140", formula: "='RC.CC.13'!C199" },
    { cell: "B143", formula: "=+B133" },
    { cell: "B144", formula: "=+RC.CC.06!Q8" },
    { cell: "C144", formula: "=+RC.CC.06!V8" },
    { cell: "B145", formula: "=+RC.CC.06!Q9" },
    { cell: "C145", formula: "=+RC.CC.06!V9" },
    { cell: "B146", formula: "=+RC.CC.06!Q10" },
    { cell: "C146", formula: "=+RC.CC.06!V10" },
    { cell: "B147", formula: "=+RC.CC.06!Q11" },
    { cell: "C147", formula: "=+RC.CC.06!V11" },
    { cell: "B148", formula: "=+RC.CC.06!Q12" },
    { cell: "C148", formula: "=+RC.CC.06!V12" },
    { cell: "B149", formula: "=+RC.CC.06!Q13" },
    { cell: "C149", formula: "=+RC.CC.06!V13" },
    { cell: "B150", formula: "=+RC.CC.06!Q14" },
    { cell: "C150", formula: "=+RC.CC.06!V14" },
    { cell: "B151", formula: "=+RC.CC.06!Q15" },
    { cell: "C151", formula: "=+RC.CC.06!V15" },
    { cell: "B152", formula: "=RC.CC.06!Q15" },
    { cell: "C152", formula: "=RC.CC.06!V15" },
    { cell: "B154", formula: "=+B143" },
    { cell: "C154", formula: "=+C133" },
    { cell: "B155", formula: "=+B144" },
    { cell: "B156", formula: "=+B145" },
    { cell: "B157", formula: "=+B146" },
    { cell: "B158", formula: "=+B147" },
    { cell: "B159", formula: "=+B148" },
    { cell: "B160", formula: "=+B149" },
    { cell: "B161", formula: "=+B150" },
    { cell: "B164", formula: "=+B154" },
    { cell: "C164", formula: "=+C154" },
    { cell: "B168", formula: "=+B164" },
    { cell: "C168", formula: "=+C164" },
  ],
  "RC.TR.04 ALMACENES": [
    { cell: "E9", formula: "=+RC.PD.11!D22" },
    { cell: "H9", formula: "=+RC.PD.12!U8" },
    { cell: "L9", formula: "=+RC.PD.12!G8" },
    { cell: "J11", formula: "=+H9" },
    { cell: "J12", formula: "=+J11" },
    { cell: "E19", formula: "=+G19+I19" },
    { cell: "G19", formula: "=RC.PD.12!D25" },
    { cell: "H19", formula: "=+RC.PD.10!H13" },
    { cell: "I19", formula: "=RC.PD.12!G25" },
    { cell: "J19", formula: "=+RC.PD.10!K13" },
    { cell: "E20", formula: "=+G20+I20+K20+M20" },
    { cell: "G20", formula: "=RC.PD.12!M25" },
    { cell: "H20", formula: "=RC.PD.10!Q13" },
    { cell: "I20", formula: "=RC.PD.12!P25" },
    { cell: "J20", formula: "=RC.PD.12!P11" },
    { cell: "K20", formula: "=+RC.PD.12!S25+RC.PD.12!S25" },
    { cell: "L20", formula: "=RC.PD.12!S11" },
    { cell: "M20", formula: "=+RC.PD.12!V25" },
    { cell: "N20", formula: "=RC.PD.12!V11" },
    { cell: "D22", formula: "=+RC.CC.06!R19+RC.CC.06!T19" },
    { cell: "D23", formula: "=+RC.CC.06!R19" },
    { cell: "D24", formula: "=+D23/120" },
  ],
  "RC.TR.05 COMERCIALIZACIÓN": [
    { cell: "E10", formula: "=+RC.PD.11!D22" },
    { cell: "H10", formula: "=+RC.PD.12!U8" },
    { cell: "L10", formula: "=+RC.PD.12!G8" },
    { cell: "G12", formula: "=+'RC.PD.13'!J6" },
    { cell: "E13", formula: "=+'RC.PD.13'!H10" },
    { cell: "F13", formula: "=+'RC.PD.13'!D10" },
    { cell: "D15", formula: "=+RC.CC.10!C9" },
    { cell: "D16", formula: "=+RC.CC.10!C11" },
    { cell: "D17", formula: "=+RC.CC.10!C13" },
    { cell: "D18", formula: "=+RC.CC.10!I8" },
    { cell: "D19", formula: "=+RC.CC.10!I11" },
    { cell: "D20", formula: "=+RC.CC.10!I13" },
    { cell: "D21", formula: "=+RC.CC.10!H14" },
    { cell: "D22", formula: "=+RC.CC.10!K14" },
    { cell: "D24", formula: "=RC.PD.01!C12" },
    { cell: "G24", formula: "=RC.PD.01!R2" },
    { cell: "D28", formula: "='RC.TR.04 ALMACENES'!E16" },
    { cell: "D29", formula: "='RC.TR.04 ALMACENES'!E17" },
    { cell: "D30", formula: "='RC.TR.04 ALMACENES'!E18" },
    { cell: "D31", formula: "='RC.TR.04 ALMACENES'!E19" },
    { cell: "E31", formula: "='RC.TR.04 ALMACENES'!F19" },
    { cell: "F31", formula: "='RC.TR.04 ALMACENES'!G19" },
    { cell: "G31", formula: "='RC.TR.04 ALMACENES'!H19" },
    { cell: "H31", formula: "='RC.TR.04 ALMACENES'!I19" },
    { cell: "I31", formula: "='RC.TR.04 ALMACENES'!J19" },
    { cell: "J31", formula: "='RC.TR.04 ALMACENES'!K19" },
    { cell: "K31", formula: "='RC.TR.04 ALMACENES'!L19" },
    { cell: "L31", formula: "='RC.TR.04 ALMACENES'!M19" },
    { cell: "M31", formula: "='RC.TR.04 ALMACENES'!N19" },
    { cell: "D32", formula: "='RC.TR.04 ALMACENES'!E20" },
    { cell: "E32", formula: "='RC.TR.04 ALMACENES'!F20" },
    { cell: "F32", formula: "='RC.TR.04 ALMACENES'!G20" },
    { cell: "G32", formula: "='RC.TR.04 ALMACENES'!H20" },
    { cell: "H32", formula: "='RC.TR.04 ALMACENES'!I20" },
    { cell: "I32", formula: "='RC.TR.04 ALMACENES'!J20" },
    { cell: "J32", formula: "='RC.TR.04 ALMACENES'!K20" },
    { cell: "K32", formula: "='RC.TR.04 ALMACENES'!L20" },
    { cell: "L32", formula: "='RC.TR.04 ALMACENES'!M20" },
    { cell: "M32", formula: "='RC.TR.04 ALMACENES'!N20" },
  ],
};
