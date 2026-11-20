# Lógica de Fechas en INGAMA

## Cálculo de Fechas de Trazabilidad (Regla de Días Hábiles)

Durante la implementación del sistema de trazabilidad en `index.html`, se estableció una regla de negocio específica para el cálculo de fechas proyectadas.

La regla exige sumar una cantidad determinada de **días hábiles** (saltando los días domingos, que no se consideran laborables) a una fecha inicial, para determinar la fecha final proyectada.

### Función: `addBusinessDays(startDateStr, daysToAdd)`

**Propósito:**
Tomar una fecha en formato string (ej: "29/01/26" o "2026-01-29"), añadirle una cantidad de días, pero **excluyendo los domingos**. 

**Ejemplo Práctico:**
Si la fecha inicial es **Jueves 29 de Enero de 2026** ("29/01/26") y sumamos **3 días hábiles**:
1. Viernes 30 de Enero (+1 día)
2. Sábado 31 de Enero (+1 día)
3. *Domingo 1 de Febrero (SE SALTA)*
4. Lunes 2 de Febrero (+1 día)

La fecha resultante es el **Lunes 2 de Febrero de 2026** ("02/02/26").

### Implementación en `index.html`

```javascript
// Añadir días saltándose los domingos
function addBusinessDays(startDateStr, daysToAdd) {
    if (!startDateStr || startDateStr === '-') return '-';
    let parts = startDateStr.split('/');
    if (parts.length !== 3) return startDateStr;
    
    // Asumiendo formato DD/MM/YY
    let year = parseInt(parts[2], 10);
    year += (year < 100) ? 2000 : 0; 
    let month = parseInt(parts[1], 10) - 1;
    let day = parseInt(parts[0], 10);

    let d = new Date(year, month, day);
    if (isNaN(d.getTime())) return startDateStr;

    let added = 0;
    while (added < daysToAdd) {
        d.setDate(d.getDate() + 1);
        // Si no es domingo (0), contamos el día
        if (d.getDay() !== 0) {
            added++;
        }
    }

    let outDay = d.getDate().toString().padStart(2, '0');
    let outMonth = (d.getMonth() + 1).toString().padStart(2, '0');
    let outYear = d.getFullYear().toString().slice(-2);
    
    return `${outDay}/${outMonth}/${outYear}`;
}
```

Esta lógica quedó testeada y confirmada en el reporte final para la sección `RC.TR.02`.
