import sys
import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
skip = False
for i, line in enumerate(lines):
    if "clone.querySelectorAll('.word-page-break').forEach(el => {" in line:
        skip = True
        new_lines.append("    clone.querySelectorAll('.word-page-break').forEach(el => {\n")
        new_lines.append('        el.outerHTML = \'<br clear="all" style="page-break-before:always;" />\';\n')
        new_lines.append("    });\n")
        continue
    if skip:
        if '});' in line:
            skip = False
        continue
    new_lines.append(line)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('Done robust replacement!')
