import sys
import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the TR.04 IA assignment
old_tr04 = r"let dynamicIA = 'IA-001';\s*if \(window\.TAB_REFERENCE && currentTrazLote\) \{\s*const lotIndex = window\.TAB_REFERENCE\.indexOf\(currentTrazLote\);\s*if \(lotIndex !== -1\) \{\s*dynamicIA = 'IA-' \+ String\(lotIndex \+ 1\)\.padStart\(3, '0'\);\s*\}\s*\}"
new_tr04 = r"let dynamicIA = qualityAliasMap[currentTrazLote] || 'N/A';"
content = re.sub(old_tr04, new_tr04, content, flags=re.DOTALL)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("TR.04 dynamicIA logic replaced")
