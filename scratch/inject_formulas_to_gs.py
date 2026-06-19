import json
import re

print("Cargando scratch/report_formulas.json...")
with open("scratch/report_formulas.json", "r", encoding="utf-8") as f:
    formulas = json.load(f)

# Generar el bloque JavaScript
js_object_lines = []
js_object_lines.append("const REPORT_FORMULAS_DATA = {")

for sname, items in formulas.items():
    js_object_lines.append(f'  "{sname}": [')
    for item in items:
        cell = item["cell"]
        # Escapar comillas en la fórmula
        formula = item["formula"].replace('"', '\\"')
        js_object_lines.append(f'    {{ cell: "{cell}", formula: "{formula}" }},')
    js_object_lines.append("  ],")

js_object_lines.append("};")

js_object = "\n".join(js_object_lines)

# Leer RC_PD_Panel_Nuevo.gs
with open("TRAZABILIDAD/RC_PD_Panel_Nuevo.gs", "r", encoding="utf-8") as f:
    gs_code = f.read()

# Función restauradora optimizada
restorer_function = """
/**
 * Restaura por completo todas las fórmulas limpias de los 5 informes.
 * Utiliza setFormulas en lote por cada hoja para una velocidad máxima (5 llamadas API en total).
 */
function restaurarFormulasInformes() {
  const master = SpreadsheetApp.getActiveSpreadsheet();
  let totalRestored = 0;
  
  Object.keys(REPORT_FORMULAS_DATA).forEach(function(sName) {
    const sheet = master.getSheetByName(sName);
    if (!sheet) {
      Logger.log("Hoja de informe no encontrada para restauración: " + sName);
      return;
    }
    
    // Obtener el rango de datos y sus fórmulas actuales
    const range = sheet.getDataRange();
    const formulas2D = range.getFormulas();
    
    const items = REPORT_FORMULAS_DATA[sName];
    let sheetRestored = 0;
    
    items.forEach(function(item) {
      try {
        const cellRange = sheet.getRange(item.cell);
        const rIdx = cellRange.getRow() - 1;
        const cIdx = cellRange.getColumn() - 1;
        
        // Si el índice cae dentro de la matriz actual, sobreescribir la fórmula
        if (rIdx < formulas2D.length && cIdx < formulas2D[rIdx].length) {
          formulas2D[rIdx][cIdx] = item.formula;
          sheetRestored++;
          totalRestored++;
        }
      } catch(e) {
        Logger.log("Error al procesar celda " + item.cell + " en " + sName + ": " + e.message);
      }
    });
    
    if (sheetRestored > 0) {
      range.setFormulas(formulas2D);
      Logger.log("Restauradas " + sheetRestored + " fórmulas en " + sName);
    }
  });
  
  return { success: true, count: totalRestored };
}
"""

# Reemplazar corregirFormulasInformes() o inyectar al final
# Busquemos la función corregirFormulasInformes anterior para reemplazarla con la nueva lógica de restauración
start_pattern = r"function corregirFormulasInformes\(\) \{[\s\S]*?\n\}"

if re.search(start_pattern, gs_code):
    print("Reemplazando la función corregirFormulasInformes anterior con la nueva restauración en lote...")
    # Reemplazamos la función antigua y añadimos la base de datos de formulas al final
    new_code = re.sub(start_pattern, restorer_function + "\n\n" + js_object, gs_code)
else:
    print("Inyectando nueva función de restauración al final...")
    new_code = gs_code + "\n\n" + restorer_function + "\n\n" + js_object

with open("TRAZABILIDAD/RC_PD_Panel_Nuevo.gs", "w", encoding="utf-8") as f:
    f.write(new_code)

print("Inyección completada con éxito en TRAZABILIDAD/RC_PD_Panel_Nuevo.gs")
