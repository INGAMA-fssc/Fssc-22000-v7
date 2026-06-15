import json

try:
    with open("C:/ANTIGRAVITY/INGAMA/Produccion/lote_info_pd02.json", "r", encoding="utf-8") as f:
        data = json.load(f)
except Exception as e:
    print("Error loading JSON:", e)
    exit(1)

print("Verifying lote_info_pd02.json:")
for lot, info in data.items():
    if lot.startswith("_"):
        continue
    cajas_recep = info.get("cajas_recepcion")
    exp = info.get("exportado")
    print(f"Lot: {lot:12s} | Recepcion MP Kilos: {info.get('recepcion_mp')} | Cjas Recepcion: {cajas_recep} | Exportado: '{exp}'")
