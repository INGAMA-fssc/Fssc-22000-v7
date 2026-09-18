import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

pattern = r'(let html = `)\s*(<div style="font-weight:bold; color:#d32f2f; font-size:11px; margin-top:15px; text-transform:uppercase;">)'

replacement = r'''\1
                ${(def.code === 'RC.CC.17' || def.code === 'RC.CC.04' || def.code === 'RC.CC.06') ? '<br class="word-only-layout" clear="all" style="page-break-before:always; mso-break-type:section-break; display:none;" />' : ''}
                \2'''

new_content = re.sub(pattern, replacement, content)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(new_content)
print('Regex applied.')
