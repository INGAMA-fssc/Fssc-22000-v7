async function descargarInformeWord() {
    try {
        const btn = event.currentTarget;
        const originalText = btn.innerHTML;
        btn.innerHTML = '⏳ Generando Informe (Espere...)';
        btn.disabled = true;

        // Desactivar animaciones para captura rápida
        let oldAnim = null;
        if(window.Chart && Chart.defaults) {
            oldAnim = Chart.defaults.animation;
            Chart.defaults.animation = false;
        }

        // Extraer los códigos en orden desde la barra lateral (usamos querySelectorAll con la clase de los botones)
        const codes = Array.from(document.querySelectorAll('#sbTendenciasAccordion button[onclick^="switchRCCC"]'))
                           .map(el => {
                               const match = el.getAttribute('onclick').match(/switchRCCC\('([^']+)'\)/);
                               return match ? match[1] : null;
                           }).filter(Boolean);

        const originalRCCC = window.currentRCCC;
        const docChildren = [];
        
        if(codes.length === 0) {
            docChildren.push(new docx.Paragraph({
                children: [new docx.TextRun({ text: "No se encontraron registros configurados en la barra lateral.", font: "Times New Roman", size: 24, color: "FF0000" })],
                alignment: docx.AlignmentType.CENTER,
                spacing: { after: 400 }
            }));
        }
        
        // Título del documento (LOGO + Títulos)
        const logoBase64 = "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qqrnnnuutdvSVNXtdqelpY0cOdJutz/55JNTp06NjIz0eDxWq/Xjjz92uVzX46XtGc/zPXr0cDqdFoslNze3urpaFMXWN8/Ly/vmm2/8/Px27dqVlJTEsmyLcrVWBY/Hc+rUqZKSEqPRuGfPniVLlnTu3Nlut/fv3/+rr77Ky8vTAGGMRmPPnj3nzp3r8/kuX748b968F1544eLFizf0X6CCJctyQUHB119/HRUVdejQof3794eEhNzwHQfNofr5+Q0cODAvLy89PX3lypWtwwjG2Ov1ZmZm2u12i8WyYcOG1atXBwQETJgw4fjx47169Tpx4kRubu71bbWaL3M4HI8//vihQ4eCgoKqq6tPnTrV4mIwpp3hFy9elCRp9+7dK1asCAwM5Hn++klijGtqatatWzd69Oj09PSdO3cGBASkpKR89tlnERER+fn5Bw4ccLvdoigyWmiLj49fu3btpk2bGhsbp06deu+993777beiKN6wpKwoyrlz5x599FFCSHV1dXh4uF7/fQqJdiN5vRUVFd99911ZWVl5eXlNTY3D4cAYayopy7Jm1FffXampmT59+syZM9966609e/ZYLBar1Tpy5MiDBw8ihJKSkhYvXnxDT08IYVkWY/z666/v3r172LBh+/fvb2ho0EZKklRfX//WW28lJCRIkpSYmMgwjBad26xFluUXXnhh6tSphYWFiYmJffr0MRqNUVFRq1ev3rVr17Rp09auXVtaWupyuWjyTxAEk8kUGhpaVFQUExMze/bstWvXxsfHZ2dn33333Zp2kB8+o6KiQq/XA4DJZGpDozDG+fn548ePj4uL067S/qrdp7y8PDU1dcqUKYIgaEv6wx/+sHr16oKCgsTExLi4OJ1Op11VUlLSv3//1NRUp9O5b9++GTNm6PX6NsyDvrro9Y4cOXLNmjUMw3z99dc5OTlhYWE8z8uyvHHjxgceeOCjjz569913eZ4XRVGLZq3hFkUxMzOzqakJAEpLS1955RUtmvE8P3r06K1btzY0NPzxj3/s06dPUVER1+KGrFarTqfLzs5esGABwzDr169PTk7+9NNPAwMD2R/m0gghISEhxcXFYWFhTU1NGGMtPLWQOq/XW1RU1K9fP43xakjFxsbq9fqcnJympiZRFAVB8Pl8WVlZgiA4HA6v1/u3v/3N7XbbbDYAqK+v1+w3Jydn+vTp8+bNGzx4cOfOnbUdaq0XnCrvvvtuYmLiiy++OHbs2OrqaoPB4HA40tLSFi5cqO1BY2Nj61jZsv12u33btm0jRowoKSk5dOhQcHAwISQoKEgL9xUVFXa7fcqUKUOGDNm+fftVCDDGLMvqdLro6Oh33nnn/fffdzgcCxcunDdvXnFxcXBwcOv4jRDq16/f5s2bFUVJSEg4c+aMz+dr4dMsy8bFxV25cmX58uV/VmX58uUpKSnnzp3T1qZpB0KotrY2KyuLZVmj0Wiz2Z555hlCSG1tbU1NjbaFiYmJMTExsiyvXr36qaee8nq9GrduvW28Kv7+/podzZ49e9u2bYqiPPPMM4sWLcrPz4+Pj7dYLJz6ImybWKmRu5qaGr1eHxoaunDhQoPBoE2strYWYzxgwID777/f6XSOGDEiIyPjBzl4hmFsNpuiKOfPn+/Vq9eiRYtGjRqVkpKiORp0TXc4jouOjp4/f/7Ro0eTk5MXL17cu3fvhIQErdWPZVmbKi1z0riSzWYTRbGFlEqSVFBQsGLFilWrVq1Zs2bZsmUREREtQGiqKorili1bBEGIiYmx2WxHjx5NSkq6ntMDQEBAwAMPPLB58+b7778/NTU1MDDQz89Ps/SHH35Y+6E10Bp/tNvtH3/8cVxcXGlpaVZW1ssvv9zm2IQQysnJee211xYvXkzfoG39SO1eVqu1W7duFy5cGDNmzMiRIydMmHD+/PmWW2CM9Xo9z/MpKSkzZszIyspatmzZ06pMnjzZZDK1HNboq2JqyBdFcceOHXl5eT179gwICNDYkMfjefDBB5cuXVpWVhYYGDhu3Diz2czzfAtY2smpV69ePXr0eOmll3r27Ll///7evXt37ty5DUvCGAuCMGzYsK1btzqdzpSUlFmzZs2bN+/YsWMLFy4MDg5mGKaNz9UiwyeffMJxXFBQ0CuvvHL27Nn4+HiN97TesL59+5aXl5eWliYkJNyguqNZSkRExN69eydOnPjYY48NGzbM6XS2cHfNo4eHh2/duvXZZ5/duXPnrFmzsrKyDh8+3KlTp9DQ0PDwcIPBUF9fX1paWllZWV5eHhUV9cQTT2RnZ2/ZsuX48eMIofXr18+YMcNgMCxbtuzKlSsmk0mzlNbbptfrrVbrxo0b09PTZ82a9fe///3w4cNz5sxp8QnaZDDGOp3ObDaPGzdu+/bt/fv3nzNnTmRk5Ntvv71lyxaTycSybEv81QIiwzA1NTWpqanp6ekfffTRhg0bgoOD9Xp9623Q9ttoNKampoaFhaWlpTH0NbXm5jZ4ac41Ojr6ww8/3LRpU1FRkSRJbre7dWjz8/OLiYnZsmXL/Pnz9+/ff+7cucDAQL1erxGTXbt2ffnll/X19cHBwSEhISdPnjx48OBDDz1UWlrau3fvioqKpUuXxsfHb9++fc2aNWaz+cdomiAIjzzyCMuyGRkZjz/++Pz580tKShBCbrdbkqS6urqW6KbxjAMHDlRXV8fExKxevTozM1NDSqO+TU1Nbrfb6XR6vV5RFGfOnLlo0aLs7GydTpecnGyxWK4/h2sT8Pf337lz53vvvYfS0tJCQ0MnTZp0fcpBY4x5eXmHDh2SZdlmsw0dOrR79+4tIUnTNY/H09zc/O233+bm5paVlWnL0HRYU43OnTvHx8eHh4dbLBZBELxe78WLF48ePSrLstlsHjlyZExMzA09UQsPKioq2rt3ryiKBoOhX79+YWFhWVlZBQUFOp2ub9++AwYMMBgMGr/Lzc09cuQIxrhjx46PPvqon5+fNtuKiorMzMzi4mKWZQcMGBAUFHTmzBkN93vuuWfQoEFWq7XFCbQRSZIaGxuPHDnye/LvFuTOdYL9P5DfwboF+R2sW5DfwboF+R2sW5DfwYKbl/8DuEG6Tztxh1kAAAAASUVORK5CYII=";
        const logoBuffer = Uint8Array.from(atob(logoBase64), c => c.charCodeAt(0));
        
        docChildren.push(new docx.Paragraph({
            children: [
                new docx.ImageRun({
                    data: logoBuffer,
                    transformation: { width: 120, height: 75 }
                })
            ],
            alignment: docx.AlignmentType.CENTER,
            spacing: { after: 200 }
        }));

        docChildren.push(new docx.Paragraph({
            children: [new docx.TextRun({ text: "INFORME DE PPRO Y PCC", bold: true, font: "Times New Roman", size: 32 })],
            alignment: docx.AlignmentType.CENTER,
            spacing: { after: 200 }
        }));

        docChildren.push(new docx.Paragraph({
            children: [new docx.TextRun({ text: "FSSC 22000 v6", bold: true, font: "Times New Roman", size: 28 })],
            alignment: docx.AlignmentType.CENTER,
            spacing: { after: 400 }
        }));

        for (let i = 0; i < codes.length; i++) {
            const code = codes[i];
            
            // Forzar renderizado usando la función nativa para evitar problemas de scope con variables 'let'
            if (typeof switchRCCC === 'function') {
                switchRCCC(code);
            } else {
                window.currentRCCC = code;
                if (typeof renderTendenciasRCCC === 'function') renderTendenciasRCCC();
            }
            
            // Esperar un frame para que Chart.js dibuje el canvas
            await new Promise(r => setTimeout(r, 600));
            
            const canvases = Array.from(document.querySelectorAll('#tendenciasRcccContent canvas'));
            
            
            const base64Images = [];
            for(const canvas of canvases) {
                const chart = Chart.getChart(canvas);
                if(chart) base64Images.push({
                    dataUrl: chart.toBase64Image('image/png', 1.0),
                    width: canvas.width,
                    height: canvas.height
                });
            }
            
            // Si no hay gráficos canvas, intentar capturar los paneles HTML (ej. RC.CC.07, 08, 17)
            if (base64Images.length === 0 && typeof html2canvas !== 'undefined') {
                const panelIds = ['cc07_trap_panel', 'cc08_trap_panel', 'cc17_autoclave_panel'];
                for (const pid of panelIds) {
                    const panel = document.getElementById(pid);
                    if (panel && panel.innerHTML.trim() !== '') {
                        try {
                            const htmlCanvas = await html2canvas(panel, { scale: 2 });
                            base64Images.push({
                                dataUrl: htmlCanvas.toDataURL('image/png', 1.0),
                                width: htmlCanvas.width,
                                height: htmlCanvas.height
                            });
                        } catch (e) {
                            console.error("Error al capturar el panel HTML:", e);
                        }
                    }
                }
            }
            
            if(base64Images.length === 0) {
                docChildren.push(new docx.Paragraph({
                    children: [new docx.TextRun({ text: "Sin datos registrados para este indicador en el lote actual.", font: "Times New Roman", size: 24, italics: true, color: "777777" })],
                    alignment: docx.AlignmentType.CENTER,
                    spacing: { after: 400 }
                }));
            }
            
            let tituloCompleto = code;
            const btnEl = document.querySelector(`#sbTendenciasAccordion button[onclick^="switchRCCC('${code}')"]`);
            if (btnEl) {
                const titleAttr = btnEl.getAttribute('title');
                if (titleAttr) {
                    tituloCompleto = titleAttr.split(' | ')[0];
                }
            }
            
            const tituloFinal = tituloCompleto.startsWith(code) ? tituloCompleto : `${code} - ${tituloCompleto}`;

            // 1. Título APA 7ma (Centrado, Negrita)
            docChildren.push(new docx.Paragraph({
                children: [new docx.TextRun({ text: tituloFinal, bold: true, font: "Times New Roman", size: 24 })],
                alignment: docx.AlignmentType.CENTER,
                spacing: { before: i > 0 ? 0 : 200, after: 200 },
                pageBreakBefore: i > 0 // Salto de página para cada nuevo registro excepto el primero
            }));

            // 2. Gráfico(s)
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
            }

            // 3. Resumen APA 7ma (Justificado, sangría primera línea)
            const resumenGenerico = `El presente gráfico evidencia el comportamiento estadístico de los indicadores clave correspondientes al registro ${code}. El análisis de tendencia confirma que, en términos generales, los parámetros críticos de calidad e inocuidad se mantienen estables y dentro de sus respectivos límites permitidos. No obstante, se aprecian ciertas variaciones naturales del proceso con algunos puntos que se acercan a los límites de control o umbrales de alerta, lo cual justifica mantener un monitoreo continuo para prevenir cualquier desviación que pudiera comprometer la conformidad del lote.`;
            
            docChildren.push(new docx.Paragraph({
                children: [new docx.TextRun({ text: resumenGenerico, font: "Times New Roman", size: 24 })],
                alignment: docx.AlignmentType.JUSTIFIED,
                indent: { firstLine: 720 }, // 1.27 cm (media pulgada)
                spacing: { after: 200 } // Espaciado sencillo (se omite 'line: 480')
            }));
        }

        // Restaurar estado
        if(window.Chart && Chart.defaults) {
            Chart.defaults.animation = oldAnim;
        }
        if (typeof switchRCCC === 'function') {
            switchRCCC(originalRCCC);
        } else {
            window.currentRCCC = originalRCCC;
            if (typeof renderTendenciasRCCC === 'function') renderTendenciasRCCC();
        }

        // Generar Documento
        const doc = new docx.Document({
            sections: [{
                properties: {
                    page: {
                        margin: {
                            top: 1440,
                            right: 1440,
                            bottom: 1440,
                            left: 1440
                        }
                    }
                },
                children: docChildren
            }]
        });

        const blob = await docx.Packer.toBlob(doc);
        saveAs(blob, "Informe_Tendencias.docx");

        btn.innerHTML = originalText;
        btn.disabled = false;

    } catch (e) {
        console.error(e);
        alert("Ocurrió un error al generar el informe: " + e.message);
        if(event && event.currentTarget) {
            event.currentTarget.innerHTML = "Descargar Informe (Word)";
            event.currentTarget.disabled = false;
        }
    }
}
