import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# TR.04
old_1 = r'''    let be = desg.broken_e || 0;
    let chipped = desg.chipped || 0;
    
          let row1 = `<tr><td style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td style="border:1px solid #000; padding:4px; text-align:left;">
              ${med + mid} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong>
          </td></tr>`;
      let row2 = `<tr><td style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td style="border:1px solid #000; padding:4px; text-align:left;">
                ${tinny + bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BROKEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BROKEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BROKEN E</strong>
            </td></tr>`;'''

new_1 = r'''    let be = desg.broken_e || 0;
    let chipped = desg.chipped || 0;
    
      let qTargetKey1310 = String(currentTrazLote || '').trim();
      if (window.LOT_MAP && window.LOT_MAP[qTargetKey1310]) {
          qTargetKey1310 = window.LOT_MAP[qTargetKey1310];
      }
      let has10 = false;
      if (window.AGGREGATES_BY_TAB_GENERATED && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310] && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310]['RC.CC.10']) {
          const rc10 = window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310]['RC.CC.10'].controles;
          if (rc10 && rc10['Condic. Limpieza'] && rc10['Condic. Limpieza'].valor) {
              has10 = true;
          }
      }
      let has13 = false;
      if (window.PRODUCCION_AGGREGATES_GENERATED && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'] && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab) {
          if (window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab[qTargetKey1310]) {
              has13 = true;
          }
      }

      let labelTarget = "En custodia del cliente =";
      if (!has13 && !has10) labelTarget = "En almacenes Riberalta =";
      else if (has13 && !has10) labelTarget = "En almacenes La Paz =";

      let row1 = `<tr><td style="border:1px solid #000; padding:4px; text-align:right;">${labelTarget}</td><td style="border:1px solid #000; padding:4px; text-align:left;">
              ${med + mid} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong>
          </td></tr>`;
      let row2 = `<tr><td style="border:1px solid #000; padding:4px; text-align:right;">${labelTarget}</td><td style="border:1px solid #000; padding:4px; text-align:left;">
                ${tinny + bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BROKEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BROKEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BROKEN E</strong>
            </td></tr>`;

      let ribHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes Riberalta =</td><td style="border:1px solid #000; padding:4px; text-align:left;">0 Cajas</td></tr>`;
      let pazHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes La Paz =</td><td style="border:1px solid #000; padding:4px; text-align:left;">0 Cajas</td></tr>`;
      let transitoHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En tránsito =</td><td style="border:1px solid #000; padding:4px; text-align:left;">0 Cajas</td></tr>`;
      let cusHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En custodia del cliente =</td><td style="border:1px solid #000; padding:4px; text-align:left;">0 Cajas</td></tr>`;

      if (!has13 && !has10) ribHtml = row1 + row2;
      else if (has13 && !has10) pazHtml = row1 + row2;
      else cusHtml = row1 + row2;'''


# TR.04 table structure
old_table_1 = r'''              <tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes Riberalta =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.almacen_riberalta_cajas || 0} Cajas</td></tr>
              <tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes La Paz =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.almacen_lapaz_cajas || 0} Cajas</td></tr>
              <tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En tránsito =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.en_transito_cajas || 0} Cajas</td></tr>
              ${row1}
              ${row2}'''

new_table_1 = r'''              ${ribHtml}
              ${pazHtml}
              ${transitoHtml}
              ${cusHtml}'''


# TR.05
old_2 = r'''      let be = desg.broken_e || 0;
      
              let row1 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                ${med + mid} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong>
            </td></tr>`;
        let row2 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                  ${tinny + bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BROKEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BROKEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BROKEN E</strong>
              </td></tr>`;'''

new_2 = r'''      let be = desg.broken_e || 0;
      
      let qTargetKey1310_5 = String(currentTrazLote || '').trim();
      if (window.LOT_MAP && window.LOT_MAP[qTargetKey1310_5]) {
          qTargetKey1310_5 = window.LOT_MAP[qTargetKey1310_5];
      }
      let has10_5 = false;
      if (window.AGGREGATES_BY_TAB_GENERATED && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5] && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5]['RC.CC.10']) {
          const rc10 = window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5]['RC.CC.10'].controles;
          if (rc10 && rc10['Condic. Limpieza'] && rc10['Condic. Limpieza'].valor) {
              has10_5 = true;
          }
      }
      let has13_5 = false;
      if (window.PRODUCCION_AGGREGATES_GENERATED && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'] && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab) {
          if (window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab[qTargetKey1310_5]) {
              has13_5 = true;
          }
      }

      let labelTarget5 = "En custodia del cliente =";
      if (!has13_5 && !has10_5) labelTarget5 = "En almacenes Riberalta =";
      else if (has13_5 && !has10_5) labelTarget5 = "En almacenes La Paz =";

      let row1 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">${labelTarget5}</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                ${med + mid} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong>
            </td></tr>`;
      let row2 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">${labelTarget5}</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                  ${tinny + bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BROKEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BROKEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BROKEN E</strong>
              </td></tr>`;

      let ribHtml5 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En almacenes Riberalta =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">0</td></tr>`;
      let pazHtml5 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En almacenes La Paz =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">0</td></tr>`;
      let transitoHtml5 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En transito =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">0</td></tr>`;
      let cusHtml5 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">0</td></tr>`;

      if (!has13_5 && !has10_5) ribHtml5 = row1 + row2;
      else if (has13_5 && !has10_5) pazHtml5 = row1 + row2;
      else cusHtml5 = row1 + row2;'''


# TR.05 table structure
old_table_2 = r'''                <tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En almacenes Riberalta =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">0</td></tr>
                <tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En almacenes La Paz =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">0</td></tr>
                <tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En transito =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">0</td></tr>
                ${row1}
                ${row2}'''

new_table_2 = r'''                ${ribHtml5}
                ${pazHtml5}
                ${transitoHtml5}
                ${cusHtml5}'''

content = content.replace(old_1, new_1)
content = content.replace(old_table_1, new_table_1)
content = content.replace(old_2, new_2)
content = content.replace(old_table_2, new_table_2)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Replacement complete.")
