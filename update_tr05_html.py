with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if 'let labelTarget5 = "En custodia del cliente =";' in line:
        injection = """      let comercializacion = null;
      if (window.METADATOS_LOTES_PRODUCCION && window.METADATOS_LOTES_PRODUCCION[qTargetKey1310_5] && window.METADATOS_LOTES_PRODUCCION[qTargetKey1310_5].comercializacion) {
          comercializacion = window.METADATOS_LOTES_PRODUCCION[qTargetKey1310_5].comercializacion;
      } else if (window.METADATOS_LOTES_PRODUCCION && window.METADATOS_LOTES_PRODUCCION[currentTrazLote] && window.METADATOS_LOTES_PRODUCCION[currentTrazLote].comercializacion) {
          comercializacion = window.METADATOS_LOTES_PRODUCCION[currentTrazLote].comercializacion;
      }
      
      let final_contrato = (comercializacion && comercializacion.contrato) ? comercializacion.contrato : (t5.contrato_proveedor || 'PENDIENTE');
      let final_cliente = (comercializacion && comercializacion.cliente) ? comercializacion.cliente : (t5.cliente || 'PENDIENTE');
      let final_factura = (comercializacion && comercializacion.factura) ? comercializacion.factura : (t5.factura || 'Factura: PENDIENTE');

"""
        new_lines.append(injection)
        new_lines.append(line)
        continue
        
    if "Contrato N° ${t5.contrato_proveedor || 'PENDIENTE'}" in line:
        new_lines.append(line.replace("Contrato N° ${t5.contrato_proveedor || 'PENDIENTE'}", "Contrato N° ${final_contrato}"))
        continue
        
    if "<strong>${t5.cliente || 'PENDIENTE'}</strong><br>${t5.factura || 'Factura: PENDIENTE'}<br>Contrato: ${t5.contrato || 'PENDIENTE'}" in line:
        new_lines.append(line.replace(
            "<strong>${t5.cliente || 'PENDIENTE'}</strong><br>${t5.factura || 'Factura: PENDIENTE'}<br>Contrato: ${t5.contrato || 'PENDIENTE'}",
            "<strong>${final_cliente}</strong><br>${final_factura}<br>Contrato: ${final_contrato}"
        ))
        continue
        
    new_lines.append(line)

with open('index.html', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
print("Updated index.html safely!")
