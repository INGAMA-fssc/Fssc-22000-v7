import sys
import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('font-size: 8pt !important;', 'font-size: ${currentTrazTab === 3 ? \'8pt\' : \'8.5pt\'} !important;')
content = content.replace('font-size: 9pt !important;', 'font-size: ${currentTrazTab === 3 ? \'9pt\' : \'9.5pt\'} !important;')

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done applying conditional font sizes safely!')
