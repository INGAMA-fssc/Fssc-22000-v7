import codecs
import sys
sys.stdout.reconfigure(encoding='utf-8')

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

results = []

# ---- 1. Add currentTrazTipo variable after currentTrazLote ----
OLD1 = 'var currentTrazTab = 1;\r\nvar currentTrazLote = "RG 01-CV";\r\nvar currentTrazViewMode = "dashboard"; // \'dashboard\' o \'sheet\''
NEW1 = 'var currentTrazTab = 1;\r\nvar currentTrazLote = "RG 01-CV";\r\nvar currentTrazTipo = "TODOS"; // \'TODOS\' | \'MEDIUM\' | \'MIDGET\'\r\nvar currentTrazViewMode = "dashboard"; // \'dashboard\' o \'sheet\''
if OLD1 in content:
    content = content.replace(OLD1, NEW1, 1)
    results.append('OK Step 1: added currentTrazTipo var')
else:
    results.append('FAIL Step 1 - not found')

# ---- 2. Add onTrazTipoChange after onTrazLoteChange ----
OLD2 = '  renderTrazTabContent();\r\n}\r\n\r\nfunction setTrazViewMode(mode)'
NEW2 = '  renderTrazTabContent();\r\n}\r\n\r\nfunction onTrazTipoChange(tipo) {\r\n  currentTrazTipo = tipo;\r\n  const sel = document.getElementById(\'trazTipoSelect\');\r\n  if (sel) sel.value = tipo;\r\n  renderTrazTabContent();\r\n}\r\n\r\nfunction setTrazViewMode(mode)'
if OLD2 in content:
    content = content.replace(OLD2, NEW2, 1)
    results.append('OK Step 2: added onTrazTipoChange function')
else:
    results.append('FAIL Step 2 - not found')

# ---- 3. Add TIPO dropdown in visible UI after lote select ----
OLD3 = '            <option value="RG 01-CV">\U0001f4e6 Lote: RG 01-CV</option>\r\n          </select>\r\n          </div>\r\n          <div class="tab-row"'
NEW3 = '            <option value="RG 01-CV">\U0001f4e6 Lote: RG 01-CV</option>\r\n          </select>\r\n          <span style="font-size:12px; font-weight:700; color:var(--ink-600); margin-left:14px;">TIPO:</span>\r\n          <select id="trazTipoSelect" onchange="onTrazTipoChange(this.value)" style="padding:8px 14px; border-radius:6px; background:rgba(15,23,42,0.8); color:var(--ink-900); border:1px solid var(--accent); font-weight:700; font-size:13px; cursor:pointer;">\r\n            <option value="TODOS">\U0001f310 Todos</option>\r\n            <option value="MEDIUM">\U0001f7e1 Solo Medium</option>\r\n            <option value="MIDGET">\U0001f535 Solo Midget</option>\r\n          </select>\r\n          </div>\r\n          <div class="tab-row"'
if OLD3 in content:
    content = content.replace(OLD3, NEW3, 1)
    results.append('OK Step 3: added TIPO dropdown to UI')
else:
    results.append('FAIL Step 3 - not found')

# ---- 4. Fix getUniquePd05Dates to filter by medium_kg/midget_kg ----
OLD4 = "            const getUniquePd05Dates = () => {\r\n                let pdData = getTabData('RC.PD.05', currentTrazLote);\r\n                let labels = [];\r\n                if (pdData && pdData.tabla_rows && pdData.tabla_rows.length > 0) {\r\n                    labels = pdData.tabla_rows.map(r => r.fecha);\r\n                }\r\n                let unq = [...new Set(labels)];\r\n                return unq.filter(d => d && !d.startsWith('M'));\r\n            };"
NEW4 = "            const getUniquePd05Dates = () => {\r\n                let pdData = getTabData('RC.PD.05', currentTrazLote);\r\n                let labels = [];\r\n                if (pdData && pdData.tabla_rows && pdData.tabla_rows.length > 0) {\r\n                    let filteredRows = pdData.tabla_rows;\r\n                    if (currentTrazTipo === 'MEDIUM') {\r\n                        filteredRows = filteredRows.filter(r => (r.medium_kg || 0) > 0);\r\n                    } else if (currentTrazTipo === 'MIDGET') {\r\n                        filteredRows = filteredRows.filter(r => (r.midget_kg || 0) > 0);\r\n                    }\r\n                    labels = filteredRows.map(r => r.fecha);\r\n                }\r\n                let unq = [...new Set(labels)];\r\n                return unq.filter(d => d && !d.startsWith('M'));\r\n            };"
if OLD4 in content:
    content = content.replace(OLD4, NEW4, 1)
    results.append('OK Step 4: fixed getUniquePd05Dates')
else:
    results.append('FAIL Step 4 - not found')

# ---- 5. Fix RC.CC.08 rendering to filter by tipos_por_fecha ----
OLD5 = "            } else if (def.code === 'RC.CC.08') {\r\n                labels = getCcLabels(def.code);\r\n                theadHtml = `<tr>\r\n                    <th style=\"width:100px; text-align:center; border:1px solid #000; padding:2px; font-size:8pt; background:#ffffff;\">FECHA</th>\r\n                    <th style=\"text-align:center; border:1px solid #000; padding:2px; font-size:8pt; background:#ffffff;\">RESULTADO</th>\r\n                </tr>`;\r\n                labels.forEach((L, i) => {\r\n                    rowsHtml += `<tr>\r\n                        <td style=\"text-align:center; border:1px solid #000; padding:2px; font-size:8pt; font-weight:bold;\">${L}</td>\r\n                        <td style=\"text-align:center; border:1px solid #000; padding:2px; font-size:8pt;\">Todos los parametros de control de inocuidad y calidad estan dentro los estandares de la empresa</td>\r\n                    </tr>`;\r\n                });"
NEW5 = "            } else if (def.code === 'RC.CC.08') {\r\n                let cc08Raw = getTabData('RC.CC.08', currentTrazLote);\r\n                let tiposPorFecha08 = (cc08Raw && cc08Raw.tipos_por_fecha) ? cc08Raw.tipos_por_fecha : {};\r\n                labels = getCcLabels(def.code);\r\n                if (currentTrazTipo !== 'TODOS') {\r\n                    labels = labels.filter(L => {\r\n                        const tipos = tiposPorFecha08[L] || [];\r\n                        return tipos.some(t => t.toUpperCase().includes(currentTrazTipo));\r\n                    });\r\n                }\r\n                if (labels.length === 0) labels = ['-'];\r\n                theadHtml = `<tr>\r\n                    <th style=\"width:100px; text-align:center; border:1px solid #000; padding:2px; font-size:8pt; background:#ffffff;\">FECHA</th>\r\n                    <th style=\"text-align:center; border:1px solid #000; padding:2px; font-size:8pt; background:#ffffff;\">RESULTADO</th>\r\n                </tr>`;\r\n                labels.forEach((L, i) => {\r\n                    rowsHtml += `<tr>\r\n                        <td style=\"text-align:center; border:1px solid #000; padding:2px; font-size:8pt; font-weight:bold;\">${L}</td>\r\n                        <td style=\"text-align:center; border:1px solid #000; padding:2px; font-size:8pt;\">Todos los parametros de control de inocuidad y calidad estan dentro los estandares de la empresa</td>\r\n                    </tr>`;\r\n                });"
if OLD5 in content:
    content = content.replace(OLD5, NEW5, 1)
    results.append('OK Step 5: fixed RC.CC.08 rendering')
else:
    results.append('FAIL Step 5 - not found')

# ---- 6. Fix RC.CC.17 rendering to filter by tipo in Filas Autoclave ----
OLD6 = "            } else if (def.code === 'RC.CC.17') {\r\n                labels = getCcLabels(def.code);\r\n                theadHtml = `<tr>\r\n                    <th style=\"width:100px; text-align:center; border:1px solid #000; padding:2px; font-size:8pt; background:#ffffff;\">FECHA</th>\r\n                    <th style=\"text-align:center; border:1px solid #000; padding:2px; font-size:8pt; background:#ffffff;\">RESULTADO</th>\r\n                </tr>`;\r\n                labels.forEach((L, i) => {\r\n                    rowsHtml += `<tr>\r\n                        <td style=\"text-align:center; border:1px solid #000; padding:4px; font-weight:bold;\">${L}</td>\r\n                        <td style=\"text-align:center; border:1px solid #000; padding:2px; font-size:8pt;\">Se encuentra dentro de los limites y parametros establecidos por las normas de seguridad, inocuidad y calidad</td>\r\n                    </tr>`;\r\n                });"
NEW6 = "            } else if (def.code === 'RC.CC.17') {\r\n                let cc17Raw = getTabData('RC.CC.17', currentTrazLote);\r\n                let filasAuto = (cc17Raw && cc17Raw['Filas Autoclave']) ? cc17Raw['Filas Autoclave'] : null;\r\n                if (currentTrazTipo !== 'TODOS' && filasAuto && filasAuto.length > 0) {\r\n                    let filteredFilas = filasAuto.filter(r => r.tipo && r.tipo.toUpperCase().includes(currentTrazTipo));\r\n                    let filteredFechas = [...new Set(filteredFilas.map(r => r.fecha).filter(f => f))];\r\n                    labels = filteredFechas.length > 0 ? filteredFechas : ['-'];\r\n                } else {\r\n                    labels = getCcLabels(def.code);\r\n                }\r\n                if (labels.length === 0) labels = ['-'];\r\n                theadHtml = `<tr>\r\n                    <th style=\"width:100px; text-align:center; border:1px solid #000; padding:2px; font-size:8pt; background:#ffffff;\">FECHA</th>\r\n                    <th style=\"text-align:center; border:1px solid #000; padding:2px; font-size:8pt; background:#ffffff;\">RESULTADO</th>\r\n                </tr>`;\r\n                labels.forEach((L, i) => {\r\n                    rowsHtml += `<tr>\r\n                        <td style=\"text-align:center; border:1px solid #000; padding:4px; font-weight:bold;\">${L}</td>\r\n                        <td style=\"text-align:center; border:1px solid #000; padding:2px; font-size:8pt;\">Se encuentra dentro de los limites y parametros establecidos por las normas de seguridad, inocuidad y calidad</td>\r\n                    </tr>`;\r\n                });"
if OLD6 in content:
    content = content.replace(OLD6, NEW6, 1)
    results.append('OK Step 6: fixed RC.CC.17 rendering')
else:
    results.append('FAIL Step 6 - not found')

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

for r in results:
    print(r)
print('Script complete.')
