import sys
import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the specific variables used in TR.05 rendering
old_tr05_vars = r"""let qTargetKey1310_5 = String\(currentTrazLote \|\| ''\)\.trim\(\);
        if \(window\.LOT_MAP && window\.LOT_MAP\[qTargetKey1310_5\]\) \{
            qTargetKey1310_5 = window\.LOT_MAP\[qTargetKey1310_5\];
        \}
        let has10_5 = false;
        if \(window\.AGGREGATES_BY_TAB_GENERATED && window\.AGGREGATES_BY_TAB_GENERATED\[qTargetKey1310_5\] && window\.AGGREGATES_BY_TAB_GENERATED\[qTargetKey1310_5\]\['RC\.CC\.10'\]\) \{
            has10_5 = true;
        \}"""

new_tr05_vars = """let qTargetKey1310_5 = String(currentTrazLote || '').trim();
        if (window.LOT_MAP && window.LOT_MAP[qTargetKey1310_5]) {
            qTargetKey1310_5 = window.LOT_MAP[qTargetKey1310_5];
        }
        let has10_5 = false;
        let c10_data = {};
        if (window.AGGREGATES_BY_TAB_GENERATED && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5] && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5]['RC.CC.10']) {
            has10_5 = true;
            c10_data = window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5]['RC.CC.10'].controles || {};
        }
        const get_c10 = (key, fallback) => (c10_data[key] && c10_data[key].valor) ? c10_data[key].valor : fallback;"""

content = re.sub(old_tr05_vars, new_tr05_vars, content, flags=re.DOTALL)

# Now replace the hardcoded table cells with `get_c10` calls using robust index logic
start_str = "<tr><td colspan=\"8\" style=\"border:1px solid #000; padding:4px;\"><strong>_ RC.CC. 10 Inspecci"
end_str = "<tr><td colspan=\"8\" style=\"border:1px solid #000; padding:4px; font-weight:bold; font-size:11px;\">CONTRATO DE COMPRA DEL LOTE Y ESPECIFICACIONES DE INOCUIDAD - CALIDAD - LEGALIDAD</td></tr>"

start_idx = content.find(start_str)
end_idx = content.find(end_str)

if start_idx != -1 and end_idx != -1:
    new_table_block = """<tr><td colspan="8" style="border:1px solid #000; padding:4px;"><strong>_ RC.CC. 10 Inspección de Contenedor previa aceptación</strong></td></tr>
                <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ N° Precinto de Naviera:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${get_c10('precinto_naviera', t5.precinto_naviera || 'EU 29277568')}</td></tr>
                <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Tamaño del Contenedor:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${get_c10('tamano_contenedor', t5.tamano_contenedor || "20'")}</td></tr>
                <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Empresa Transportadora:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${get_c10('empresa_transportadora', t5.empresa_transportadora || 'DERAL')}</td></tr>
                <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Empresa Naviera:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${get_c10('empresa_naviera', t5.empresa_naviera || 'MSC')}</td></tr>
                <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Numero del Contenedor:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${get_c10('numero_contenedor', t5.numero_contenedor || 'MSNU-310035-9')}</td></tr>
                <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Nombre del chofer:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${get_c10('nombre_chofer', t5.nombre_chofer || 'DANIEL CHOQUE JUACKO')}</td></tr>
                <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ N° de Placa:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${get_c10('placa', t5.placa_camion || '5168-CKS')}</td></tr>
                <tr><td colspan="3" style="border:1px solid #000; padding:4px; border-right:none;"><strong>_ Marca:</strong></td> <td colspan="5" style="border:1px solid #000; padding:4px; border-left:none;">${get_c10('marca', t5.marca_camion || 'VOLVO')}</td></tr>
                
                """
    
    content = content[:start_idx] + new_table_block + content[end_idx:]
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully updated TR.05 HTML template with dynamic get_c10 calls")
else:
    print("Error: Could not find TR.05 bounds in index.html")
