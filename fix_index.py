import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix filterFlujoTable grouping logic
pattern_filter = r'''(    let i = 0;\n    while \(i < rows\.length\) \{\n      let r = rows\[i\];\n      if \(r\._tipo === 'TOTAL_GENERAL'\) \{\n        r\._isFirst = true;\n        r\._rowspan = 1;\n        i\+\+;\n        continue;\n      \})\n\n      let groupLote = r\.lote_proveedor;\n      let span = 1;\n      let j = i \+ 1;\n      while \(j < rows\.length && rows\[j\]\.lote_proveedor === groupLote && rows\[j\]\._tipo !== 'TOTAL_GENERAL'\) \{'''

repl_filter = r'''\1
    
    if (r._tipo === 'TOTALES') {
      r._isFirst = true;
      r._rowspan = 1;
      i++;
      continue;
    }

    let groupLote = r.lote_proveedor;
    let span = 1;
    let j = i + 1;
    while (j < rows.length && rows[j].lote_proveedor === groupLote && rows[j]._tipo === 'dato') {'''

content, count_filter = re.subn(pattern_filter, repl_filter, content)

# Fix iaHtml logic in buildFlujoRow
pattern_ia = r'''(  let iaHtml = '';\n  if \(r\._tipo === 'TOTAL_GENERAL'\) \{\n    iaHtml = td\(''\);\n  \}) else if \(r\._isFirst\) \{\n    const iaText = r\.ia \|\| '-';\n    iaHtml = `<td rowspan="\$\{r\._rowspan\}" style="padding:15px 0; text-align:center; border-bottom:1px solid rgba\(255,255,255,0\.05\); border-right:1px solid rgba\(255,255,255,0\.1\); border-left:1px solid rgba\(255,255,255,0\.1\); background: rgba\(30, 58, 95, 0\.4\); vertical-align:middle; width:40px; min-width:40px;">\n      <span style="writing-mode: vertical-rl; transform: rotate\(180deg\); font-weight:800; color:var\(--accent\); font-size:14px; letter-spacing:2px; display:inline-block; white-space:nowrap;">\$\{iaText\}</span>\n    </td>`;\n  \}'''

repl_ia = r'''\1 else if (r._tipo === 'TOTALES') {
    iaHtml = td('');
  } else if (r._isFirst) {
    const iaText = r.ia || '-';
    iaHtml = `<td rowspan="${r._rowspan}" style="padding:15px 0; text-align:center; border-bottom:1px solid rgba(255,255,255,0.05); border-right:1px solid rgba(255,255,255,0.1); border-left:1px solid rgba(255,255,255,0.1); background: rgba(30, 58, 95, 0.4); vertical-align:middle; width:40px; min-width:40px;">
      <div style="writing-mode: vertical-rl; text-orientation: mixed; transform: rotate(180deg); font-weight:800; color:var(--accent); font-size:14px; letter-spacing:2px; margin: auto; height: 100px;">${iaText}</div>
    </td>`;
  }'''

content, count_ia = re.subn(pattern_ia, repl_ia, content)


if count_filter > 0 and count_ia > 0:
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Replacements successful!")
else:
    print(f"Failed! filter={count_filter}, ia={count_ia}")
