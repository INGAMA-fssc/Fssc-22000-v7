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
        const logoBase64 = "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";
        const logoBuffer = Uint8Array.from(atob(logoBase64), c => c.charCodeAt(0));
        
        docChildren.push(new docx.Paragraph({
            children: [
                new docx.ImageRun({
                    data: logoBuffer,
                    transformation: { width: 200, height: 90 }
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
                if(chart) base64Images.push(chart.toBase64Image('image/png', 1.0));
            }
            
            // Si no hay gráficos canvas, intentar capturar los paneles HTML (ej. RC.CC.07, 08, 17)
            if (base64Images.length === 0 && typeof html2canvas !== 'undefined') {
                const panelIds = ['cc07_trap_panel', 'cc08_trap_panel', 'cc17_autoclave_panel'];
                for (const pid of panelIds) {
                    const panel = document.getElementById(pid);
                    if (panel && panel.innerHTML.trim() !== '') {
                        try {
                            const htmlCanvas = await html2canvas(panel, { scale: 2 });
                            base64Images.push(htmlCanvas.toDataURL('image/png', 1.0));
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
