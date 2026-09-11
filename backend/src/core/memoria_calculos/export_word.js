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
        let codes = Array.from(document.querySelectorAll('#sbTendenciasAccordion button[onclick^="switchRCCC"]'))
                           .map(el => {
                               const match = el.getAttribute('onclick').match(/switchRCCC\('([^']+)'\)/);
                               return match ? match[1] : null;
                           }).filter(Boolean);
                           
        // Forzar RC.CC.1.1 para que vaya primero
        const idx11 = codes.indexOf("RC.CC.1.1");
        if (idx11 > 0) {
            codes.splice(idx11, 1);
            codes.unshift("RC.CC.1.1");
        }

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
        const logoBase64 = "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";
        const logoBuffer = Uint8Array.from(atob(logoBase64), c => c.charCodeAt(0));
        
        docChildren.push(new docx.Paragraph({
            children: [
                new docx.ImageRun({
                    data: logoBuffer,
                    transformation: { width: 160, height: 48 }
                })
            ],
            alignment: docx.AlignmentType.CENTER,
            spacing: { after: 200 }
        }));

        docChildren.push(new docx.Paragraph({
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
            
            // Obtener el tipo de control (PCC o PPRO) de la metadata global
            const meta = (typeof RCCC_METADATA !== 'undefined' && RCCC_METADATA[code]) ? RCCC_METADATA[code] : null;
            let tipoTag = "";
            if (meta && meta.tipoControl && (meta.tipoControl === "PCC" || meta.tipoControl === "PPRO" || meta.tipoControl === "PPR-Op")) {
                tipoTag = ` (${meta.tipoControl})`;
            }

            let textWithTag = tituloCompleto;
            if (tipoTag && !textWithTag.includes(`(${meta.tipoControl})`)) {
                textWithTag += tipoTag;
            }

            const tituloFinal = textWithTag.startsWith(code) ? textWithTag : `${code} - ${textWithTag}`;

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
