import openpyxl
import re

print("Abriendo scratch/master.xlsx...")
wb = openpyxl.load_workbook("scratch/master.xlsx", data_only=False)

report_sheets = [s for s in wb.sheetnames if "RC.TR" in s]
print("Hojas de informe encontradas:", report_sheets)

# Escanear formulas en busca de referencias a hojas
sheet_ref_pattern = re.compile(r"['\"]?([a-zA-Z0-9_,\.\s]+)['\"]?!")

for sname in report_sheets:
    ws = wb[sname]
    print(f"\n--- Referencias en {sname} ---")
    refs = set()
    formulas_count = 0
    for row in ws.iter_rows(values_only=False):
        for cell in row:
            if cell.value and isinstance(cell.value, str) and cell.value.startswith("="):
                formulas_count += 1
                # Encontrar referencias a otras hojas
                matches = sheet_ref_pattern.findall(cell.value)
                for m in matches:
                    refs.add(m.strip())
                # Imprimir algunas formulas de ejemplo
                if formulas_count <= 5:
                    print(f"  Celda {cell.coordinate}: {cell.value}")
    
    print(f"Total formulas: {formulas_count}")
    print("Hojas referenciadas en las formulas:", sorted(list(refs)))
