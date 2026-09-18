import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update page breaks for TR.03: 17, 08, 06
# Replace 'RC.CC.04' with 'RC.CC.08' in the condition
pattern_breaks = r"\$\{\(def\.code === 'RC\.CC\.17' \|\| def\.code === 'RC\.CC\.04' \|\| def\.code === 'RC\.CC\.06'\) \? '<div class=\"word-page-break\" style=\"display:none;\"></div>' : ''\}"
replacement_breaks = r"${(def.code === 'RC.CC.17' || def.code === 'RC.CC.08' || def.code === 'RC.CC.06') ? '<div class=\"word-page-break\" style=\"display:none;\"></div>' : ''}"
content = re.sub(pattern_breaks, replacement_breaks, content)

# 2. Add margin-left: 0 to tables in Word export CSS to prevent centering
# Find the table selector in msoStyles
pattern_css = r'''        table \{
            border-collapse: collapse;
        \}'''
replacement_css = r'''        table {
            border-collapse: collapse;
            margin-left: 0 !important;
        }'''
content = re.sub(pattern_css, replacement_css, content)

# Also explicitly add margin-left: 0 to the inline style of TR.03 tables just to be absolutely sure
pattern_inline = r'<table class="report-data-table" style="font-size:11px; margin-top:2px; margin-bottom:4px; width:auto; min-width:300px; border-collapse:collapse; border:1px solid #000;">'
replacement_inline = r'<table class="report-data-table" style="font-size:11px; margin-top:2px; margin-bottom:4px; margin-left:0; width:auto; min-width:300px; border-collapse:collapse; border:1px solid #000;">'
content = re.sub(pattern_inline, replacement_inline, content)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Page breaks and table alignment updated.')
