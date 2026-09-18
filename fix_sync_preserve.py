import codecs
import re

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

    // NO forzamos sufijos genéricos. El nombre real de la hoja debe incluir el (PCC-1) o (PPRO-2) si aplica.
    meta.titulo = newTitle;
});"""

good_sync = """// --- SYNC TITLES CON NOMBRES REALES DE SHEETS ---
Object.keys(RCCC_METADATA).forEach(code => {
    const meta = RCCC_METADATA[code];
    const originalTitle = meta.titulo; // Default from metadata (which we hardcoded perfectly with PCC-X/PPRO-X)
    let newTitle = originalTitle; 

    // 1. Sync with real Google Sheet name if available
    const s = (window.SHEETS || []).find(x => x.codigo === code);
    if (s && s.nombre) {
        newTitle = code + " - " + s.nombre.toUpperCase();
    }

    // 2. Si el título original (hardcodeado en metadata) tenía una etiqueta específica (PCC-X o PPRO-X)
    // y el nuevo título sincronizado NO la tiene, SE LA AGREGAMOS para no perderla.
    const match = originalTitle.match(/\(PCC-\d+|\(PPRO-\d+|\(PPROP-\d+/);
    if (match) {
        // Encontramos que el original tenía un tag, ej: (PCC-01) o (PPRO-02)
        // Extraemos la etiqueta completa del original, asumiendo que termina con un paréntesis de cierre
        const tagMatch = originalTitle.match(/(\(PCC-[^)]+\)|\(PPRO-[^)]+\)|\(PPROP-[^)]+\))/);
        if (tagMatch && !newTitle.includes(tagMatch[1].replace(')', ''))) {
            // El nuevo título de Google Sheets NO lo traía, así que se lo concatenamos
            newTitle = newTitle + ' ' + tagMatch[1];
        }
    }

    meta.titulo = newTitle;
});"""

html = html.replace(bad_sync, good_sync)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('Fixed sync logic to PRESERVE specific PCC-X/PPRO-X tags.')
