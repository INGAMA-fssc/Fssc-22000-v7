import codecs
import re

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'r', 'utf-8') as f:
    js = f.read()

bad_code = '''        docChildren.push(new docx.Paragraph({
            children: [new docx.TextRun({ text: "INFORME DE PPRO Y PCC", bold: true, font: "Times New Roman", size: 32 })],
            alignment: docx.AlignmentType.CENTER,
            spacing: { after: 200 }
        }));'''

good_code = '''        docChildren.push(new docx.Paragraph({
            children: [new docx.TextRun({ text: "INFORME DE PPRO Y PCC", bold: true, font: "Times New Roman", size: 32 })],
            alignment: docx.AlignmentType.CENTER,
            spacing: { after: 100 }
        }));

        const d = new Date();
        d.setMonth(d.getMonth() - 1);
        const mesAnterior = d.toLocaleString('es-ES', { month: 'long' }).toUpperCase();
        const anio = d.getFullYear();
        const periodoText = `(PERIODO: ENERO - ${mesAnterior} ${anio})`;

        docChildren.push(new docx.Paragraph({
            children: [new docx.TextRun({ text: periodoText, bold: true, font: "Times New Roman", size: 28 })],
            alignment: docx.AlignmentType.CENTER,
            spacing: { after: 200 }
        }));'''

js = js.replace(bad_code, good_code)

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'w', 'utf-8') as f:
    f.write(js)
print('Done!')
