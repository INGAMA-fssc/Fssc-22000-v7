import sys
import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the word-page-break logic in exportTrazabilidadToWord
old_break_logic = '''    clone.querySelectorAll('.word-page-break').forEach(el => {
        el.style.display = 'block';
        el.style.pageBreakBefore = 'always';
        el.style.margin = '0';
        el.style.padding = '0';
        el.style.height = '0';
        el.style.lineHeight = '0';
        el.style.clear = 'both';
    });'''

new_break_logic = '''    clone.querySelectorAll('.word-page-break').forEach(el => {
        el.outerHTML = '<br clear="all" style="page-break-before:always;" />';
    });'''

content = content.replace(old_break_logic, new_break_logic)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done fixing page break logic to outerHTML br!')
