import sys
import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

old_rebuild = r"""function rebuildAliases\(\)\{
  TAB_REFERENCE\.forEach\(function\(tab, idx\)\{
    let dynamicIA = null;
    try \{
      if \(window\.AGGREGATES_BY_TAB_GENERATED && window\.AGGREGATES_BY_TAB_GENERATED\[tab\]\) \{
         let rccc10 = window\.AGGREGATES_BY_TAB_GENERATED\[tab\]\['RC\.CC\.10'\];
         if \(rccc10 && rccc10\['lote_exportacion_ia'\]\) \{
            dynamicIA = rccc10\['lote_exportacion_ia'\];
         \}
      \}
    \} catch \(e\) \{\}
    qualityAliasMap\[tab\] = dynamicIA;
  \}\);
\}"""

new_rebuild = r"""function rebuildAliases(){
  TAB_REFERENCE.forEach(function(tab, idx){
    let dynamicIA = null;
    try {
      if (window.AGGREGATES_BY_TAB_GENERATED && window.AGGREGATES_BY_TAB_GENERATED[tab]) {
         let rccc10 = window.AGGREGATES_BY_TAB_GENERATED[tab]['RC.CC.10'];
         if (rccc10 && rccc10.controles && rccc10.controles['lote_exportacion_ia']) {
            dynamicIA = rccc10.controles['lote_exportacion_ia'].valor;
         }
      }
    } catch (e) {}
    qualityAliasMap[tab] = dynamicIA;
  });
}"""

content = re.sub(old_rebuild, new_rebuild, content, flags=re.DOTALL)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Fixed rebuildAliases path traversal")
