import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Step 1: Add currentCalidadTipo and onCalidadTipoChange
S1 = "var currentTrazTipo = \"TODOS\"; // 'TODOS' | 'MEDIUM' | 'MIDGET'"
R1 = """var currentTrazTipo = "TODOS"; // 'TODOS' | 'MEDIUM' | 'MIDGET'
var currentCalidadTipo = "TODOS"; // 'TODOS' | 'MEDIUM' | 'MIDGET'

function onCalidadTipoChange(tipo) {
  currentCalidadTipo = tipo;
  const selCal = document.getElementById('calidadTipoSelect');
  if (selCal) selCal.value = tipo;
  if (typeof renderCalidadTabContent === 'function') renderCalidadTabContent();
}"""
if S1 in content:
    content = content.replace(S1, R1, 1)
    print("Step 1 OK")
else:
    print("Step 1 FAIL")


# Step 2: Remove cross-contamination in onTrazTipoChange
S2 = """function onTrazTipoChange(tipo) {
  currentTrazTipo = tipo;
  const sel = document.getElementById('trazTipoSelect');
  if (sel) sel.value = tipo;
  const selCal = document.getElementById('calidadTipoSelect');
  if (selCal) selCal.value = tipo;
  if (typeof renderTrazTabContent === 'function') renderTrazTabContent();
  if (typeof renderCalidadTabContent === 'function') renderCalidadTabContent();
}"""
R2 = """function onTrazTipoChange(tipo) {
  currentTrazTipo = tipo;
  const sel = document.getElementById('trazTipoSelect');
  if (sel) sel.value = tipo;
  if (typeof renderTrazTabContent === 'function') renderTrazTabContent();
}"""
if S2 in content:
    content = content.replace(S2, R2, 1)
    print("Step 2 OK")
else:
    print("Step 2 FAIL")


# Step 3: Change getRCCCValForLot to use currentCalidadTipo
S3 = "  if (code === 'RC.CC.05' && typeof currentTrazTipo !== 'undefined' && currentTrazTipo !== 'TODOS') {"
R3 = "  if (code === 'RC.CC.05' && typeof currentCalidadTipo !== 'undefined' && currentCalidadTipo !== 'TODOS') {"
if S3 in content:
    content = content.replace(S3, R3, 1)
    print("Step 3 OK")
else:
    print("Step 3 FAIL")

S3_1 = "        if (currentTrazTipo === 'MEDIUM') return t.includes('MEDIUM');\n        if (currentTrazTipo === 'MIDGET') return t.includes('MIDGET');"
R3_1 = "        if (currentCalidadTipo === 'MEDIUM') return t.includes('MEDIUM');\n        if (currentCalidadTipo === 'MIDGET') return t.includes('MIDGET');"
if S3_1 in content:
    content = content.replace(S3_1, R3_1, 1)
    print("Step 3.1 OK")
else:
    print("Step 3.1 FAIL")


# Step 4: Change renderRC_CC_05_Panel to use currentCalidadTipo
S4 = "        if (typeof currentTrazTipo !== 'undefined' && currentTrazTipo !== 'TODOS') {"
R4 = "        if (typeof currentCalidadTipo !== 'undefined' && currentCalidadTipo !== 'TODOS') {"
if S4 in content:
    content = content.replace(S4, R4, 1)
    print("Step 4 OK")
else:
    print("Step 4 FAIL")

# It will find another instance of S3_1 in content because I patched it twice
if S3_1 in content:
    content = content.replace(S3_1, R3_1, 1)
    print("Step 4.1 OK")
else:
    print("Step 4.1 FAIL")


# Step 5: Update the HTML select to call onCalidadTipoChange
S5 = "<select id=\"calidadTipoSelect\" onchange=\"onTrazTipoChange(this.value)\""
R5 = "<select id=\"calidadTipoSelect\" onchange=\"onCalidadTipoChange(this.value)\""
if S5 in content:
    content = content.replace(S5, R5, 1)
    print("Step 5 OK")
else:
    print("Step 5 FAIL")


with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
