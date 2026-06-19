import re
import openpyxl
import sys

sys.stdout.reconfigure(encoding='utf-8')

xlsx_path = "scratch/trazabilidad_completada.xlsx"
wb = openpyxl.load_workbook(xlsx_path, data_only=False)

tr_sheets = [s for s in wb.sheetnames if "RC.TR" in s]

for sheet_name in tr_sheets:
    sh = wb[sheet_name]
    print(f"\n=== Hoja: {sheet_name} ===")
    
    # Obtener todas las celdas con fórmulas y buscar referencias a otras hojas
    refs = []
    for r in range(1, sh.max_row + 1):
        for c in range(1, sh.max_column + 1):
            cell = sh.cell(row=r, column=c)
            val = str(cell.value or "")
            if val.startswith("="):
                # Encontrar referencias a nombres de hojas, ej: 'RC.PD.02.'!A46 o RC.CC.01!K44
                # Buscamos patrones de nombres de hojas con o sin comillas simples
                matches = re.findall(r"'?([A-Za-z0-9,\s\._]+)'?!\w+", val)
                if matches:
                    cell_coord = f"{openpyxl.utils.get_column_letter(c)}{r}"
                    refs.append((cell_coord, val, matches))
                    
    print(f"Total de fórmulas encontradas: {len(refs)}")
    # Agrupar por hojas referenciadas
    from collections import Counter
    all_referred = []
    for coord, val, matches in refs:
        all_referred.extend(matches)
    counter = Counter(all_referred)
    print("Hojas referenciadas y cantidad de veces:")
    for ref_sheet, count in counter.most_common():
        print(f"  - '{ref_sheet}': {count} veces")
        
    print("Muestra de fórmulas importantes:")
    # Mostrar algunas de cada hoja referenciada para verificar ortografía
    shown_sheets = set()
    for coord, val, matches in refs:
        first_ref = matches[0]
        if first_ref not in shown_sheets:
            shown_sheets.add(first_ref)
            print(f"  Celda {coord} (Ref a '{first_ref}'): {val}")
