import sys
import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

target = 'let html = `\n                <div style="font-weight:bold; color:#d32f2f; font-size:11px; margin-top:15px; text-transform:uppercase;">'

replacement = '''let html = `
                ${(def.code === 'RC.CC.17' || def.code === 'RC.CC.04' || def.code === 'RC.CC.06') ? '<br class="word-only-layout" clear="all" style="page-break-before:always; mso-break-type:section-break; display:none;" />' : ''}
                <div style="font-weight:bold; color:#d32f2f; font-size:11px; margin-top:15px; text-transform:uppercase;">'''

content = content.replace(target, replacement)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Page breaks injected.')
