import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

old_pd11 = """      const rows11 = filtered11.map(r => {
        let ratio = 1;
        if (isMedium || isMidget) {
          ratio = isMedium ? (pllaRatios[r.plla]?.medium || 0) : (pllaRatios[r.plla]?.midget || 0);
        }
        const cajasStr = (r._cajas_raw !== undefined && r._cajas_raw !== null && r._cajas_raw !== 0) ? (Math.round((r._cajas_raw || 0) * ratio) > 0 ? Math.round((r._cajas_raw || 0) * ratio).toString() : '-') : '-';
        const kilosStr = (r._kilos_raw !== undefined && r._kilos_raw !== null && r._kilos_raw !== 0) ? getTipoKg(r, Number(r._kilos_raw).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' kg', r._kilos_raw) + ' kg' : '-';
        const fechaFmt = formatTrazFecha(r.fecha);
        return [fechaFmt, r.plla || '-', (r.lote && r.lote !== '-') ? r.lote : '-', cajasStr, kilosStr];
      });"""

new_pd11 = """      const rows11 = filtered11.map(r => {
        let cajasVal = r._cajas_raw || 0;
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
      });"""

content = content.replace(old_pd11, new_pd11)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Patch applied.")
