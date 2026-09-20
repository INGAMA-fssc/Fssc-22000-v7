import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

results = []

# --- 1. Revert currentCalidadTipo to currentTrazTipo in RC.CC.05 logic ---

S1 = "if (code === 'RC.CC.05' && typeof currentCalidadTipo !== 'undefined' && currentCalidadTipo !== 'TODOS') {"
R1 = "if (code === 'RC.CC.05' && typeof currentTrazTipo !== 'undefined' && currentTrazTipo !== 'TODOS') {"
if S1 in content:
    content = content.replace(S1, R1, 1)
    results.append("OK Step 1.1: getRCCCValForLot filter")
else:
    results.append("FAIL Step 1.1")

S1_2 = """        if (currentCalidadTipo === 'MEDIUM') return t.includes('MEDIUM');
        if (currentCalidadTipo === 'MIDGET') return t.includes('MIDGET');"""
R1_2 = """        if (currentTrazTipo === 'MEDIUM') return t.includes('MEDIUM');
        if (currentTrazTipo === 'MIDGET') return t.includes('MIDGET');"""
if S1_2 in content:
    content = content.replace(S1_2, R1_2, 1)
    results.append("OK Step 1.2: getRCCCValForLot filter inner")
else:
    results.append("FAIL Step 1.2")

S1_3 = "if (typeof currentCalidadTipo !== 'undefined' && currentCalidadTipo !== 'TODOS') {"
R1_3 = "if (typeof currentTrazTipo !== 'undefined' && currentTrazTipo !== 'TODOS') {"
if S1_3 in content:
    content = content.replace(S1_3, R1_3, 1)
    results.append("OK Step 1.3: renderRC_CC_05_Panel filter")
else:
    results.append("FAIL Step 1.3")

if S1_2 in content:
    content = content.replace(S1_2, R1_2, 1)
    results.append("OK Step 1.4: renderRC_CC_05_Panel filter inner")
else:
    results.append("FAIL Step 1.4")


# --- 2. Remove currentCalidadTipo definition and onCalidadTipoChange ---

S2 = """var currentCalidadTipo = "TODOS"; // 'TODOS' | 'MEDIUM' | 'MIDGET'

function onCalidadTipoChange(tipo) {
  currentCalidadTipo = tipo;
  const selCal = document.getElementById('calidadTipoSelect');
  if (selCal) selCal.value = tipo;
  if (typeof renderCalidadTabContent === 'function') renderCalidadTabContent();
}"""
R2 = ""
if S2 in content:
    content = content.replace(S2, R2, 1)
    results.append("OK Step 2: Remove currentCalidadTipo block")
else:
    results.append("FAIL Step 2")

# --- 3. Update onTrazTipoChange to render both ---

S3 = """function onTrazTipoChange(tipo) {
  currentTrazTipo = tipo;
  const sel = document.getElementById('trazTipoSelect');
  if (sel) sel.value = tipo;
  if (typeof renderTrazTabContent === 'function') renderTrazTabContent();
}"""
R3 = """function onTrazTipoChange(tipo) {
  currentTrazTipo = tipo;
  const sel = document.getElementById('trazTipoSelect');
  if (sel) sel.value = tipo;
  const selCal = document.getElementById('calidadTipoSelect');
  if (selCal) selCal.value = tipo;
  if (typeof renderTrazTabContent === 'function') renderTrazTabContent();
  if (typeof renderCalidadTabContent === 'function') renderCalidadTabContent();
}"""
if S3 in content:
    content = content.replace(S3, R3, 1)
    results.append("OK Step 3: Update onTrazTipoChange")
else:
    results.append("FAIL Step 3")


# --- 4. Update the Select HTML in Calidad Tab Header ---
S4 = """<select id="calidadTipoSelect" onchange="onCalidadTipoChange(this.value)" """
R4 = """<select id="calidadTipoSelect" onchange="onTrazTipoChange(this.value)" """
if S4 in content:
    content = content.replace(S4, R4, 1)
    results.append("OK Step 4: Update Calidad HTML Select")
else:
    results.append("FAIL Step 4")


# --- 5. Remove currentTrazTipo from Timeline / Other registers ---
# We will do this via Regex replacements for the specific blocks.

# 5.1 getDatesByTipo
S5_1 = """            const getDatesByTipo = () => {
                if (currentTrazTipo === 'TODOS') return null;
                let validDates = new Set();
                let pd03Data = getTabData('RC.PD.03', currentTrazLote);
                if (pd03Data && pd03Data.tabla_rows) {
                    pd03Data.tabla_rows.forEach(r => {
                        let ok = (currentTrazTipo === 'MEDIUM' && (r.medium_kg||0) > 0) ||
                                 (currentTrazTipo === 'MIDGET' && (r.midget_kg||0) > 0);
                        if (ok && r.fecha) validDates.add(r.fecha.trim());
                    });
                }
                let pd05Data = getTabData('RC.PD.05', currentTrazLote);
                if (pd05Data && pd05Data.tabla_rows) {
                    pd05Data.tabla_rows.forEach(r => {
                        let ok = (currentTrazTipo === 'MEDIUM' && (r.medium_kg||0) > 0) ||
                                 (currentTrazTipo === 'MIDGET' && (r.midget_kg||0) > 0);
                        if (ok && r.fecha) validDates.add(r.fecha.trim());
                    });
                }
                let cc08Raw = getTabData('RC.CC.08', currentTrazLote);
                if (cc08Raw && cc08Raw.controles && cc08Raw.controles.tipos_por_fecha && cc08Raw.controles.tipos_por_fecha.valor) {
                    Object.entries(cc08Raw.controles.tipos_por_fecha.valor).forEach(([fecha, tipos]) => {
                        if (tipos.some(t => t.toUpperCase().includes(currentTrazTipo)))
                            validDates.add(fecha.trim());
                    });
                }
                let cc17Raw = getTabData('RC.CC.17', currentTrazLote);
                if (cc17Raw && cc17Raw.controles && cc17Raw.controles['Filas Autoclave'] && cc17Raw.controles['Filas Autoclave'].valor) {
                    cc17Raw.controles['Filas Autoclave'].valor.forEach(r => {
                        if (r.tipo && r.tipo.toUpperCase().includes(currentTrazTipo) && r.fecha)
                            validDates.add(r.fecha.trim());
                    });
                }
                return validDates;
            };"""
R5_1 = """            const getDatesByTipo = () => { return null; };"""
if S5_1 in content:
    content = content.replace(S5_1, R5_1, 1)
    results.append("OK Step 5.1: getDatesByTipo")
else:
    results.append("FAIL Step 5.1")


# 5.2 filterLabelsByTipo
S5_2 = """            const filterLabelsByTipo = (labels) => {
                if (currentTrazTipo === 'TODOS' || !labels || labels.length === 0) return labels;
                const valid = getDatesByTipo();
                if (!valid || valid.size === 0) return labels;
                return labels.filter(L => {
                    const cleanL = L.trim();
                    return valid.has(cleanL);
                });
            };"""
R5_2 = """            const filterLabelsByTipo = (labels) => {
                return labels;
            };"""
if S5_2 in content:
    content = content.replace(S5_2, R5_2, 1)
    results.append("OK Step 5.2: filterLabelsByTipo")
else:
    results.append("FAIL Step 5.2")

# 5.3 timeline RC.PD.03 filter
S5_3 = """            if (currentTrazTipo === 'MEDIUM') {
                filteredRows = filteredRows.filter(r => r.medium_kg > 0);
            } else if (currentTrazTipo === 'MIDGET') {
                filteredRows = filteredRows.filter(r => r.midget_kg > 0);
            }"""
if content.count(S5_3) >= 1:
    content = content.replace(S5_3, "")
    results.append("OK Step 5.3: RC.PD.03 & RC.PD.05 timeline filters removed")
else:
    results.append("FAIL Step 5.3")


# 5.4 timeline RC.CC.17 filter
S5_4 = """                if (currentTrazTipo !== 'TODOS' && filasAuto && filasAuto.length > 0) {
                    let filteredFilas = filasAuto.filter(r => r.tipo && r.tipo.toUpperCase().includes(currentTrazTipo));
                    let filteredFechas = [...new Set(filteredFilas.map(r => r.fecha).filter(f => f))];
                    labels = filteredFechas.length > 0 ? filteredFechas : ['-'];
                } else {
                    labels = getCcLabels(def.code);
                }"""
R5_4 = """                labels = getCcLabels(def.code);"""
if S5_4 in content:
    content = content.replace(S5_4, R5_4, 1)
    results.append("OK Step 5.4: RC.CC.17 filter removed")
else:
    results.append("FAIL Step 5.4")


# 5.5 timeline RC.CC.08 filter
S5_5 = """                if (currentTrazTipo !== 'TODOS') {
                    labels = labels.filter(L => {
                        const tipos = tiposPorFecha08[L] || [];
                        return tipos.some(t => t.toUpperCase().includes(currentTrazTipo));
                    });
                }"""
if S5_5 in content:
    content = content.replace(S5_5, "")
    results.append("OK Step 5.5: RC.CC.08 filter removed")
else:
    results.append("FAIL Step 5.5")


with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

for r in results:
    print(r)
