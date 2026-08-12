import io, sys, re
file = 'index.html'
content = open(file, 'r', encoding='utf-8').read()
target = '<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes Riberalta =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.almacen_riberalta_cajas || 0} Cajas</td></tr>'
rep = """<tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes Riberalta =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.almacen_riberalta_cajas || 0} Cajas</td></tr>
              <tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En almacenes La Paz =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.almacen_lapaz_cajas || 0} Cajas</td></tr>
              <tr><td style="border:1px solid #000; padding:4px; text-align:right; width:30%;">En tránsito =</td><td style="border:1px solid #000; padding:4px; text-align:left;">${t4.en_transito_cajas || 0} Cajas</td></tr>"""
content = content.replace(target, rep)
open(file, 'w', encoding='utf-8').write(content)
