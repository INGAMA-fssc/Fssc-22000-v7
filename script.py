import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

target_pattern = r'''  let iaHtml = '';\n  if \(r\._tipo === 'TOTAL_GENERAL'\) \{\n    iaHtml = td\(''\);\n  \} else if \(r\._isFirst\) \{\n    const iaText = r\.ia \|\| [^\n]+\n    iaHtml = `[^`]+`;\n  \}'''

replacement = '''  let iaHtml = '';
  if (r._tipo === 'TOTAL_GENERAL') {
    iaHtml = td('');
  } else if (r._isFirst) {
    const iaText = r.ia || '-';
    iaHtml = `<td rowspan="${r._rowspan}" style="padding:15px 0; text-align:center; border-bottom:1px solid rgba(255,255,255,0.05); border-right:1px solid rgba(255,255,255,0.1); border-left:1px solid rgba(255,255,255,0.1); background: rgba(30, 58, 95, 0.4); vertical-align:middle; width:40px; min-width:40px;">
      <span style="writing-mode: vertical-rl; transform: rotate(180deg); font-weight:800; color:var(--accent); font-size:14px; letter-spacing:2px; display:inline-block; white-space:nowrap;">${iaText}</span>
    </td>`;
  }'''

new_content, count = re.subn(target_pattern, replacement, content, count=1)

if count > 0:
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Replaced successfully!")
else:
    print("Pattern not found!")
