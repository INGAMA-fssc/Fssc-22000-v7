import sys
import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

target_logo = '''                    <div style="display:inline-block; font-family:Arial, sans-serif; font-weight:900; line-height:1; margin-bottom:2px; white-space:nowrap;">
                        <span style="font-size:38px; color:#0f172a; letter-spacing:-2px;">G</span><span style="font-size:32px; color:#dc2626; margin-left:-25px; position:relative; z-index:2; vertical-align:top;">I</span>
                    </div>'''

original_logo = '''                    <div class="web-only-layout" style="position:relative; display:inline-block; font-family:Arial, sans-serif; font-weight:900; line-height:1; margin-bottom:2px;">
                        <span style="font-size:38px; color:#0f172a; letter-spacing:-2px;">G</span>
                        <span style="position:absolute; top:3px; left:50%; transform:translateX(-50%); font-size:32px; color:#dc2626; z-index:2;">I</span>
                    </div>
                    <!-- Logo Word -->
                    <div class="word-only-layout" style="display:none; font-family:Arial, sans-serif; font-weight:900; line-height:1; margin-bottom:2px; white-space:nowrap;">
                        <span style="font-size:38px; color:#0f172a; letter-spacing:-2px;">G</span><span style="font-size:32px; color:#dc2626; margin-left:-25px; position:relative; z-index:2; vertical-align:top;">I</span>
                    </div>'''
content = content.replace(target_logo, original_logo)


idx1 = content.find('<table width="100%" border="0" cellspacing="0" cellpadding="0" style="width:100%; border:none; border-collapse:collapse; margin-bottom:16px;">')
if idx1 != -1:
    idx2 = content.find('${html11}', idx1)
    if idx2 != -1:
        word_block = content[idx1:idx2]
        
        web_block = '''<div class="web-only-layout" style="display:grid;grid-template-columns:1fr 1fr;gap:20px;align-items:start;margin-bottom:16px;">
        <div>
          ${html03}
          ${html05}
          ${html06}
          ${html07}
        </div>
        <div>
          ${html08a}
          ${html08b}
          ${getMermaBadge(pd07?.tabla_total?.kg, pd08?.tabla_clasificada_total?.kg_clasificada, 'Merma/Cascara')}
          ${html09}
          ${getMermaBadge(pd08?.tabla_clasificada_total?.kg_clasificada, pd09?.tabla_total?.kg_salida, 'Merma-Desh')}
          ${html10}
          ${getMermaBadge(pd09?.tabla_total?.kg_salida, pd10?.tabla_total?.total_kg, 'MERMA')}
        </div>
      </div>
      <div class="web-only-layout">${bannerEmbalado}</div>
'''
        
        wrapped_word = '<div class="word-only-layout" style="display:none;">\n' + word_block + '</div>\n'
        content = content[:idx1] + web_block + wrapped_word + content[idx2:]

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done.')
