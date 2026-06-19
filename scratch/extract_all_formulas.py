import openpyxl
import json
import re

print("Cargando scratch/master.xlsx...")
wb = openpyxl.load_workbook("scratch/master.xlsx", data_only=False)

report_sheets = [s for s in wb.sheetnames if "RC.TR" in s]
print("Hojas de informe a procesar:", report_sheets)

all_formulas = {}

for sname in report_sheets:
    ws = wb[sname]
    sheet_formulas = []
    
    # Recorrer todas las celdas de la hoja
    for row in ws.iter_rows(values_only=False):
        for cell in row:
            val = cell.value
            if val and isinstance(val, str) and val.startswith("="):
                # Limpiar la fórmula de comas o trailing dots raros para que use los nombres limpios
                cleaned_formula = val
                replacements = [
                    (r"'RC\.PD\.01\.'", "'RC.PD.01'"),
                    (r"RC\.PD\.01\.", "RC.PD.01"),
                    (r"'RC\.PD\.02\.'", "'RC.PD.02'"),
                    (r"RC\.PD\.02\.", "RC.PD.02"),
                    (r"'RC,PD,\.03\.'", "'RC.PD.03'"),
                    (r"'RC\.PD\.04\.'", "'RC.PD.04'"),
                    (r"RC\.PD\.04\.", "RC.PD.04"),
                    (r"'RC\.PD\.06\.'", "'RC.PD.06'"),
                    (r"RC\.PD\.06\.", "RC.PD.06"),
                    (r"'RC\.PC\. 13'", "'RC.PD.13'"),
                    (r"'RC\.CC\. 1\.1'", "'RC.CC.1.1'"),
                    (r"'RC\.CC\. 05'", "'RC.CC.05'"),
                    (r"'RC\. CC\.09'", "'RC.CC.09'"),
                    (r"'RC\.CC\. 11'", "'RC.CC.11'"),
                    (r"'RC\.CC\. 13'", "'RC.CC.13'"),
                    (r"'RC\.CC\. 14'", "'RC.CC.14'")
                ]
                for pattern, repl in replacements:
                    cleaned_formula = re.sub(pattern, repl, cleaned_formula)
                
                sheet_formulas.append({
                    "cell": cell.coordinate,
                    "formula": cleaned_formula
                })
                
    all_formulas[sname] = sheet_formulas
    print(f"OK - {sname}: Extraidas {len(sheet_formulas)} formulas.")

# Guardar en archivo JSON
with open("scratch/report_formulas.json", "w", encoding="utf-8") as f:
    json.dump(all_formulas, f, ensure_ascii=False, indent=2)

print("Formulas guardadas en scratch/report_formulas.json")
