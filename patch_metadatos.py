import json

comercializacion_data = {
    "RG 01-CV": {"factura": "Febrero", "cliente": "PO CAR25-2071", "contrato": "F-88"},
    "RG 02-CV": {"factura": "Febrero", "cliente": "251.105.488", "contrato": "F-89"},
    "BSI 01-26": {"factura": "Marzo", "cliente": "P51159", "contrato": "F-90"},
    "RG 03-CV": {"factura": "Marzo", "cliente": "P51311", "contrato": "F-91"},
    "DA 02-CV": {"factura": "Abril", "cliente": "P51312", "contrato": "F-94"},
    "RE 01-CV": {"factura": "Abril", "cliente": "P51313", "contrato": "F-95"},
    "BSI 02-26": {"factura": "Abril", "cliente": "P050703", "contrato": "F-92"},
    "BSI 03-26": {"factura": "Abril", "cliente": "P51317", "contrato": "F-93"},
    "RG 05-CV": {"factura": "JULIO", "cliente": "POPC040343 /40390)", "contrato": "F-106"},
    "DA 03-CV": {"factura": "Mayo", "cliente": "P51314", "contrato": "F-96"},
    "DA 04-CV": {"factura": "Mayo", "cliente": "P51315", "contrato": "F-97"},
    "DA 05-CV": {"factura": "JULIO", "cliente": "POPC040343 /40390)", "contrato": "F-106"}
}

path_json = 'backend/src/core/memoria_calculos/metadatos_lotes_produccion.json'
path_js = 'backend/src/core/memoria_calculos/metadatos_lotes_produccion.js'

with open(path_json, 'r', encoding='utf-8') as f:
    data = json.load(f)

for prov, com_data in comercializacion_data.items():
    if prov in data:
        data[prov]['comercializacion'] = com_data

json_str = json.dumps(data, ensure_ascii=False, indent=2)

with open(path_json, 'w', encoding='utf-8') as f:
    f.write(json_str)

with open(path_js, 'w', encoding='utf-8') as f:
    f.write("window.METADATOS_LOTES_PRODUCCION = " + json_str + ";")

print("Patched!")
