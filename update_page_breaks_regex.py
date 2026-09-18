import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Replace the injected break in TR.03
pattern1 = r'\$\{\(def\.code === \'RC\.CC\.17\' \|\| def\.code === \'RC\.CC\.04\' \|\| def\.code === \'RC\.CC\.06\'\) \? \'<br class=\"word-only-layout\" clear=\"all\" style=\"page-break-before:always; mso-break-type:section-break; display:none;\" />\' : \'\'\}'
replacement1 = r"${(def.code === 'RC.CC.17' || def.code === 'RC.CC.04' || def.code === 'RC.CC.06') ? '<div class=\"word-page-break\" style=\"display:none;\"></div>' : ''}"
content = re.sub(pattern1, replacement1, content)

# 2. Add outerHTML replacement in exportTrazabilidadToWord
pattern2 = r'(clone\.querySelectorAll\(\'\.word-only-layout\'\)\.forEach\(el => \{\s*el\.style\.display = \'block\';\s*\}\);)'
replacement2 = r"\1\n    clone.querySelectorAll('.word-page-break').forEach(el => {\n        el.outerHTML = '<br clear=\"all\" style=\"page-break-before:always; mso-break-type:section-break;\" />';\n    });"
content = re.sub(pattern2, replacement2, content)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Page break logic updated using regex.')
