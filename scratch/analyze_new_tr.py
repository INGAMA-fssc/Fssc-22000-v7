import urllib.request
import re
import sys
import openpyxl
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

sheet_id = "1wuuJsYZuvBzWoozgNseSzcc44GlIRUqn"
url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=xlsx"
xlsx_path = Path("scratch/trazabilidad_completada.xlsx")

print("Descargando archivo completado como XLSX...")
try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as response:
        xlsx_path.write_bytes(response.read())
    print("¡Descarga completa!")
    
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    print("Hojas en el nuevo archivo:", wb.sheetnames)
    
    tr_sheets = [s for s in wb.sheetnames if "RC.TR" in s]
    print("\nAnalizando hojas de reportes (RC.TR) en el nuevo archivo:")
    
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
                    matches = re.findall(r"RC\.(?:PD|CC)\.\d+", val)
                    if matches:
                        cell_coord = f"{openpyxl.utils.get_column_letter(c)}{r}"
                        refs[cell_coord] = val
        
        if refs:
            print(f"Fórmulas que referencian a registros de planta ({len(refs)}):")
            for k, v in sorted(refs.items())[:50]: # Mostrar hasta 50
                print(f"  Celda {k} : {v}")
        else:
            print("No se encontraron fórmulas directas a RC.PD o RC.CC.")
            print("Muestra de primeras filas:")
            for r in range(1, min(sh.max_row + 1, 30)):
                row_vals = [str(sh.cell(row=r, column=col).value or "") for col in range(1, min(sh.max_column + 1, 8))]
                if any(row_vals):
                    print(f"  Fila {r}: {row_vals}")
                    
except Exception as e:
    import traceback
    print("Error:", e)
    traceback.print_exc()
