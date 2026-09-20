import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update getCcVal to use currentTrazTipo for RC.CC.05
S1 = """            const getCcVal = (ccCode, varName, idx) => {
                let ccData = qualityLoteData[ccCode];
                if (!ccData || !ccData.controles || !ccData.controles[varName]) return '-';
                let v = ccData.controles[varName];
                let val = '-';
                if (v.hist && idx < v.hist.length) val = v.hist[idx];
                else if (!v.hist) val = v.valor;"""

R1 = """            const getCcVal = (ccCode, varName, idx) => {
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
                else if (!v.hist) val = v.valor;"""

if S1 in content:
    content = content.replace(S1, R1, 1)
    print("Step 1 OK")
else:
    print("Step 1 FAIL")


# 2. Update RC.CC.05 timeline labels
S2 = """            } else if (def.code === 'RC.CC.05') {
                labels = filterLabelsByTipo(getCcLabels(def.code));
                theadHtml = `<tr>"""

R2 = """            } else if (def.code === 'RC.CC.05') {
                let targetVar = '% Danadas';
                if (currentTrazTipo !== 'TODOS') {
                    const precalc = `% Danadas_${currentTrazTipo}`;
                    if (qualityLoteData[def.code] && qualityLoteData[def.code].controles[precalc]) {
                        targetVar = precalc;
                    }
                }
                labels = (qualityLoteData[def.code] && qualityLoteData[def.code].controles[targetVar] && qualityLoteData[def.code].controles[targetVar].labels) ? qualityLoteData[def.code].controles[targetVar].labels : filterLabelsByTipo(getCcLabels(def.code));
                theadHtml = `<tr>"""

if S2 in content:
    content = content.replace(S2, R2, 1)
    print("Step 2 OK")
else:
    print("Step 2 FAIL")

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
