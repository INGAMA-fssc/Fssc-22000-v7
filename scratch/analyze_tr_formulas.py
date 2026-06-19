import urllib.request
import re
import sys
import openpyxl
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

sheet_id = "1l3hsYsWK8SH1oPDk0hmjgTu5V3HoRTv6WpCAZriW4Xg"
url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=xlsx"
xlsx_path = Path("scratch/trazabilidad_2026.xlsx")

print("Descargando Sistema Trazabilidad 2026 como XLSX...")
try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as response:
        xlsx_path.write_bytes(response.read())
    print("¡Descarga completa!")
    
    # Abrir con openpyxl en modo de lectura con fórmulas
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    print("Hojas en el archivo:", wb.sheetnames)
    
    tr_sheets = [s for s in wb.sheetnames if "RC.TR" in s]
    print("\nAnalizando hojas de reportes (RC.TR):")
    
    for sheet_name in tr_sheets:
        sh = wb[sheet_name]
        print(f"\n======================================")
        print(f"Hoja: {sheet_name} ({sh.max_row} filas, {sh.max_column} columnas)")
        print(f"======================================")
        
        # Encontrar celdas con fórmulas que apunten a RC.PD o RC.CC
        refs = {}
        for r in range(1, min(sh.max_row + 1, 200)): # revisar primeras 200 filas
            for c in range(1, min(sh.max_column + 1, 26)): # A a Z
                cell = sh.cell(row=r, column=c)
                val = str(cell.value or "")
                if val.startswith("="):
                    # Guardar fórmula
                    # Ver si hace referencia a RC.PD o RC.CC
                    matches = re.findall(r"RC\.(?:PD|CC)\.\d+", val)
                    if matches:
                        cell_coord = f"{openpyxl.utils.get_column_letter(c)}{r}"
                        refs[cell_coord] = val
        
        if refs:
            print(f"Fórmulas que referencian a registros de planta ({len(refs)}):")
            for k, v in sorted(refs.items())[:50]: # Mostrar hasta 50
                print(f"  Celda {k} : {v}")
        else:
            print("No se encontraron fórmulas con referencias directas a RC.PD o RC.CC en las primeras 200 filas.")
            # Vamos a listar algunas celdas con texto o fórmulas generales
            print("Muestra de primeras celdas:")
            for r in range(1, min(sh.max_row + 1, 25)):
                row_vals = [str(sh.cell(row=r, column=col).value or "") for col in range(1, min(sh.max_column + 1, 8))]
                if any(row_vals):
                    print(f"  Fila {r}: {row_vals}")
                    
except Exception as e:
    import traceback
    print("Error:", e)
    traceback.print_exc()
