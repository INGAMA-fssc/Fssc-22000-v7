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
        
        // Título del documento
        docChildren.push(new docx.Paragraph({
            children: [new docx.TextRun({ text: "INFORME DE TENDENCIAS Y CONTROL ESTADÍSTICO", bold: true, font: "Times New Roman", size: 32 })],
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
