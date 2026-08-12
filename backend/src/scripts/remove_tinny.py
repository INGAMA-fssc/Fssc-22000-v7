import sys

file = 'index.html'
with open(file, 'r', encoding='utf-8') as f:
    content = f.read()

target = """        let row1 = '';
        if (med > 0 || mid > 0 || tinny > 0) {
            row1 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                ${med + mid + tinny} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong>
            </td></tr>`;
        }"""

replacement = """        let row1 = '';
        if (med > 0 || mid > 0 || tinny > 0) {
            row1 = `<tr><td colspan="2" style="border:1px solid #000; padding:4px; text-align:right;">En custodia del cliente =</td><td colspan="6" style="border:1px solid #000; padding:4px; text-align:left;">
                ${med + mid} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong>
            </td></tr>`;
        }"""

if target in content:
    content = content.replace(target, replacement)
    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Replaced successfully")
else:
    print("Target not found. Let's try matching with regex.")
    import re
    # Just replace the string part directly
    target2 = "${med + mid + tinny} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${tinny} <strong>TINNY</strong>"
    rep2 = "${med + mid} cajas : &nbsp;&nbsp;&nbsp;&nbsp; ${med} <strong>MEDIUM</strong> &nbsp;&nbsp;&nbsp;&nbsp; ${mid} <strong>MIDGET</strong>"
    if target2 in content:
        content = content.replace(target2, rep2)
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        print("Replaced string successfully")
    else:
        print("Could not find string")
