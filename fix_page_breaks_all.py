import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    # Restore TR.01 / TR.02
    if '<!-- Salto de p' in line or '<!-- Salto de' in line:
        if i+1 < len(lines) and 'page-break-before:always;' in lines[i+1] and 'mso-break-type:section-break' not in lines[i+1]:
            lines[i+1] = lines[i+1].replace('page-break-before:always;', 'page-break-before:always; mso-break-type:section-break;')

    # Fix TR.03 export page break (replace outerHTML with style attributes)
    if "clone.querySelectorAll('.word-page-break').forEach" in line:
        if i+1 < len(lines) and 'el.outerHTML' in lines[i+1]:
            lines[i+1] = '''        el.style.display = 'block';
        el.style.pageBreakBefore = 'always';
        el.style.margin = '0';
        el.style.padding = '0';
        el.style.height = '0';
        el.style.lineHeight = '0';
        el.style.clear = 'both';\n'''

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.writelines(lines)
print('Done!')
