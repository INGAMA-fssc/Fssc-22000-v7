import sys
import codecs
import base64
import re

# Read base64
with open('gi_logo_perfect_v2.png', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode('utf-8')

img_tag = f'<img src="data:image/png;base64,{b64}" style="height:38px; width:auto; margin-top:2px;" />'

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Update logo
content = re.sub(r'<img src="data:image/png;base64,[^"]+" style="[^"]+" />', img_tag, content)

# Remove space below BENEFICIADORA
content = content.replace('margin-bottom:4px; color:#475569;">BENEFICIADORA', 'margin-bottom:0px; color:#475569;">BENEFICIADORA')

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done updating logo v2 and removing space!')
