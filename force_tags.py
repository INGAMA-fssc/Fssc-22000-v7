import codecs

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'r', 'utf-8') as f:
    js = f.read()

bad_title = """            // Usamos el tituloCompleto que ya viene sincronizado con el nombre real de la hoja (que incluye PCC/PPRO)
            const tituloFinal = tituloCompleto.startsWith(code) ? tituloCompleto : `${code} - ${tituloCompleto}`;"""

good_title = """            // Obtener el tipo de control (PCC o PPRO) de la metadata global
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

js = js.replace(bad_title, good_title)

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'w', 'utf-8') as f:
    f.write(js)
print('Fixed export_word.js to explicitly append PCC/PPRO')
