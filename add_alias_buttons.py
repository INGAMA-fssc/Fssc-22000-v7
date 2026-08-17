import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix 1: Buttons
# There are two instances of `btn.textContent=t;` 
# I will replace them with `btn.textContent = t === 'TODAS' ? t : t + ' (' + (qualityAliasMap[t] || 'IA-001') + ')';`
content = content.replace("btn.textContent=t;", "btn.textContent = t === 'TODAS' ? t : t + ' (' + (qualityAliasMap[t] || 'IA-001') + ')';")

# Fix 2: populateTrazLotesDropdown
# Find the exact string generating options
old_str_traz = 'html += `<option value="${lote}" ${isSel} style="background-color:#0f172a; color:#ffffff; font-weight:700; padding:10px;">'
content = re.sub(
    r'(html \+= `<option value="\$\{lote\}" \$\{isSel\} style="background-color:#0f172a; color:#ffffff; font-weight:700; padding:10px;">.*?Lote: \$\{lote\})(</option>`;)',
    r'\1 (${qualityAliasMap[lote] || "IA-001"})\2',
    content
)

# Fix 3: bitacora_lote_select
old_bitacora = r'(\$\{realLots\.map\(lot => `<option value="\$\{lot\}" \$\{selectedTab === lot \? "selected" : ""\}>\$\{lot\})(</option>`\)\.join\(\'\'\)\})'
content = re.sub(old_bitacora, r'\1 (${qualityAliasMap[lot] || "IA-001"})\2', content)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("IA alias replacements applied.")
