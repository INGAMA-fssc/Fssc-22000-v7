import sys
import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update rebuildAliases to remove the fallback "IA-00X"
old_rebuild = r"""function rebuildAliases\(\)\{
  TAB_REFERENCE\.forEach\(function\(tab, idx\)\{
    let dynamicIA = 'IA-' \+ String\(idx \+ 1\)\.padStart\(3, '0'\);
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
         if (rccc10 && rccc10['lote_exportacion_ia']) {
            dynamicIA = rccc10['lote_exportacion_ia'];
         }
      }
    } catch (e) {}
    qualityAliasMap[tab] = dynamicIA;
  });
}"""
content = re.sub(old_rebuild, new_rebuild, content, flags=re.DOTALL)

# 2. Top dashboard card logic
old_kpi = r"const alias = qualityAliasMap\[selectedTab\] \|\| 'IA-001';"
new_kpi = r"const alias = qualityAliasMap[selectedTab] || 'N/A';"
content = re.sub(old_kpi, new_kpi, content)

# 3. Dynamic IA in TR.04/TR.05
old_traz = r"let dynamicIA = qualityAliasMap\[currentTrazLote\] \|\| 'IA-001';"
new_traz = r"let dynamicIA = qualityAliasMap[currentTrazLote] || 'N/A';"
content = re.sub(old_traz, new_traz, content)

# 4. Dropdowns (populateTrazLotesDropdown)
old_traz_drop = r"\(\$\{qualityAliasMap\[lote\] \|\| \"IA-001\"\}\)"
new_traz_drop = r"${qualityAliasMap[lote] ? ` (${qualityAliasMap[lote]})` : ''}"
content = re.sub(old_traz_drop, new_traz_drop, content)

# 5. Dropdowns (bitacora_lote_select)
old_bitacora_drop = r"\(\$\{qualityAliasMap\[lot\] \|\| \"IA-001\"\}\)"
new_bitacora_drop = r"${qualityAliasMap[lot] ? ` (${qualityAliasMap[lot]})` : ''}"
content = re.sub(old_bitacora_drop, new_bitacora_drop, content)

# 6. Buttons
old_btn = r"btn\.textContent = t === 'TODAS' \? t : t \+ ' \(' \+ \(qualityAliasMap\[t\] \|\| 'IA-001'\) \+ '\)';"
new_btn = r"btn.textContent = t === 'TODAS' ? t : (qualityAliasMap[t] ? t + ' (' + qualityAliasMap[t] + ')' : t);"
content = re.sub(old_btn, new_btn, content)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated index.html logic to hide IA parenthesis if missing, and update TR.04/TR.05 defaults")
