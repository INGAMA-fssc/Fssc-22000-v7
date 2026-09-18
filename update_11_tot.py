import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    c = f.read()

pattern11_tot = r"""      let totalCajas = 0, totalKilos = 0;
      pd11\.tabla_rows\.forEach\(r => \{ 
        totalCajas \+= \(r\._cajas_raw \|\| 0\); 
        totalKilos \+= \(r\._kilos_raw \|\| 0\); 
      \}\);"""

new11_tot = """      let totalCajas = 0, totalKilos = 0;
      filtered11.forEach(r => { 
        let ratio = 1;
        if (isMedium || isMidget) {
          ratio = isMedium ? (pllaRatios[r.plla]?.medium || 0) : (pllaRatios[r.plla]?.midget || 0);
        }
        totalCajas += (r._cajas_raw || 0) * ratio; 
        totalKilos += (r._kilos_raw || 0) * ratio; 
      });"""

c = re.sub(pattern11_tot, new11_tot, c, flags=re.MULTILINE)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(c)
