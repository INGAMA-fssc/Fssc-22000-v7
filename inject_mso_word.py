import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

start_idx = content.find('function exportTrazabilidadToWord()')
if start_idx != -1:
    end_idx = content.find('</script>', start_idx)
    
    new_func = """function exportTrazabilidadToWord() {
    const reportPanel = document.getElementById('trazContentPanel');
    if (!reportPanel) return;
    
    // Obtener el HTML
    const htmlContent = reportPanel.innerHTML;
    
    // Generar el nombre del archivo
    let fileName = `RC.TR.0${currentTrazTab} - ${currentTrazLote}.doc`;
    
    // Determinar orientación (RC.TR.01 es horizontal)
    const isLandscape = (currentTrazTab === 1);
    const sectionClass = isLandscape ? "SectionLandscape" : "SectionPortrait";
    
    // Estilos MSO para Word (Control de página, márgenes y sin espacios en párrafos)
    const msoStyles = `
    <style>
        @page SectionPortrait {
            size: 8.27in 11.69in; /* A4 Vertical */
            margin: 0.5in 0.5in 0.5in 0.5in;
            mso-header-margin: 0.5in;
            mso-footer-margin: 0.5in;
            mso-paper-source: 0;
        }
        @page SectionLandscape {
            size: 11.69in 8.27in; /* A4 Horizontal */
            margin: 0.5in 0.5in 0.5in 0.5in;
            mso-header-margin: 0.5in;
            mso-footer-margin: 0.5in;
            mso-page-orientation: landscape;
        }
        div.SectionPortrait { page: SectionPortrait; }
        div.SectionLandscape { page: SectionLandscape; }
        
        /* Eliminar espacios y forzar que todo encaje en 1 */
        body, p, h1, h2, h3, h4, h5, h6, div {
            margin: 0 !important;
            padding: 0 !important;
            line-height: 1.0 !important;
            mso-line-height-rule: exactly;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        td, th {
            padding: 2px !important; 
        }
    </style>
    `;
    
    // Cabeceras para que MS Word lo interprete correctamente
    const header = "<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word' xmlns='http://www.w3.org/TR/REC-html40'>" +
                   "<head><meta charset='utf-8'><title>" + fileName + "</title>" + msoStyles + "</head><body>" +
                   "<div class='" + sectionClass + "'>";
    const footer = "</div></body></html>";
    const sourceHTML = header + htmlContent + footer;
    
    const source = 'data:application/vnd.ms-word;charset=utf-8,' + encodeURIComponent(sourceHTML);
    const fileDownload = document.createElement("a");
    document.body.appendChild(fileDownload);
    fileDownload.href = source;
    fileDownload.download = fileName;
    fileDownload.click();
    document.body.removeChild(fileDownload);
}
"""
    content = content[:start_idx] + new_func + content[end_idx:]
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print('SUCCESS')
else:
    print('FAILED TO FIND FUNCTION')
