const fs = require('fs');

// Mock data
const r = {
  fecha: "13-1-26",
  plla: "1",
  kg: "4,000",
  medium_kg: 0,
  midget_kg: 4000.0
};

const currentTipo = "MEDIUM";
const isMedium = currentTipo === "MEDIUM";
const isMidget = currentTipo === "MIDGET";

function getTipoKg(r, defaultKg) {
  if (isMedium && r.medium_kg !== undefined) return r.medium_kg.toLocaleString('en-US');
  if (isMidget && r.midget_kg !== undefined) return r.midget_kg.toLocaleString('en-US');
  return defaultKg;
}

console.log("Result:", getTipoKg(r, r.kg));
