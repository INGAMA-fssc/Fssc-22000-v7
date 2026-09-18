import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    c = f.read()

pattern11 = r"""      let totalCajas = 0;
      let totalKilos = 0;
      filtered11\.forEach\(r => \{
        totalCajas \+= \(r\._cajas_raw \|\| 0\);
        totalKilos \+= \(r\._kilos_raw \|\| 0\); 
      \}\);
      const tot11 = \[
        'TOTAL', '', '',
        totalCajas !== 0 \? Math\.round\(totalCajas\)\.toString\(\) : '-',
        totalKilos !== 0 \? totalKilos\.toLocaleString\('en-US', \{minimumFractionDigits: 2, maximumFractionDigits: 2\}\) \+ ' kg' : '-'
      \];"""

new11 = """      let totalCajas = 0;
      let totalKilos = 0;
      filtered11.forEach(r => {
        let ratio = 1;
        if (isMedium || isMidget) {
          ratio = isMedium ? (pllaRatios[r.plla]?.medium || 0) : (pllaRatios[r.plla]?.midget || 0);
        }
        totalCajas += (r._cajas_raw || 0) * ratio;
        totalKilos += (r._kilos_raw || 0) * ratio; 
      });
      const tot11 = [
        'TOTAL', '', '',
        totalCajas !== 0 ? Math.round(totalCajas).toString() : '-',
        totalKilos !== 0 ? totalKilos.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' kg' : '-'
      ];"""

c = re.sub(pattern11, new11, c, flags=re.MULTILINE)

# And check PD.12:
pattern12 = r"""      let tCajasIng = 0, tCajasSal = 0, tSaldo = 0;
      filtered12\.forEach\(r => \{
        tCajasIng \+= \(r\.caja_ing \|\| 0\);
        tCajasSal \+= \(r\.caja_sal \|\| 0\);
        tSaldo \+= \(r\.saldo \|\| 0\);
      \}\);
      const tot12 = \[
        'TOTAL', '',
        tCajasIng !== 0 \? Math\.round\(tCajasIng\)\.toString\(\) : '0',
        tCajasSal !== 0 \? Math\.round\(tCajasSal\)\.toString\(\) : '0',
        tSaldo !== 0 \? Math\.round\(tSaldo\)\.toString\(\) : '0',
        ''
      \];"""

new12 = """      let tCajasIng = 0, tCajasSal = 0, tSaldo = 0;
      filtered12.forEach(r => {
        let ratio = 1;
        if (isMedium || isMidget) {
          ratio = isMedium ? (pllaRatios[r.plla]?.medium || 0) : (pllaRatios[r.plla]?.midget || 0);
        }
        tCajasIng += (r.caja_ing || 0) * ratio;
        tCajasSal += (r.caja_sal || 0) * ratio;
        tSaldo += (r.saldo || 0) * ratio;
      });
      const tot12 = [
        'TOTAL', '',
        tCajasIng !== 0 ? Math.round(tCajasIng).toString() : '0',
        tCajasSal !== 0 ? Math.round(tCajasSal).toString() : '0',
        tSaldo !== 0 ? Math.round(tSaldo).toString() : '0',
        ''
      ];"""

c = re.sub(pattern12, new12, c, flags=re.MULTILINE)

# PD.12 rows12 mapping doesn't use getTipoKg because they are cajas, not Kilos.
# But if we apply ratio to totals, we must apply ratio to rows!
pattern12_rows = r"""      const rows12 = filtered12\.map\(r => \{
        const cajasIng = r\.caja_ing \? Math\.round\(r\.caja_ing\)\.toString\(\) : '0';
        const cajasSal = r\.caja_sal \? Math\.round\(r\.caja_sal\)\.toString\(\) : '0';
        const saldo = r\.saldo \? Math\.round\(r\.saldo\)\.toString\(\) : '0';
        return \[r\.fecha \|\| '—', r\.plla \|\| '—', cajasIng, cajasSal, saldo, r\.lotes \|\| ''\];
      \}\);"""

new12_rows = """      const rows12 = filtered12.map(r => {
        let ratio = 1;
        if (isMedium || isMidget) {
          ratio = isMedium ? (pllaRatios[r.plla]?.medium || 0) : (pllaRatios[r.plla]?.midget || 0);
        }
        const cajasIng = (r.caja_ing || 0) * ratio;
        const cajasSal = (r.caja_sal || 0) * ratio;
        const saldo = (r.saldo || 0) * ratio;
        return [r.fecha || '—', r.plla || '—', 
          cajasIng > 0 ? Math.round(cajasIng).toString() : '0', 
          cajasSal > 0 ? Math.round(cajasSal).toString() : '0', 
          saldo > 0 ? Math.round(saldo).toString() : '0', 
          r.lotes || ''];
      });"""

c = re.sub(pattern12_rows, new12_rows, c, flags=re.MULTILINE)

# Check if there is any other table that uses cajas (like PD.11)
pattern11_rows = r"""      const rows11 = filtered11\.map\(r => \{
        const cajasStr = \(r\._cajas_raw !== undefined && r\._cajas_raw !== null && r\._cajas_raw !== 0\) \? Math\.round\(r\._cajas_raw\)\.toString\(\) : '—';
        const kilosStr = \(r\._kilos_raw !== undefined && r\._kilos_raw !== null && r\._kilos_raw !== 0\) \? getTipoKg\(r, Number\(r\._kilos_raw\)\.toLocaleString\('en-US', \{minimumFractionDigits: 2, maximumFractionDigits: 2\}\) \+ ' kg', r\._kilos_raw\) \+ ' kg' : '—';
        const fechaFmt = formatTrazFecha\(r\.fecha\);
        return \[fechaFmt, r\.plla \|\| '—', \(r\.lote && r\.lote !== '—'\) \? r\.lote : '—', cajasStr, kilosStr\];
      \}\);"""

new11_rows = """      const rows11 = filtered11.map(r => {
        let ratio = 1;
        if (isMedium || isMidget) {
          ratio = isMedium ? (pllaRatios[r.plla]?.medium || 0) : (pllaRatios[r.plla]?.midget || 0);
        }
        const cajasStr = (r._cajas_raw !== undefined && r._cajas_raw !== null && r._cajas_raw !== 0) ? (Math.round((r._cajas_raw || 0) * ratio) > 0 ? Math.round((r._cajas_raw || 0) * ratio).toString() : '—') : '—';
        const kilosStr = (r._kilos_raw !== undefined && r._kilos_raw !== null && r._kilos_raw !== 0) ? getTipoKg(r, Number(r._kilos_raw).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' kg', r._kilos_raw) + ' kg' : '—';
        const fechaFmt = formatTrazFecha(r.fecha);
        return [fechaFmt, r.plla || '—', (r.lote && r.lote !== '—') ? r.lote : '—', cajasStr, kilosStr];
      });"""

c = re.sub(pattern11_rows, new11_rows, c, flags=re.MULTILINE)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(c)
