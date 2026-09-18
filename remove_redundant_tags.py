import codecs

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'r', 'utf-8') as f:
    js = f.read()

bad_title = """            // Extraer tag PCC o PPRO si existe en la metadata
            const meta = (typeof RCCC_METADATA !== 'undefined' && RCCC_METADATA[code]) ? RCCC_METADATA[code] : null;
            let tipoTag = "";
            if (meta && meta.tipoControl && (meta.tipoControl === "PCC" || meta.tipoControl === "PPRO" || meta.tipoControl === "PPR-Op")) {
                tipoTag = ` (${meta.tipoControl})`;
            }
            
            const tituloFinal = tituloCompleto.startsWith(code) ? tituloCompleto + tipoTag : `${code} - ${tituloCompleto}${tipoTag}`;"""

good_title = """            // Usamos el tituloCompleto que ya viene sincronizado con el nombre real de la hoja (que incluye PCC/PPRO)
            const tituloFinal = tituloCompleto.startsWith(code) ? tituloCompleto : `${code} - ${tituloCompleto}`;"""

js = js.replace(bad_title, good_title)

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'w', 'utf-8') as f:
    f.write(js)
print('Done!')
