import json

with open("c:/ANTIGRAVITY/INGAMA/TRAZABILIDAD/rc_cc_data_clean.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Registros en rc_cc_data_clean.json:")
for k in data.keys():
    print(f"  - {k}")

if "RC.CC.02" in data:
    cc02 = data["RC.CC.02"]
    print("\n--- RC.CC.02 en JSON ---")
    print(f"Total registros: {cc02.get('total_registros')}")
    print("Columnas:", cc02.get("columnas"))
    print("Primeros 3 registros:")
    for r in cc02.get("registros", [])[:3]:
        print(r)
else:
    print("\nRC.CC.02 no se encuentra en el archivo de datos limpios.")
