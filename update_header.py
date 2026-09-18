import codecs
import re

with codecs.open('backend/src/core/memoria_calculos/logo_b64.txt', 'r', 'utf-8') as f:
    b64 = f.read().strip()

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'r', 'utf-8') as f:
    js = f.read()

bad_code = '''        // Título del documento
        docChildren.push(new docx.Paragraph({
            children: [new docx.TextRun({ text: "INFORME DE TENDENCIAS Y CONTROL ESTADÍSTICO", bold: true, font: "Times New Roman", size: 32 })],
            alignment: docx.AlignmentType.CENTER,
            spacing: { after: 400 }
        }));'''

good_code = f'''        // Título del documento (LOGO + Títulos)
        const logoBase64 = "{b64}";
        const logoBuffer = Uint8Array.from(atob(logoBase64), c => c.charCodeAt(0));
        
        docChildren.push(new docx.Paragraph({{
            children: [
                new docx.ImageRun({{
                    data: logoBuffer,
                    transformation: {{ width: 200, height: 90 }}
                }})
            ],
            alignment: docx.AlignmentType.CENTER,
            spacing: {{ after: 200 }}
        }}));

        docChildren.push(new docx.Paragraph({{
            children: [new docx.TextRun({{ text: "INFORME DE PPRO Y PCC", bold: true, font: "Times New Roman", size: 32 }})],
            alignment: docx.AlignmentType.CENTER,
            spacing: {{ after: 200 }}
        }}));

        docChildren.push(new docx.Paragraph({{
            children: [new docx.TextRun({{ text: "FSSC 22000 v6", bold: true, font: "Times New Roman", size: 28 }})],
            alignment: docx.AlignmentType.CENTER,
            spacing: {{ after: 400 }}
        }}));'''

js = js.replace(bad_code, good_code)

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'w', 'utf-8') as f:
    f.write(js)
