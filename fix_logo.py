import sys
import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix logo
old_logo = '<span style="font-size:38px; color:#0f172a; letter-spacing:-18px;">G</span><span style="font-size:32px; color:#dc2626; position:relative; top:-2px; display:inline-block;">I</span>'
new_logo = '<span style="font-size:38px; color:#0f172a;">G</span><span style="font-size:32px; color:#dc2626; margin-left:-22px; position:relative; top:-2px; display:inline-block;">I</span>'
content = content.replace(old_logo, new_logo)

# Update page break 04 vs 08
old_breaks = "def.code === 'RC.CC.17' || def.code === 'RC.CC.08' || def.code === 'RC.CC.06'"
new_breaks = "def.code === 'RC.CC.17' || def.code === 'RC.CC.04' || def.code === 'RC.CC.06'"
content = content.replace(old_breaks, new_breaks)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done fixing logo and page breaks!')
