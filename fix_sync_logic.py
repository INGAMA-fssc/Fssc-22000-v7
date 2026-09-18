import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

bad_block = """// --- SYNC TITLES CON NOMBRES REALES DE SHEETS ---
Object.keys(RCCC_METADATA).forEach(code => {
    const s = (window.SHEETS || []).find(x => x.codigo === code);
    if (s && s.nombre) {
        RCCC_METADATA[code].titulo = code + " - " + s.nombre.toUpperCase();
    }
});"""

good_block = """// --- SYNC TITLES CON NOMBRES REALES DE SHEETS ---
Object.keys(RCCC_METADATA).forEach(code => {
    const meta = RCCC_METADATA[code];
    let newTitle = meta.titulo; // Default from metadata

    // 1. Sync with real Google Sheet name if available
    const s = (window.SHEETS || []).find(x => x.codigo === code);
    if (s && s.nombre) {
        newTitle = code + " - " + s.nombre.toUpperCase();
    }

    // 2. Append (PCC) or (PPRO) if defined in metadata and not already in the title
    if (meta.tipoControl && (meta.tipoControl === "PCC" || meta.tipoControl === "PPRO" || meta.tipoControl === "PPR-Op")) {
        if (!newTitle.includes(`(${meta.tipoControl})`)) {
            newTitle = newTitle + ` (${meta.tipoControl})`;
        }
    }

    meta.titulo = newTitle;
});"""

html = html.replace(bad_block, good_block)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('Fixed sync logic in index.html')
