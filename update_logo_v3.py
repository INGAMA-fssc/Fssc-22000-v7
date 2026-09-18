import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

def replacer(match):
    b64 = match.group(1)
    return f'<img src="data:image/png;base64,{b64}" width="38" height="38" style="margin-top:2px;" />'

content = re.sub(r'<img src="data:image/png;base64,([^"]+)" style="[^"]+" />', replacer, content)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done fixing image size!')
