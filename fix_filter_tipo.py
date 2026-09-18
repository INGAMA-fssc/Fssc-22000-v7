import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

old_str = """  function filterPllas(rowsArr) {
    let filtered = rowsArr;
    if (validPllas) {
      filtered = filtered.filter(r => r.plla && validPllas.has(r.plla.toString()));
    }
    // Filtro por tipo (desde PD.07 en adelante, leyendo r.tipo directamente)
    if (currentTrazTipo !== 'TODOS') {
      filtered = filtered.filter(r => {
        if (!r.tipo) return false;
        const t = String(r.tipo).toLowerCase();
        if (currentTrazTipo === 'MEDIUM') return t.includes('medium');
        if (currentTrazTipo === 'MIDGET') return t.includes('midget');
        return true;
      });
    }
    return filtered;
  }"""

new_str = """  function filterPllas(rowsArr) {
    let filtered = rowsArr;
    if (validPllas) {
      filtered = filtered.filter(r => r.plla && validPllas.has(r.plla.toString()));
    }
    return filtered;
  }"""

content = content.replace(old_str.replace('\n', '\r\n'), new_str.replace('\n', '\r\n'))
content = content.replace(old_str, new_str)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("filterPllas fixed.")
