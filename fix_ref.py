import codecs

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'r', 'utf-8') as f:
    js = f.read()

bad_code = """        if(codes.length === 0) {
            docChildren.push(new docx.Paragraph({
                children: [new docx.TextRun({ text: "No se encontraron registros configurados en la barra lateral.", font: "Times New Roman", size: 24, color: "FF0000" })],
                alignment: docx.AlignmentType.CENTER,
                spacing: { after: 400 }
            }));
        }
        
        const originalRCCC = window.currentRCCC;
        
        const docChildren = [];"""

good_code = """        const originalRCCC = window.currentRCCC;
        const docChildren = [];
        
        if(codes.length === 0) {
            docChildren.push(new docx.Paragraph({
                children: [new docx.TextRun({ text: "No se encontraron registros configurados en la barra lateral.", font: "Times New Roman", size: 24, color: "FF0000" })],
                alignment: docx.AlignmentType.CENTER,
                spacing: { after: 400 }
            }));
        }"""

js = js.replace(bad_code, good_code)

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'w', 'utf-8') as f:
    f.write(js)
