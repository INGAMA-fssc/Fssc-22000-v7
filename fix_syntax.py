import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix setView
content = content.replace("setView(''+v+'')", "setView('\\''+v+'\\'')")

# Fix rows11
broken_rows11 = """      const filtered11 = filterPllas(pd11.tabla_rows);
      const rows11 = filtered11.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-']);
        const kilosStr = (r._kilos_raw !== undefined && r._kilos_raw !== null && r._kilos_raw !== 0) ? Number(r._kilos_raw).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' kg' : '—';
        const fechaFmt = formatTrazFecha(r.fecha);
        return [fechaFmt, r.plla || '—', (r.lote && r.lote !== '—') ? r.lote : '—', cajasStr, kilosStr];
      });"""

fixed_rows11 = """      const filtered11 = filterPllas(pd11.tabla_rows);
      const rows11 = filtered11.map(r => {
        const cajasStr = (r._cajas_raw !== undefined && r._cajas_raw !== null && r._cajas_raw !== 0) ? Math.round(r._cajas_raw).toString() : '—';
        const kilosStr = (r._kilos_raw !== undefined && r._kilos_raw !== null && r._kilos_raw !== 0) ? Number(r._kilos_raw).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' kg' : '—';
        const fechaFmt = formatTrazFecha(r.fecha);
        return [fechaFmt, r.plla || '—', (r.lote && r.lote !== '—') ? r.lote : '—', cajasStr, kilosStr];
      });"""

content = content.replace(broken_rows11, fixed_rows11)

# Fix rows12
broken_rows12 = """      const filtered12 = filterPllas(pd12.tabla_rows);
      const rows12 = filtered12.map(r => [r.fecha || '-', r.plla || '-', r.cajas || '-', r.kg || '-']);
        const cajasSal = r.caja_sal ? Math.round(r.caja_sal).toString() : '0';
        const saldo = r.saldo ? Math.round(r.saldo).toString() : '0';
        return [r.fecha || '—', r.plla || '—', cajasIng, cajasSal, saldo, r.lotes || ''];
      });"""

fixed_rows12 = """      const filtered12 = filterPllas(pd12.tabla_rows);
      const rows12 = filtered12.map(r => {
        const cajasIng = r.caja_ing ? Math.round(r.caja_ing).toString() : '0';
        const cajasSal = r.caja_sal ? Math.round(r.caja_sal).toString() : '0';
        const saldo = r.saldo ? Math.round(r.saldo).toString() : '0';
        return [r.fecha || '—', r.plla || '—', cajasIng, cajasSal, saldo, r.lotes || ''];
      });"""

content = content.replace(broken_rows12, fixed_rows12)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
