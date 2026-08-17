import sys
import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace hardcoded IA alias generator for top dashboard
old_kpi = r"const alias = idx !== -1 \? 'IA-' \+ String\(idx \+ 1\)\.padStart\(3, '0'\) : 'IA-001';"
new_kpi = r"const alias = qualityAliasMap[selectedTab] || 'IA-001';"
content = re.sub(old_kpi, new_kpi, content)

# Check if there are other hardcoded 'IA-' strings inside javascript logic
# In populateTrazLotesDropdown, dynamicIA is used for the traceability sheet.
# We already changed it to:
# let dynamicIA = qualityAliasMap[currentTrazLote] || 'IA-001';
# wait, my previous script had: 
# `old_js_traz = r"                      let dynamicIA = 'IA-001';\n                      if \(window\.TAB_REFERENCE && currentTrazLote\) \{\n                          const lotIndex = window\.TAB_REFERENCE\.indexOf\(currentTrazLote\);\n                          if \(lotIndex !== -1\) \{\n                              dynamicIA = 'IA-' \+ String\(lotIndex \+ 1\)\.padStart\(3, '0'\);\n                          \}\n                      \}"`
# But it seems the regex didn't match perfectly. Let's do it carefully.

old_traz = r"""let dynamicIA = 'IA-001';
                      if \(window\.TAB_REFERENCE && currentTrazLote\) \{
                          const lotIndex = window\.TAB_REFERENCE\.indexOf\(currentTrazLote\);
                          if \(lotIndex !== -1\) \{
                              dynamicIA = 'IA-' \+ String\(lotIndex \+ 1\)\.padStart\(3, '0'\);
                          \}
                      \}"""
new_traz = r"""let dynamicIA = qualityAliasMap[currentTrazLote] || 'IA-001';"""
content = re.sub(old_traz, new_traz, content, flags=re.DOTALL)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated index.html to comprehensively use qualityAliasMap for IA aliases")
