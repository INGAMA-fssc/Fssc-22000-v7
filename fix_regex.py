import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# I will use a robust regex to replace the entire block that hides row1 and row2
pattern1 = re.compile(
    r"let row1 = '';\s*if \(med > 0 \|\| mid > 0 \|\| tinny > 0\) \{\s*row1 = `<tr><td style=\"border:1px solid #000; padding:4px; text-align:right;\">En custodia del cliente =</td><td style=\"border:1px solid #000; padding:4px; text-align:left;\">\s*\$\{med \+ mid\} cajas : &nbsp;&nbsp;&nbsp;&nbsp; \$\{med\} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{mid\} <strong>MIDGET</strong>\s*</td></tr>`;\s*\}\s*let row2 = '';\s*if \(tinny > 0 \|\| bab > 0 \|\| bn > 0 \|\| be > 0 \|\| chipped > 0\) \{\s*row2 = `<tr><td style=\"border:1px solid #000; padding:4px; text-align:right;\">En custodia del cliente =</td><td style=\"border:1px solid #000; padding:4px; text-align:left;\">\s*\$\{tinny \+ bab \+ bn \+ be \+ chipped\} cajas : &nbsp;&nbsp;&nbsp;&nbsp; \$\{tinny\} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{chipped\} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{bab\} <strong>BROKEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{bn\} <strong>BROKEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{be\} <strong>BROKEN E</strong>\s*</td></tr>`;\s*\}\s*if \(!row1 && !row2\) \{\s*row1 = `<tr><td style=\"border:1px solid #000; padding:4px; text-align:right;\">En custodia del cliente =</td><td style=\"border:1px solid #000; padding:4px; text-align:left;\">\s*\$\{totalCustodia\} cajas\s*</td></tr>`;\s*\}",
    re.MULTILINE | re.DOTALL
)

new_1 = r"""      let row1 = `<tr><td style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td style="border:1px solid #000; padding:4px; text-align:left;">
              ${med + mid} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong>
          </td></tr>`;
      let row2 = `<tr><td style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td style="border:1px solid #000; padding:4px; text-align:left;">
                ${tinny + bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BROKEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BROKEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BROKEN E</strong>
            </td></tr>`;"""


pattern2 = re.compile(
    r"let row1 = '';\s*if \(med > 0 \|\| mid > 0 \|\| tinny > 0\) \{\s*row1 = `<tr><td colspan=\"2\" style=\"border:1px solid #000; padding:4px; text-align:right;\">En custodia del cliente =</td><td colspan=\"6\" style=\"border:1px solid #000; padding:4px; text-align:left;\">\s*\$\{med \+ mid\} cajas : &nbsp;&nbsp;&nbsp;&nbsp; \$\{med\} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{mid\} <strong>MIDGET</strong>\s*</td></tr>`;\s*\}\s*let row2 = '';\s*if \(tinny > 0 \|\| bab > 0 \|\| bn > 0 \|\| be > 0 \|\| chipped > 0\) \{\s*row2 = `<tr><td colspan=\"2\" style=\"border:1px solid #000; padding:4px; text-align:right;\">En custodia del cliente =</td><td colspan=\"6\" style=\"border:1px solid #000; padding:4px; text-align:left;\">\s*\$\{tinny \+ bab \+ bn \+ be \+ chipped\} cajas : &nbsp;&nbsp;&nbsp;&nbsp; \$\{tinny\} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{chipped\} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{bab\} <strong>BROKEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{bn\} <strong>BROKEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; \$\{be\} <strong>BROKEN E</strong>\s*</td></tr>`;\s*\}",
    re.MULTILINE | re.DOTALL
)

new_2 = r"""        let row1 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                ${med + mid} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong>
            </td></tr>`;
        let row2 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                  ${tinny + bab + bn + be + chipped} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${chipped} <strong>CHIPPED</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bab} <strong>BROKEN A &amp; B</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${bn} <strong>BROKEN N</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${be} <strong>BROKEN E</strong>
              </td></tr>`;"""

content = pattern1.sub(new_1, content)
content = pattern2.sub(new_2, content)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Regex replace finished!")
