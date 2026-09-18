import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Inject the Javascript function right before </body>
func_code = """
<script>
function exportTrazabilidadToWord() {
    const reportPanel = document.getElementById('trazContentPanel');
    if (!reportPanel) return;
    
    // Obtener el HTML
    const htmlContent = reportPanel.innerHTML;
    
    // Generar el nombre del archivo
    let fileName = `RC.TR.0${currentTrazTab} - ${currentTrazLote}.doc`;
    
    // Cabeceras para que MS Word lo interprete correctamente
    const header = "<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word' xmlns='http://www.w3.org/TR/REC-html40'>" +
                   "<head><meta charset='utf-8'><title>" + fileName + "</title></head><body>";
    const footer = "</body></html>";
    const sourceHTML = header + htmlContent + footer;
    
    const source = 'data:application/vnd.ms-word;charset=utf-8,' + encodeURIComponent(sourceHTML);
    const fileDownload = document.createElement("a");
    document.body.appendChild(fileDownload);
    fileDownload.href = source;
    fileDownload.download = fileName;
    fileDownload.click();
    document.body.removeChild(fileDownload);
}
</script>
"""

if 'exportTrazabilidadToWord' not in content:
    content = content.replace('</body>', func_code + '\n</body>')

# 2. Inject the Export button in the Trazabilidad UI
button_code = """
        <div style="text-align: right; margin-bottom: 10px;">
            <button onclick="exportTrazabilidadToWord()" style="background-color: #10b981; color: white; padding: 8px 16px; border: none; border-radius: 4px; font-weight: bold; cursor: pointer;">
                📄 Descargar a Word
            </button>
        </div>
"""

if 'exportTrazabilidadToWord()' not in content:
    content = content.replace('<div id="trazContentPanel">', button_code + '\n<div id="trazContentPanel">')

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Injected successfully.")
