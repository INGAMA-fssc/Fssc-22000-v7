import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

pattern = r'<div class="word-only-layout"[^>]*>\s*<span style="font-size:38px; color:#0f172a; letter-spacing:-2px;">G</span><span style="font-size:32px; color:#dc2626; margin-left:-25px; position:relative; z-index:2; vertical-align:top;">I</span>\s*</div>'

new_word_logo = '''<div class="word-only-layout" style="display:none; font-family:Arial, sans-serif; font-weight:900; line-height:1; margin-bottom:2px; white-space:nowrap;">
                        <span style="font-size:38px; color:#0f172a; letter-spacing:-18px;">G</span><span style="font-size:32px; color:#dc2626; position:relative; top:-2px; display:inline-block;">I</span>
                    </div>'''

content = re.sub(pattern, new_word_logo, content)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Regex logo applied.')
