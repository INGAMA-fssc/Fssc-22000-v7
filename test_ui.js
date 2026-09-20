const fs = require('fs');

// Mock data
let jsonStr = fs.readFileSync('backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.json', 'utf8');
let lotData = JSON.parse(jsonStr)['RG 01-CV'];

let qualityLoteData = { 'RC.CC.05': lotData['RC.CC.05'] };
let currentTrazTipo = 'MEDIUM';

const getCcVal = (ccCode, varName, idx) => {
    let ccData = qualityLoteData[ccCode];
    if (!ccData || !ccData.controles) return '-';
    
    let targetVarName = varName;
    if (ccCode === 'RC.CC.05' && currentTrazTipo !== 'TODOS') {
        let precalc = `${varName}_${currentTrazTipo}`;
        if (ccData.controles[precalc]) {
            targetVarName = precalc;
        }
    }
    
    if (!ccData.controles[targetVarName]) return '-';
    let v = ccData.controles[targetVarName];
    let val = '-';
    if (v.hist && idx < v.hist.length) val = v.hist[idx];
    else if (!v.hist) val = v.valor;
    
    if (typeof val === 'number') return val.toLocaleString('en-US', {minimumFractionDigits:0, maximumFractionDigits:2});
    if (val === null || val === undefined) return '-';
    return val;
};

// Simulate Timeline Render
let targetVar = '% Danadas';
let precalc = `% Danadas_${currentTrazTipo}`;
if (qualityLoteData['RC.CC.05'].controles[precalc]) {
    targetVar = precalc;
}
let labels = qualityLoteData['RC.CC.05'].controles[targetVar].labels;

console.log("Timeline labels:", labels);
labels.forEach((L, i) => {
    let danadas = getCcVal('RC.CC.05', '% Danadas', i);
    let sevDanadas = getCcVal('RC.CC.05', '% Sev. Danadas', i);
    console.log(`[${L}] Danadas: ${danadas}, Sev. Danadas: ${sevDanadas}`);
});
