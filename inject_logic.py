import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

logic_block = """
  // -- Lógica de Filtrado por Tipo (MEDIUM/MIDGET) --
  const currentTipo = (typeof window.currentTrazTipo !== 'undefined') ? window.currentTrazTipo.toUpperCase() : 'TODOS';
  const isMedium = currentTipo === 'MEDIUM';
  const isMidget = currentTipo === 'MIDGET';
  
  // Buscar qué PLLAs tienen el tipo seleccionado en RC.PD.07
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

  function filterPllas(rowsArr) {
    if (!validPllas) return rowsArr;
    return rowsArr.filter(r => r.plla && validPllas.has(r.plla.toString()));
  }
  
  function getTipoKg(r, defaultKg) {
    if (isMedium && r.medium_kg !== undefined) return r.medium_kg.toLocaleString('en-US');
    if (isMidget && r.midget_kg !== undefined) return r.midget_kg.toLocaleString('en-US');
    return defaultKg;
  }
"""

# Let's inject it at the beginning of renderTrazTabContent
# Search for function renderTrazTabContent() {
pattern = r'(function renderTrazTabContent\(\)\s*\{)'
match = re.search(pattern, content)

if match:
    # Inject it right after
    content = content[:match.end()] + "\n" + logic_block + content[match.end():]
    with codecs.open('index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Logic successfully injected!")
else:
    print("Function renderTrazTabContent not found.")
