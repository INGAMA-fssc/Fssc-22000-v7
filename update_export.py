import codecs
import re

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'r', 'utf-8') as f:
    js = f.read()

# Remove the early continue if canvases.length === 0
js = js.replace('if(canvases.length === 0) continue;', '')

# Replace the base64Images check to push a placeholder text if no charts exist
old_check = 'if(base64Images.length === 0) continue;'
new_check = '''if(base64Images.length === 0) {
                docChildren.push(new docx.Paragraph({
                    children: [new docx.TextRun({ text: "Sin datos registrados para este indicador en el lote actual.", font: "Times New Roman", size: 24, italics: true, color: "777777" })],
                    alignment: docx.AlignmentType.CENTER,
                    spacing: { after: 400 }
                }));
            }'''
js = js.replace(old_check, new_check)

# Increase timeout to 600ms
js = js.replace('await new Promise(r => setTimeout(r, 200));', 'await new Promise(r => setTimeout(r, 600));')

# Add fallback if codes is empty
old_codes = 'const originalRCCC = window.currentRCCC;'
new_codes = '''if(codes.length === 0) {
            docChildren.push(new docx.Paragraph({
                children: [new docx.TextRun({ text: "No se encontraron registros configurados en la barra lateral.", font: "Times New Roman", size: 24, color: "FF0000" })],
                alignment: docx.AlignmentType.CENTER,
                spacing: { after: 400 }
            }));
        }
        
        const originalRCCC = window.currentRCCC;'''
js = js.replace(old_codes, new_codes)

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'w', 'utf-8') as f:
    f.write(js)
