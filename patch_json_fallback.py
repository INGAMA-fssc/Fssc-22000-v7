import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

S = """    const mkUp = String(matchedKey).toUpperCase();
    if (mkUp === '% DANADAS' || mkUp === '% SEV. DANADAS' || mkUp === '% CHIPPED' || mkUp === '% PEDAZOS') {
      const allMuestras = (recordData.controles['muestras_detalle'] && recordData.controles['muestras_detalle'].valor) ? recordData.controles['muestras_detalle'].valor : [];"""

R = """    const mkUp = String(matchedKey).toUpperCase();
    
    // Check if pre-calculated key exists in JSON (e.g. "% Danadas_MEDIUM")
    const precalcKey = `${matchedKey}_${currentTrazTipo}`;
    const allKeys = Object.keys(recordData.controles);
    const exactPrecalc = allKeys.find(k => String(k).toUpperCase() === precalcKey.toUpperCase());
    if (exactPrecalc && recordData.controles[exactPrecalc] && recordData.controles[exactPrecalc].valor != null) {
      return recordData.controles[exactPrecalc].valor;
    }
    
    if (mkUp === '% DANADAS' || mkUp === '% SEV. DANADAS' || mkUp === '% CHIPPED' || mkUp === '% PEDAZOS' || mkUp === '% CHIAS PT' || mkUp === '% PODRIDA PT' || mkUp === '% CASCARILLA PT') {
      const allMuestras = (recordData.controles['muestras_detalle'] && recordData.controles['muestras_detalle'].valor) ? recordData.controles['muestras_detalle'].valor : [];"""

if S in content:
    content = content.replace(S, R, 1)
    print("Replaced!")
else:
    print("Failed to find block")
    
# I will also update the fallback dynamic calculator to handle all those metrics just in case
S2 = """        if (mkUp === '% DANADAS') val = s.pct_dan;
        else if (mkUp === '% SEV. DANADAS') val = s.pct_sev;
        else if (mkUp === '% CHIPPED') val = s.pct_chipped;
        else if (mkUp === '% PEDAZOS') val = s.pct_pedazos;"""

R2 = """        if (mkUp === '% DANADAS') val = s.pct_dan;
        else if (mkUp === '% SEV. DANADAS') val = s.pct_sev;
        else if (mkUp === '% CHIPPED') val = s.pct_chipped;
        else if (mkUp === '% PEDAZOS') val = s.pct_pedazos;
        else if (mkUp === '% CHIAS PT') val = s.pct_chias;
        else if (mkUp === '% PODRIDA PT') val = s.pct_podrida;
        else if (mkUp === '% CASCARILLA PT') val = s.pct_cascarilla;"""

if S2 in content:
    content = content.replace(S2, R2, 1)
    print("Replaced S2!")
else:
    print("Failed to find block S2")

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
