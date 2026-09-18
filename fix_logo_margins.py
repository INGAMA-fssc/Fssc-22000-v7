import sys
import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Word Logo
old_word_logo = '''<div class="word-only-layout" style="display:none; font-family:Arial, sans-serif; font-weight:900; line-height:1; margin-bottom:2px; white-space:nowrap;">
                        <span style="font-size:38px; color:#0f172a; letter-spacing:-2px;">G</span><span style="font-size:32px; color:#dc2626; margin-left:-25px; position:relative; z-index:2; vertical-align:top;">I</span>
                    </div>'''

new_word_logo = '''<div class="word-only-layout" style="display:none; font-family:Arial, sans-serif; font-weight:900; line-height:1; margin-bottom:2px; white-space:nowrap;">
                        <span style="font-size:38px; color:#0f172a; letter-spacing:-18px;">G</span><span style="font-size:32px; color:#dc2626; vertical-align:baseline;">I</span>
                    </div>'''

content = content.replace(old_word_logo, new_word_logo)

# 2. Update TR.03 margins
old_tr03_table = '<table class="report-data-table" style="font-size:11px; margin-top:5px; margin-bottom:15px; width:auto; min-width:300px; border-collapse:collapse; border:1px solid #000;">'
new_tr03_table = '<table class="report-data-table" style="font-size:11px; margin-top:2px; margin-bottom:4px; width:auto; min-width:300px; border-collapse:collapse; border:1px solid #000;">'
content = content.replace(old_tr03_table, new_tr03_table)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done!')
