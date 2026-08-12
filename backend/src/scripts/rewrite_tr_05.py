import sys, re

file = 'index.html'
with open(file, 'r', encoding='utf-8') as f:
    content = f.read()

# Define the new block for currentTrazTab === 5
new_block = """} else if (currentTrazTab === 5) {
      const t4 = lotData.rc_tr_04 || {};
      const t5 = lotData.rc_tr_05 || {};
      const loteMeta = window.METADATOS_LOTES_PRODUCCION ? window.METADATOS_LOTES_PRODUCCION[currentTrazLote] : null;
      const loteTipoRaw = loteMeta && loteMeta.exportado ? loteMeta.exportado : '';
      const loteTipo = (typeof loteTipoRaw === 'string' && loteTipoRaw.trim().length > 0) ? loteTipoRaw : '200 MED - 600 MID';
      
      let desg = t4.desglose_calidades || {};
      let med = desg.medium || 0;
      let mid = desg.midget || 0;
      let tinny = desg.tinny || 0;
      let chipped = desg.chipped || 0;
      let bab = desg.broken_ab || 0;
      let bn = desg.broken_n || 0;
      let be = desg.broken_e || 0;
      
      let row1 = '';
      if (med > 0 || mid > 0 || tinny > 0) {
          row1 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
              ${med + mid + tinny} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong>
          </td></tr>`;
      }
      let row2 = '';
      if (bab > 0 || bn > 0 || be > 0 || chipped > 0) {
          row2 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
              ${bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BRO KEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BRO KEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BRO KEN E</strong>
          </td></tr>`;
      }
      
      panel.innerHTML = kpiBar + `
        <div class="official-report-sheet" style="font-family:'Times New Roman', Times, serif; font-size:12px; color:#000;">
          <table style="border-collapse:collapse; width:100%; border:2px solid #000; margin-bottom:5px;">
            <tr>
              <td style="width:25%; border:1px solid #000; text-align:center; padding:4px;">
                  <div style="font-size:11px; font-weight:bold; margin-bottom:4px; color:#475569;">BENEFICIADORA</div>
                  <div style="display:flex; justify-content:center; align-items:center; gap:8px;">
                      <div style="width:30px; height:30px; border-radius:50%; background:#1e3a8a; color:#fff; display:flex; align-items:center; justify-content:center; font-weight:bold; font-size:18px;">G</div>
                      <div style="font-size:13px; font-weight:bold; color:#1e3a8a; font-family:sans-serif;">INGAMA</div>
                  </div>
              </td>
              <td style="width:50%; border:1px solid #000; text-align:center; padding:4px;">
                  <div style="font-size:12px; font-weight:bold; margin-bottom:4px;">REGISTRO</div>
                  <div style="font-size:14px; font-weight:bold;">TEST DE TRAZABILIDAD - COMERCIALIZACIÓN</div>
              </td>
              <td style="width:25%; border:1px solid #000; text-align:center; padding:0;">
                  <table style="width:100%; border-collapse:collapse; height:100%;">
                      <tr><td style="border-bottom:1px solid #000; padding:4px; font-size:11px;">RC.TR.05</td></tr>
                      <tr><td style="border-bottom:1px solid #000; padding:4px; font-size:11px;">No. Revisión: 01</td></tr>
                      <tr><td style="padding:4px; font-size:11px;">Vigente A Partir de 15-05-2024</td></tr>
                  </table>
              </td>
            </tr>
          </table>
          
          <table style="border-collapse:collapse; width:100%; border:2px solid #000; margin-bottom:5px;">
              <tr>
                  <td style="border:1px solid #000; padding:4px; width:70%;"><strong>Responsable de Control:</strong></td>
                  <td style="border:1px solid #000; padding:4px; width:30%;"><strong>Firma:</strong></td>
              </tr>
              <tr>
                  <td style="border:1px solid #000; padding:4px;"><strong>Responsable de Seguimiento:</strong></td>
                  <td style="border:1px solid #000; padding:4px;"><strong>Firma:</strong></td>
              </tr>
          </table>
          
          <table style="border-collapse:collapse; width:100%; border:2px solid #000;">
              <tr><td colspan="8" style="border:1px solid #000; padding:4px; text-align:center; font-weight:bold;">INFORME DE COMERCIALIZACIÓN</td></tr>
              <tr>
                  <td style="border:1px solid #000; padding:4px; font-weight:bold; width:10%;">Producto:</td>
                  <td style="border:1px solid #000; padding:4px; color:#2563eb; width:15%;">Almendra</td>
                  <td style="border:1px solid #000; padding:4px; font-weight:bold; width:10%;">Tipo:</td>
                  <td style="border:1px solid #000; padding:4px; color:#2563eb; width:20%;">${loteTipo}</td>
                  <td style="border:1px solid #000; padding:4px; font-weight:bold; width:15%;">Lote Proveedor:</td>
                  <td style="border:1px solid #000; padding:4px; color:#2563eb; width:10%;">${currentTrazLote}</td>
                  <td style="border:1px solid #000; padding:4px; font-weight:bold; width:15%;">Lote Trazabilidad:</td>
                  <td style="border:1px solid #000; padding:4px; color:#2563eb; width:15%;">${loteTraz}</td>
              </tr>
              
              <tr><td colspan="8" style="border:1px solid #000; padding:4px; font-weight:bold; font-size:11px; text-align:center;">FECHAS Y RESULTADOS DE CONTROLES REALIZADOS EN EL DESPACHO DE PRODUCTO TERMINADO</td></tr>
              <tr><td colspan="8" style="border:1px solid #000; padding:4px;"><strong>_ Conocimiento de Carga &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; N° &nbsp;&nbsp;&nbsp;&nbsp; 001/2026</strong></td></tr>
              <tr><td colspan="8" style="border:1px solid #000; padding:4px;"><strong>_ Inspeccion &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; N° &nbsp;&nbsp;&nbsp;&nbsp; 01 &nbsp;&nbsp;&nbsp;&nbsp; 1/31/2026</strong></td></tr>
              <tr><td colspan="8" style="border:1px solid #000; padding:4px;"><strong>_ RC.CC. 10 Inspección de Contenedor previa aceptación</strong></td></tr>
              <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ N° Precinto de Naviera:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${t5.precinto_naviera || 'EU 29277568'}</td></tr>
              <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Tamaño del Contenedor:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${t5.tamano_contenedor || "20'"}</td></tr>
              <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Empresa Transportadora:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${t5.empresa_transportadora || 'DERAL'}</td></tr>
              <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Empresa Naviera:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${t5.empresa_naviera || 'MSC'}</td></tr>
              <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Numero del Contenedor:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${t5.numero_contenedor || 'MSNU-310035-9'}</td></tr>
              <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Nombre del chofer:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${t5.nombre_chofer || 'DANIEL CHOQUE JAUCKO'}</td></tr>
              <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ N° de Placa:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${t5.placa_camion || '5168-CKS'}</td></tr>
              <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Marca:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${t5.marca_camion || 'VOLVO'}</td></tr>
              
              <tr><td colspan="8" style="border:1px solid #000; padding:4px; font-weight:bold; font-size:11px;">CONTRATO DE COMPRA DEL LOTE Y ESPECIFICACIONES DE INOCUIDAD - CALIDAD - LEGALIDAD</td></tr>
              <tr><td colspan="8" style="border:1px solid #000; padding:4px;">Proveedor de MP &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Ricardo Gamarra Tellez &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Contrato N° 01</td></tr>
              
              <tr><td colspan="8" style="border:1px solid #000; padding:4px; font-weight:bold; font-size:11px;">LISTADO DE CLIENTES A LOS QUE SE ENTREGO EL LOTE EN CUESTIÓN</td></tr>
              <tr><td colspan="8" style="border:1px solid #000; padding:4px;">NOMBRE DEL CLIENTE:<br><strong>${t5.cliente || 'CARO NUT COMPANY'}</strong><br>${t5.factura || 'Factura # 88'}<br>Contrato: ${t5.contrato || 'PO-CAR-25-2071'}</td></tr>
              
              <tr><td colspan="8" style="border:1px solid #000; padding:4px; font-weight:bold; font-size:11px;">UBICACIÓN DEL LOTE OBSERVADO</td></tr>
              <tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En almacenes Riberalta =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">0</td></tr>
              <tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En almacenes La Paz =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">0</td></tr>
              <tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En transito =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">0</td></tr>
              ${row1}
              ${row2}
              
              <tr><td colspan="8" style="border:1px solid #000; padding:4px; font-weight:bold; font-size:10px; text-align:center;">SE DEBE ANEXAR A ESTE DOCUMENTO TODOS LOS REGISTROS Y DOCUMENTOS COMO EVIDENCIAS</td></tr>
          </table>
        </div>
      `;
"""

start_str = "} else if (currentTrazTab === 5) {"
pattern = re.compile(r'\} else if \(currentTrazTab === 5\) \{.*?\}(?=\s+function setView)', re.DOTALL)

if pattern.search(content):
    new_content = pattern.sub(new_block, content)
    with open(file, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Replaced successfully via regex!")
else:
    print("Regex match failed.")
