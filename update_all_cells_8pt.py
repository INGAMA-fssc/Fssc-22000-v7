import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Define the codes of the text-heavy tables
codes = ['RC.PD.03', 'RC.PD.05', 'RC.CC.17', 'RC.CC.08', 'RC.CC.09', 'RC.CC.10']

for code in codes:
    if code in ['RC.CC.09', 'RC.CC.10']:
        pattern = r"(} else if \(def\.code === 'RC\.CC\.09' \|\| def\.code === 'RC\.CC\.10'\) \{)(.*?)(?=\} else if|\}\s*$)"
    else:
        pattern = r"(} else if \(def\.code === '" + code + r"'\) \{)(.*?)(?=\} else if|\}\s*$)"
    
    match = re.search(pattern, content, re.DOTALL)
    if match:
        prefix = match.group(1)
        block = match.group(2)
        
        # Remove existing font-size declarations to avoid duplicates
        block = re.sub(r'font-size:[^;]+;', '', block)
        # Apply padding:2px; font-size:8pt; to every padding:4px;
        block = re.sub(r'padding:4px;', 'padding:2px; font-size:8pt;', block)
        
        # In case we already changed some to padding:2px; earlier, apply font-size:8pt; to them too, avoiding double insertion
        block = re.sub(r'padding:2px;(\s*font-size:8pt;)?', 'padding:2px; font-size:8pt;', block)
        
        content = content[:match.start()] + prefix + block + content[match.end():]

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done applying 8pt to ALL cells in text-heavy tables!')
