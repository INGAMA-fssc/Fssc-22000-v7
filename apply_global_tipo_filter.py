import codecs, sys
sys.stdout.reconfigure(encoding='utf-8')

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

results = []

# ================================================================
# STEP 1: Inject getDatesByTipo() + filterLabelsByTipo() helpers
# ================================================================
INJECT_MARKER = "// Helper to get unique dates\r\n                const getUniquePd03Dates"
HELPER_FUNCS = """// Helper to get valid dates by tipo (TODOS / MEDIUM / MIDGET) - fuentes maestras
            const getDatesByTipo = () => {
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
                if (cc08Raw && cc08Raw.tipos_por_fecha) {
                    Object.entries(cc08Raw.tipos_por_fecha).forEach(([fecha, tipos]) => {
                        if (tipos.some(t => t.toUpperCase().includes(currentTrazTipo)))
                            validDates.add(fecha.trim());
                    });
                }
                let cc17Raw = getTabData('RC.CC.17', currentTrazLote);
                if (cc17Raw && cc17Raw['Filas Autoclave']) {
                    cc17Raw['Filas Autoclave'].forEach(r => {
                        if (r.tipo && r.tipo.toUpperCase().includes(currentTrazTipo) && r.fecha)
                            validDates.add(r.fecha.trim());
                    });
                }
                return validDates;
            };

            const filterLabelsByTipo = (labels) => {
                if (currentTrazTipo === 'TODOS' || !labels || labels.length === 0) return labels;
                const valid = getDatesByTipo();
                if (!valid || valid.size === 0) return labels;
                return labels.filter(L => {
                    const norm = L.trim().replace(/-/g, '/');
                    return valid.has(L.trim()) || valid.has(norm) ||
                           [...valid].some(vd => vd.replace(/-/g, '/') === norm ||
                                                 vd.replace(/\//g, '-') === L.trim());
                });
            };

            // Helper to get unique dates\r\n                const getUniquePd03Dates"""

if INJECT_MARKER in content:
    content = content.replace(INJECT_MARKER, HELPER_FUNCS, 1)
    results.append('OK Step 1: helpers injected')
else:
    results.append('FAIL Step 1: marker not found')

# ================================================================
# STEP 2: Wrap getCcLabels for ALL registers that use it
# ================================================================
# Each block starts: } else if (def.code === 'RC.CC.XX') {\r\n                labels = getCcLabels(def.code);
# We wrap with filterLabelsByTipo(...)
import re

# Simple string replacement for each register code
codes_to_wrap = [
    'RC.CC.1.1', 'RC.CC.01', 'RC.CC.02', 'RC.CC.04',
    'RC.CC.05', 'RC.CC.06', 'RC.CC.07', 'RC.CC.09',
    'RC.CC.10', 'RC.CC.11', 'RC.CC.13'
]

for code in codes_to_wrap:
    # RC.CC.1.1 block uses `if` not `} else if`
    if code == 'RC.CC.1.1':
        old = "if (def.code === 'RC.CC.1.1') {\r\n                labels = getCcLabels(def.code);"
        new = "if (def.code === 'RC.CC.1.1') {\r\n                labels = filterLabelsByTipo(getCcLabels(def.code));"
    else:
        old = "} else if (def.code === '" + code + "') {\r\n                labels = getCcLabels(def.code);"
        new = "} else if (def.code === '" + code + "') {\r\n                labels = filterLabelsByTipo(getCcLabels(def.code));"
    if old in content:
        content = content.replace(old, new, 1)
        results.append('OK Step 2-' + code + ': wrapped with filterLabelsByTipo')
    else:
        results.append('  skip ' + code + ': different pattern (may already be done or uses different label logic)')

# ================================================================
# STEP 3: RC.PD.09 (uses getPdLabels)
# ================================================================
OLD_PD09 = "} else if (def.code === 'RC.PD.09') {\r\n                labels = getPdLabels(def.code, 'Fecha Ingreso');"
NEW_PD09 = "} else if (def.code === 'RC.PD.09') {\r\n                labels = filterLabelsByTipo(getPdLabels(def.code, 'Fecha Ingreso'));"
if OLD_PD09 in content:
    content = content.replace(OLD_PD09, NEW_PD09, 1)
    results.append('OK Step 3: RC.PD.09 wrapped')
else:
    results.append('  skip RC.PD.09: different pattern')

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

for r in results:
    print(r)
print('\nDone.')
