import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# TR.04 restore original fields
old_1 = r'''      let ribHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes Riberalta =</td><td style="border:1px solid #000; padding:4px; text-align:left;">0 Cajas</td></tr>`;
      let pazHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes La Paz =</td><td style="border:1px solid #000; padding:4px; text-align:left;">0 Cajas</td></tr>`;
      let transitoHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En trnsito =</td><td style="border:1px solid #000; padding:4px; text-align:left;">0 Cajas</td></tr>`;
      let cusHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En custodia del cliente =</td><td style="border:1px solid #000; padding:4px; text-align:left;">0 Cajas</td></tr>`;'''

new_1 = r'''      let ribHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes Riberalta =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.almacen_riberalta_cajas || 0} Cajas</td></tr>`;
      let pazHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes La Paz =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.almacen_lapaz_cajas || 0} Cajas</td></tr>`;
      let transitoHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En trnsito =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.en_transito_cajas || 0} Cajas</td></tr>`;
      let cusHtml = `<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En custodia del cliente =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.en_custodia_cajas || 0} Cajas</td></tr>`;'''

content = content.replace(old_1, new_1)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated successfully")
