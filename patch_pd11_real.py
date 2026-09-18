import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    lines = f.readlines()

new_lines = []
skip = False
for i, line in enumerate(lines):
    if "const rows11 = filtered11.map(r => {" in line:
        skip = True
        new_lines.append(line)
        new_lines.append("""        let cajasVal = r._cajas_raw || 0;
        let kilosVal = r._kilos_raw || 0;
        if (isMedium) {
          cajasVal = r.medium_cajas || 0;
          kilosVal = r.medium_kg || 0;
        } else if (isMidget) {
          cajasVal = r.midget_cajas || 0;
          kilosVal = r.midget_kg || 0;
        }
        const cajasStr = cajasVal > 0 ? cajasVal.toString() : '-';
        const kilosStr = kilosVal > 0 ? kilosVal.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' kg' : '-';
        const fechaFmt = formatTrazFecha(r.fecha);
        return [fechaFmt, r.plla || '-', (r.lote && r.lote !== '-') ? r.lote : '-', cajasStr, kilosStr];
""")
    elif "});" in line and skip:
        skip = False
        new_lines.append("      });\n")
    elif not skip:
        new_lines.append(line)

# Now fix tot11
final_lines = []
skip = False
for i, line in enumerate(new_lines):
    if "let totalCajas = 0, totalKilos = 0;" in line:
        skip = True
        final_lines.append("""      let totalCajas = 0, totalKilos = 0;
      pd11.tabla_rows.forEach(r => { 
        if (isMedium) {
          totalCajas += (r.medium_cajas || 0); 
          totalKilos += (r.medium_kg || 0); 
        } else if (isMidget) {
          totalCajas += (r.midget_cajas || 0); 
          totalKilos += (r.midget_kg || 0); 
        } else {
          totalCajas += (r._cajas_raw || 0); 
          totalKilos += (r._kilos_raw || 0); 
        }
      });
""")
    elif "const tot11 = [" in line and skip:
        skip = False
        final_lines.append(line)
    elif not skip:
        final_lines.append(line)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.writelines(final_lines)

print("Patch applied for PD.11")
