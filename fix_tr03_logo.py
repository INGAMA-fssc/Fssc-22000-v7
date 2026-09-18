import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Remove global width: 100% from exportTrazabilidadToWord
css_target = '''        table {
            width: 100%;
            border-collapse: collapse;
        }'''
css_replace = '''        table {
            border-collapse: collapse;
        }'''
content = content.replace(css_target, css_replace)

# 2. Replace original logo with dual-layout logo in TR.01, TR.03, TR.04, TR.05
# The original logo looks like this:
logo_pattern = r'<div style="position:relative; display:inline-block; font-family:Arial, sans-serif; font-weight:900; line-height:1; margin-bottom:2px;">\s*<span style="font-size:38px; color:#0f172a; letter-spacing:-2px;">G</span>\s*<span style="position:absolute; top:3px; left:50%; transform:translateX\(-50%\); font-size:32px; color:#dc2626; z-index:2;">I</span>\s*</div>'

dual_logo = '''<div class="web-only-layout" style="position:relative; display:inline-block; font-family:Arial, sans-serif; font-weight:900; line-height:1; margin-bottom:2px;">
                        <span style="font-size:38px; color:#0f172a; letter-spacing:-2px;">G</span>
                        <span style="position:absolute; top:3px; left:50%; transform:translateX(-50%); font-size:32px; color:#dc2626; z-index:2;">I</span>
                    </div>
                    <!-- Logo Word -->
                    <div class="word-only-layout" style="display:none; font-family:Arial, sans-serif; font-weight:900; line-height:1; margin-bottom:2px; white-space:nowrap;">
                        <span style="font-size:38px; color:#0f172a; letter-spacing:-2px;">G</span><span style="font-size:32px; color:#dc2626; margin-left:-25px; position:relative; z-index:2; vertical-align:top;">I</span>
                    </div>'''

content = re.sub(logo_pattern, dual_logo, content)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Applied global width and logo fixes.')
