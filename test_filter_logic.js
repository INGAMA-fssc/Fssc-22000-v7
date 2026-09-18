const fs = require('fs');

// Mock browser env
global.window = {};

// Load data
const dataCode = fs.readFileSync('backend/src/core/memoria_calculos/datos_generados_produccion_rc_pd.js', 'utf8');
eval(dataCode); // This will define window.PRODUCCION_AGGREGATES_GENERATED

const currentTrazLote = 'RG 01-CV'; // Example lot
const currentTrazTipo = 'MEDIUM'; // Test MEDIUM filter

const currentTipo = currentTrazTipo.toUpperCase();
const isMedium = currentTipo === 'MEDIUM';
const isMidget = currentTipo === 'MIDGET';

// Emulate getTabData
function getTabData(code, loteKey) {
  if (!window.PRODUCCION_AGGREGATES_GENERATED) return null;
  const sheetData = window.PRODUCCION_AGGREGATES_GENERATED[code];
  if (!sheetData || !sheetData.byTab) return null;
  const cleanTarget = String(loteKey || "").replace(/\s+/g, "").toUpperCase();
  const keys = Object.keys(sheetData.byTab);
  const tabKey = keys.find(k => k.replace(/\s+/g, "").toUpperCase() === cleanTarget || k.replace(/\s+/g, "").toUpperCase().includes(cleanTarget));
  if (!tabKey) return null;
  return sheetData.byTab[tabKey];
}

let validPllas = null; // null = sin filtro
if (isMedium || isMidget) {
  validPllas = new Set();
  const pd07Data = getTabData('RC.PD.07', currentTrazLote);
  if (pd07Data && pd07Data.tabla_rows) {
    pd07Data.tabla_rows.forEach(r => {
      if (isMedium && r.medium_kg && r.medium_kg > 0) validPllas.add(r.plla.toString());
      if (isMidget && r.midget_kg && r.midget_kg > 0) validPllas.add(r.plla.toString());
    });
  }
}

console.log("validPllas Set:", validPllas);

function filterPllas(rowsArr) {
  if (!validPllas) return rowsArr;
  return rowsArr.filter(r => r.plla && validPllas.has(r.plla.toString()));
}

const pd07Data = getTabData('RC.PD.07', currentTrazLote);
if (pd07Data && pd07Data.tabla_rows) {
    console.log("Original PD07 rows:", pd07Data.tabla_rows.length);
    const filtered07 = filterPllas(pd07Data.tabla_rows);
    console.log("Filtered PD07 rows:", filtered07.length);
}

const pd09Data = getTabData('RC.PD.09', currentTrazLote);
if (pd09Data && pd09Data.tabla_rows) {
    console.log("Original PD09 rows:", pd09Data.tabla_rows.length);
    const filtered09 = filterPllas(pd09Data.tabla_rows);
    console.log("Filtered PD09 rows:", filtered09.length);
} else {
    console.log("No PD09 tabla_rows found");
    if (pd09Data) console.log(Object.keys(pd09Data));
}
