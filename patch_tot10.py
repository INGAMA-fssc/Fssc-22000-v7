import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

old_tot10 = """        const tot10 = pd10.tabla_total ? [pd10.tabla_total.fecha,'',pd10.tabla_total.cajas,pd10.tabla_total.kilos,(isMedium||isMidget) ? getFilteredTotal(filtered10, rx => (isMedium ? (rx.medium_kg||0) : (rx.midget_kg||0))) : pd10.tabla_total.total_kg] : null;"""

new_tot10 = """        const tot10 = pd10.tabla_total ? (() => {
          let tCajas = pd10.tabla_total.cajas;
          let tKilos = pd10.tabla_total.total_kg;
          if (isMedium) {
            const sumC = filtered10.reduce((acc, r) => acc + (r.medium_cajas || 0), 0);
            const sumK = filtered10.reduce((acc, r) => acc + (r.medium_kg || 0), 0);
            if (sumC > 0) tCajas = sumC.toString();
            if (sumK > 0) tKilos = sumK.toLocaleString('en-US');
          } else if (isMidget) {
            const sumC = filtered10.reduce((acc, r) => acc + (r.midget_cajas || 0), 0);
            const sumK = filtered10.reduce((acc, r) => acc + (r.midget_kg || 0), 0);
            if (sumC > 0) tCajas = sumC.toString();
            if (sumK > 0) tKilos = sumK.toLocaleString('en-US');
          }
          return [pd10.tabla_total.fecha, '', tCajas, pd10.tabla_total.kilos, tKilos];
        })() : null;"""

content = content.replace(old_tot10, new_tot10)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Patch applied.")
