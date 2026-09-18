import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

bad_sync = """// --- SYNC TITLES CON NOMBRES REALES DE SHEETS ---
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

good_sync = """// --- SYNC TITLES CON NOMBRES REALES DE SHEETS ---
Object.keys(RCCC_METADATA).forEach(code => {
    const meta = RCCC_METADATA[code];
    let newTitle = meta.titulo; // Default from metadata

    // 1. Sync with real Google Sheet name if available
    const s = (window.SHEETS || []).find(x => x.codigo === code);
    if (s && s.nombre) {
        newTitle = code + " - " + s.nombre.toUpperCase();
    }

    // NO forzamos sufijos genéricos. El nombre real de la hoja debe incluir el (PCC-1) o (PPRO-2) si aplica.
    meta.titulo = newTitle;
});"""

html = html.replace(bad_sync, good_sync)

bad_btn = 'title="${reg.fullTitle} | ${reg.code}"'
good_btn = 'title="${(typeof RCCC_METADATA !== \'undefined\' && RCCC_METADATA[reg.code] && RCCC_METADATA[reg.code].titulo) ? RCCC_METADATA[reg.code].titulo : reg.fullTitle} | ${reg.code}"'

html = html.replace(bad_btn, good_btn)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('Fixed index.html: removed forced tags and synced sidebar button titles.')
