import sys

file = 'index.html'
with open(file, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace for RC.TR.04
old_tr4 = """      let row2 = '';
      if (bab > 0 || bn > 0 || be > 0 || chipped > 0) {
          row2 = `<tr><td style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td style="border:1px solid #000; padding:4px; text-align:left;">
              ${bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BRO KEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BRO KEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BRO KEN E</strong>
          </td></tr>`;
      }"""
new_tr4 = """      let row2 = '';
      if (tinny > 0 || bab > 0 || bn > 0 || be > 0 || chipped > 0) {
          row2 = `<tr><td style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td style="border:1px solid #000; padding:4px; text-align:left;">
              ${tinny + bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BRO KEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BRO KEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BRO KEN E</strong>
          </td></tr>`;
      }"""
content = content.replace(old_tr4, new_tr4)

# Replace for RC.TR.05
old_tr5 = """        let row2 = '';
        if (bab > 0 || bn > 0 || be > 0 || chipped > 0) {
            row2 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                ${bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BRO KEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BRO KEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BRO KEN E</strong>
            </td></tr>`;
        }"""
new_tr5 = """        let row2 = '';
        if (tinny > 0 || bab > 0 || bn > 0 || be > 0 || chipped > 0) {
            row2 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                ${tinny + bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BRO KEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BRO KEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BRO KEN E</strong>
            </td></tr>`;
        }"""
content = content.replace(old_tr5, new_tr5)

with open(file, 'w', encoding='utf-8') as f:
    f.write(content)
