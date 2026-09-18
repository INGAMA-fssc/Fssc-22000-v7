import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    lines = f.readlines()

new_lines = []
skip = False
for i, line in enumerate(lines):
    if "const tot12 = [" in line:
        skip = True
        new_lines.append("""      let totalSaldo12 = 0;
      pd12.tabla_rows.forEach(r => {
        if (isMedium) totalSaldo12 += (r.medium_saldo || 0);
        else if (isMidget) totalSaldo12 += (r.midget_saldo || 0);
        else totalSaldo12 += (r.saldo || 0);
      });
      const tot12 = [
        'TOTAL SALDO DE CAJAS', '', '', '',
        totalSaldo12 > 0 ? Math.round(totalSaldo12).toString() : '0',
        ''
      ];
""")
    elif "];" in line and skip:
        skip = False
    elif not skip:
        new_lines.append(line)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.writelines(new_lines)

print("Patch applied for PD.12")
