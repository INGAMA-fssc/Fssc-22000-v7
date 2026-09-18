import sys
import codecs
import base64

# Read base64
with open('gi_logo.png', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode('utf-8')

img_tag = f'<img src="data:image/png;base64,{b64}" style="width:40px; height:40px;" />'

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# The current HTML is:
old_logo = '<span style="font-size:38px; color:#0f172a;">G</span><span style="font-size:32px; color:#dc2626; margin-left:-22px; position:relative; top:-2px; display:inline-block;">I</span>'

content = content.replace(old_logo, img_tag)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done replacing logo with image tag!')
