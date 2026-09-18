import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Restore section break for TR.01 and TR.02
content = content.replace('<!-- Salto de página forzado para Word -->\n      <br clear="all" style="page-break-before:always;" />', '<!-- Salto de página forzado para Word -->\n      <br clear="all" style="page-break-before:always; mso-break-type:section-break;" />')
content = content.replace('<!-- Salto de página forzado antes de RC.PD.12 -->\n      <br clear="all" style="page-break-before:always;" />', '<!-- Salto de página forzado antes de RC.PD.12 -->\n      <br clear="all" style="page-break-before:always; mso-break-type:section-break;" />')

# 2. Fix word-page-break in export function to use block div
old_export = '''    clone.querySelectorAll('.word-page-break').forEach(el => {
        el.outerHTML = '<br clear="all" style="page-break-before:always;" />';
    });'''

new_export = '''    clone.querySelectorAll('.word-page-break').forEach(el => {
        el.style.display = 'block';
        el.style.pageBreakBefore = 'always';
        el.style.margin = '0';
        el.style.padding = '0';
        el.style.height = '0';
        el.style.lineHeight = '0';
        el.style.clear = 'both';
    });'''

content = content.replace(old_export, new_export)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done fixing page break logic!')
