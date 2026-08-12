import sys, re
file = 'index.html'
with open(file, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace RC.TR.04 row2
pat4 = r'if \(bab > 0 \|\| bn > 0 \|\| be > 0 \|\| chipped > 0\) \{\s*row2 = `<tr><td style=\"border:1px solid #000; padding:4px; text-align:right;\">En custodia del cliente =</td><td style=\"border:1px solid #000; padding:4px; text-align:left;\">\s*\$\{bab \+ bn \+ be \+ chipped\} cajas : &nbsp;&nbsp;&nbsp;&nbsp; \$\{chipped\} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{bab\} <strong>BRO KEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{bn\} <strong>BRO KEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{be\} <strong>BRO KEN E</strong>\s*</td></tr>`;\s*\}'
rep4 = r'''if (tinny > 0 || bab > 0 || bn > 0 || be > 0 || chipped > 0) {
          row2 = `<tr><td style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td style="border:1px solid #000; padding:4px; text-align:left;">
              ${tinny + bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BRO KEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BRO KEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BRO KEN E</strong>
          </td></tr>`;
      }'''
content = re.sub(pat4, rep4, content)

# Replace RC.TR.05 row2
pat5 = r'if \(bab > 0 \|\| bn > 0 \|\| be > 0 \|\| chipped > 0\) \{\s*row2 = `<tr><td colspan=\"2\" style=\"border:1px solid #000; padding:4px; text-align:right;\">En custodia del cliente =</td><td colspan=\"6\" style=\"border:1px solid #000; padding:4px; text-align:left;\">\s*\$\{bab \+ bn \+ be \+ chipped\} cajas : &nbsp;&nbsp;&nbsp;&nbsp; \$\{chipped\} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{bab\} <strong>BRO KEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{bn\} <strong>BRO KEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{be\} <strong>BRO KEN E</strong>\s*</td></tr>`;\s*\}'
rep5 = r'''if (tinny > 0 || bab > 0 || bn > 0 || be > 0 || chipped > 0) {
            row2 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                ${tinny + bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BRO KEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BRO KEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BRO KEN E</strong>
            </td></tr>`;
        }'''
content = re.sub(pat5, rep5, content)

with open(file, 'w', encoding='utf-8') as f:
    f.write(content)
