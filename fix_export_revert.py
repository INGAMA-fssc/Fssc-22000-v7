import codecs

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'r', 'utf-8') as f:
    js = f.read()

bad_export = """            // Obtener el tipo de control (PCC o PPRO) de la metadata global
            const meta = (typeof RCCC_METADATA !== 'undefined' && RCCC_METADATA[code]) ? RCCC_METADATA[code] : null;
            let tipoTag = "";
            if (meta && meta.tipoControl && (meta.tipoControl === "PCC" || meta.tipoControl === "PPRO" || meta.tipoControl === "PPR-Op")) {
                tipoTag = ` (${meta.tipoControl})`;
            }

            let textWithTag = tituloCompleto;
            if (tipoTag && !textWithTag.includes(`(${meta.tipoControl})`)) {
                textWithTag += tipoTag;
            }

            const tituloFinal = textWithTag.startsWith(code) ? textWithTag : `${code} - ${textWithTag}`;"""

good_export = """            // Ya no forzamos sufijos genéricos. El título sincronizado desde la web (sidebar) 
            // ya viene con el texto original de Google Sheets (ej: "PCC-1", "PPRO-2", o nada si no aplica).
            const tituloFinal = tituloCompleto.startsWith(code) ? tituloCompleto : `${code} - ${tituloCompleto}`;"""

js = js.replace(bad_export, good_export)

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'w', 'utf-8') as f:
    f.write(js)
print('Fixed export_word.js: reverted forced tags.')
