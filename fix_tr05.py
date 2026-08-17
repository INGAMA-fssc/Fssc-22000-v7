with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

import re

# We target the specific TR.05 table injection
old_pat = r'(<tr><td colspan="8" style="border:1px solid #000; padding:4px; font-weight:bold; font-size:11px;">UBICACI[^<]+</td></tr>).*?(<tr><td colspan="8" style="border:1px solid #000; padding:4px; font-weight:bold; font-size:10px; text-align:center;">SE DEBE ANEXAR)'

new_val = r'''\1
                ${ribHtml5}
                ${pazHtml5}
                ${transitoHtml5}
                ${cusHtml5}
                
                \2'''

content = re.sub(old_pat, new_val, content, flags=re.DOTALL)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done!')
