import sys
import codecs
import base64
import re

# Read base64
with open('gi_logo_perfect.png', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode('utf-8')

img_tag = f'<img src="data:image/png;base64,{b64}" style="width:40px; height:40px;" />'

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

content = re.sub(r'<img src="data:image/png;base64,[^"]+" style="width:40px; height:40px;" />', img_tag, content)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done updating image tag to Arial Black!')
