import codecs
import re

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'r', 'utf-8') as f:
    js = f.read()

# Replace base64Images.push for Chart
bad_chart_push = """            for(const canvas of canvases) {
                const chart = Chart.getChart(canvas);
                if(chart) base64Images.push(chart.toBase64Image('image/png', 1.0));
            }"""

good_chart_push = """            for(const canvas of canvases) {
                const chart = Chart.getChart(canvas);
                if(chart) base64Images.push({
                    dataUrl: chart.toBase64Image('image/png', 1.0),
                    width: canvas.width,
                    height: canvas.height
                });
            }"""

js = js.replace(bad_chart_push, good_chart_push)

# Replace html2canvas push
bad_html_push = """                            const htmlCanvas = await html2canvas(panel, { scale: 2 });
                            base64Images.push(htmlCanvas.toDataURL('image/png', 1.0));"""

good_html_push = """                            const htmlCanvas = await html2canvas(panel, { scale: 2 });
                            base64Images.push({
                                dataUrl: htmlCanvas.toDataURL('image/png', 1.0),
                                width: htmlCanvas.width,
                                height: htmlCanvas.height
                            });"""

js = js.replace(bad_html_push, good_html_push)

# Replace ImageRun loop
bad_loop = """            // 2. Gráfico(s)
            for(const base64 of base64Images) {
                const imageBuffer = Uint8Array.from(atob(base64.split(',')[1]), c => c.charCodeAt(0));
                docChildren.push(new docx.Paragraph({
                    children: [
                        new docx.ImageRun({
                            data: imageBuffer,
                            transformation: { width: 620, height: 260 } 
                        })
                    ],
                    alignment: docx.AlignmentType.CENTER,
                    spacing: { after: 200 }
                }));
            }"""

good_loop = """            // 2. Gráfico(s)
            for(const imgObj of base64Images) {
                const b64Data = imgObj.dataUrl || imgObj; // fallback for older structure if needed
                const actualB64 = typeof b64Data === 'string' ? b64Data.split(',')[1] : b64Data;
                const imageBuffer = Uint8Array.from(atob(actualB64), c => c.charCodeAt(0));
                
                let finalWidth = 620;
                let finalHeight = 260;
                
                if (imgObj.width && imgObj.height) {
                    const ratio = imgObj.height / imgObj.width;
                    finalHeight = finalWidth * ratio;
                    
                    // Si la imagen es extremadamente alta (ej. tabla muy larga), limitamos la altura y ajustamos el ancho proporcionalmente
                    if (finalHeight > 750) {
                        finalHeight = 750;
                        finalWidth = finalHeight / ratio;
                    }
                }
                
                docChildren.push(new docx.Paragraph({
                    children: [
                        new docx.ImageRun({
                            data: imageBuffer,
                            transformation: { width: finalWidth, height: finalHeight } 
                        })
                    ],
                    alignment: docx.AlignmentType.CENTER,
                    spacing: { after: 200 }
                }));
            }"""

js = js.replace(bad_loop, good_loop)

# Update Logo logic (read new base64)
with codecs.open('backend/src/core/memoria_calculos/logo_b64.txt', 'r', 'utf-8') as f:
    b64 = f.read().strip()

js = re.sub(r'const logoBase64 = \"[^\"]+\";', f'const logoBase64 = "{b64}";', js)
# Also change logo width/height to match new crop
js = re.sub(r'transformation: \{ width: 200, height: 90 \}', 'transformation: { width: 120, height: 75 }', js)

with codecs.open('backend/src/core/memoria_calculos/export_word.js', 'w', 'utf-8') as f:
    f.write(js)
print('Done!')
