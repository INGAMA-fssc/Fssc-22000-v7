import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix rows11
pattern_11 = r'const rows11 = filtered11\.map\(r => \[r\.fecha[^\n]+;\s+const kilosStr[^\n]+;\s+const fechaFmt[^\n]+;\s+return \[fechaFmt[^\n]+;\s+\}\);'
fixed_11 = r'''const rows11 = filtered11.map(r => {
        const cajasStr = (r._cajas_raw !== undefined && r._cajas_raw !== null && r._cajas_raw !== 0) ? Math.round(r._cajas_raw).toString() : '—';
        const kilosStr = (r._kilos_raw !== undefined && r._kilos_raw !== null && r._kilos_raw !== 0) ? Number(r._kilos_raw).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' kg' : '—';
        const fechaFmt = formatTrazFecha(r.fecha);
        return [fechaFmt, r.plla || '—', (r.lote && r.lote !== '—') ? r.lote : '—', cajasStr, kilosStr];
      });'''

content = re.sub(pattern_11, fixed_11, content, flags=re.MULTILINE)

# Fix rows12
pattern_12 = r'const rows12 = filtered12\.map\(r => \[r\.fecha[^\n]+;\s+const cajasSal[^\n]+;\s+const saldo[^\n]+;\s+return \[r\.fecha[^\n]+;\s+\}\);'
fixed_12 = r'''const rows12 = filtered12.map(r => {
        const cajasIng = r.caja_ing ? Math.round(r.caja_ing).toString() : '0';
        const cajasSal = r.caja_sal ? Math.round(r.caja_sal).toString() : '0';
        const saldo = r.saldo ? Math.round(r.saldo).toString() : '0';
        return [r.fecha || '—', r.plla || '—', cajasIng, cajasSal, saldo, r.lotes || ''];
      });'''

content = re.sub(pattern_12, fixed_12, content, flags=re.MULTILINE)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
