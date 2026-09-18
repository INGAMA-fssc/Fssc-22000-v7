import codecs
import re

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'r', 'utf-8') as f:
    js = f.read()

# Update codes array to put RC.CC.1.1 first
bad_codes = """        const codes = Array.from(document.querySelectorAll('#sbTendenciasAccordion button[onclick^="switchRCCC"]'))
                           .map(el => {
                               const match = el.getAttribute('onclick').match(/switchRCCC\\('([^']+)'\\)/);
                               return match ? match[1] : null;
                           }).filter(Boolean);"""

good_codes = """        let codes = Array.from(document.querySelectorAll('#sbTendenciasAccordion button[onclick^="switchRCCC"]'))
                           .map(el => {
                               const match = el.getAttribute('onclick').match(/switchRCCC\\('([^']+)'\\)/);
                               return match ? match[1] : null;
                           }).filter(Boolean);
                           
        // Forzar RC.CC.1.1 para que vaya primero
        const idx11 = codes.indexOf("RC.CC.1.1");
        if (idx11 > 0) {
            codes.splice(idx11, 1);
            codes.unshift("RC.CC.1.1");
        }"""

js = js.replace(bad_codes, good_codes)

# Update title generation to include PPRO/PCC tags
bad_title = """            let tituloCompleto = code;
            const btnEl = document.querySelector(`#sbTendenciasAccordion button[onclick^="switchRCCC('${code}')"]`);
            if (btnEl) {
                const titleAttr = btnEl.getAttribute('title');
                if (titleAttr) {
                    tituloCompleto = titleAttr.split(' | ')[0];
                }
            }
            
            const tituloFinal = tituloCompleto.startsWith(code) ? tituloCompleto : `${code} - ${tituloCompleto}`;"""

good_title = """            let tituloCompleto = code;
            const btnEl = document.querySelector(`#sbTendenciasAccordion button[onclick^="switchRCCC('${code}')"]`);
            if (btnEl) {
                const titleAttr = btnEl.getAttribute('title');
                if (titleAttr) {
                    tituloCompleto = titleAttr.split(' | ')[0];
                }
            }
            
            // Extraer tag PCC o PPRO si existe en la metadata
            const meta = (typeof RCCC_METADATA !== 'undefined' && RCCC_METADATA[code]) ? RCCC_METADATA[code] : null;
            let tipoTag = "";
            if (meta && meta.tipoControl && (meta.tipoControl === "PCC" || meta.tipoControl === "PPRO" || meta.tipoControl === "PPR-Op")) {
                tipoTag = ` (${meta.tipoControl})`;
            }
            
            const tituloFinal = tituloCompleto.startsWith(code) ? tituloCompleto + tipoTag : `${code} - ${tituloCompleto}${tipoTag}`;"""

js = js.replace(bad_title, good_title)

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'w', 'utf-8') as f:
    f.write(js)
print('Done!')
