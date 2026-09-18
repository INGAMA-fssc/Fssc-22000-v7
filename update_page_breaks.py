import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Change the injected break in TR.03
old_tr03_break = r'<\? \'<br class="word-only-layout" clear="all" style="page-break-before:always; mso-break-type:section-break; display:none;" />\' : \'\'}'
# wait, better to replace the whole line:
target1 = r"${(def.code === 'RC.CC.17' || def.code === 'RC.CC.04' || def.code === 'RC.CC.06') ? '<br class=\"word-only-layout\" clear=\"all\" style=\"page-break-before:always; mso-break-type:section-break; display:none;\" />' : ''}"
replacement1 = r"${(def.code === 'RC.CC.17' || def.code === 'RC.CC.04' || def.code === 'RC.CC.06') ? '<div class=\"word-page-break\" style=\"display:none;\"></div>' : ''}"
content = content.replace(target1, replacement1)

# 2. Add outerHTML replacement in exportTrazabilidadToWord
target2 = '''    clone.querySelectorAll('.word-only-layout').forEach(el => {
        el.style.display = 'block';
    });'''
replacement2 = '''    clone.querySelectorAll('.word-only-layout').forEach(el => {
        el.style.display = 'block';
    });
    clone.querySelectorAll('.word-page-break').forEach(el => {
        el.outerHTML = '<br clear="all" style="page-break-before:always; mso-break-type:section-break;" />';
    });'''
content = content.replace(target2, replacement2)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Page break logic updated.')
