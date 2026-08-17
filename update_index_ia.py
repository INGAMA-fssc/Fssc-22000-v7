import sys

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

import re

old_js = r"""  function rebuildAliases\(\)\{
    TAB_REFERENCE\.forEach\(function\(tab, idx\)\{
      qualityAliasMap\[tab\] = 'IA-' \+ String\(idx \+ 1\)\.padStart\(3, '0'\);
    \}\);
  \}"""

new_js = r"""  function rebuildAliases(){
    TAB_REFERENCE.forEach(function(tab, idx){
      let dynamicIA = 'IA-' + String(idx + 1).padStart(3, '0');
      
      try {
        if (window.AGGREGATES_BY_TAB_GENERATED && window.AGGREGATES_BY_TAB_GENERATED[tab]) {
           let rccc10 = window.AGGREGATES_BY_TAB_GENERATED[tab]['RC.CC.10'];
           if (rccc10 && rccc10['lote_exportacion_ia']) {
              dynamicIA = rccc10['lote_exportacion_ia'];
           }
        }
      } catch (e) {}
      
      qualityAliasMap[tab] = dynamicIA;
    });
  }"""

content = re.sub(old_js, new_js, content)

# I should also find where the IA is calculated for `trazLoteSelect` inside `populateTrazLotesDropdown`
# Currently it is:
# let dynamicIA = 'IA-001';
# if (window.TAB_REFERENCE && currentTrazLote) {
#    const lotIndex = window.TAB_REFERENCE.indexOf(currentTrazLote);
#    if (lotIndex !== -1) {
#       dynamicIA = 'IA-' + String(lotIndex + 1).padStart(3, '0');

old_js_traz = r"""                      let dynamicIA = 'IA-001';
                      if \(window\.TAB_REFERENCE && currentTrazLote\) \{
                          const lotIndex = window\.TAB_REFERENCE\.indexOf\(currentTrazLote\);
                          if \(lotIndex !== -1\) \{
                              dynamicIA = 'IA-' \+ String\(lotIndex \+ 1\)\.padStart\(3, '0'\);
                          \}
                      \}"""

new_js_traz = r"""                      let dynamicIA = qualityAliasMap[currentTrazLote] || 'IA-001';"""

content = re.sub(old_js_traz, new_js_traz, content)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated index.html to read IA from RC.CC.10")
