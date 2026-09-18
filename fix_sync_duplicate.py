import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# Fix RC.PD.05 title first
html = html.replace(
    'titulo: "RC.PD.05 - CONTROL DE INGRESO DE ALMENDRA A CILINDROS"',
    'titulo: "RC.PD.05 - CONTROL DE INGRESO DE ALMENDRA A CILINDROS (PPRO-04)"'
)

# Extract the bad sync block
idx = html.find('// --- SYNC TITLES CON NOMBRES REALES DE SHEETS ---')
end_idx = html.find('});', idx) + 3
bad_sync = html[idx:end_idx]

good_sync = """// --- SYNC TITLES CON NOMBRES REALES DE SHEETS ---
Object.keys(RCCC_METADATA).forEach(code => {
    const meta = RCCC_METADATA[code];
    const originalTitle = meta.titulo; // Título hardcodeado perfecto como fuente de verdad para la etiqueta
    let newTitle = originalTitle; 

    // 1. Obtener nombre real de Google Sheets
    const s = (window.SHEETS || []).find(x => x.codigo === code);
    if (s && s.nombre) {
        newTitle = code + " - " + s.nombre.toUpperCase();
    }

    // 2. Limpiar CUALQUIER etiqueta vieja o mal escrita que venga de Google Sheets
    // Esto borra cosas como " - PPROP-02", "(PPRO-04)", " PCC-1", etc. para evitar duplicados.
    newTitle = newTitle.replace(/\\s*[-\\(]*\\s*PPROP?-\\d+\\s*\\)?/g, '');
    newTitle = newTitle.replace(/\\s*[-\\(]*\\s*PCC-\\d+\\s*\\)?/g, '');

    // 3. Extraer la etiqueta CORRECTA del título original (si es que tiene una) y ponérsela
    const tagMatch = originalTitle.match(/(\\(PCC-\\d+\\)|\\(PPRO-\\d+\\)|\\(PPROP-\\d+\\))/);
    if (tagMatch) {
        newTitle = newTitle.trim() + ' ' + tagMatch[1];
    }

    meta.titulo = newTitle.trim();
});"""

html = html.replace(bad_sync, good_sync)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('Fixed sync logic with string.replace')
