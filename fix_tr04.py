with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

import re

# Target TR.04
old_pat = r'(<tr><td colspan="2" style="border:1px solid #000; padding:4px; font-weight:bold; font-size:11px; text-align:center;">FECHAS Y RESULTADOS DE CANTIDADES DE PRODUCTO TERMINADO EN ALMACENES DEL LOTE EN CUESTI[^<]+</td></tr>).*?(<tr><td colspan="2" style="border:1px solid #000; padding:4px; font-weight:bold; font-size:11px; text-align:center;">FECHAS Y RESULTADOS DE CONTROL DE CANTIDADES)'

new_val = r'''\1
              ${ribHtml}
              ${pazHtml}
              ${transitoHtml}
              ${cusHtml}
              
              \2'''

content = re.sub(old_pat, new_val, content, flags=re.DOTALL)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done TR.04 fix!')
