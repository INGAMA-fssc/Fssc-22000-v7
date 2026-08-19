import urllib.request
import csv
from io import StringIO
import re

url = 'https://docs.google.com/spreadsheets/d/17lPUooYA6L2-QUCLXqgF9r0L9N04M5MQZOXOIIQobb0/gviz/tq?tqx=out:csv&sheet=OFERTA'
response = urllib.request.urlopen(url)
reader = csv.reader(StringIO(response.read().decode('utf-8')))

records = []
for i, row in enumerate(reader):
    if len(row) < 5: continue
    
    factura = row[1].strip()
    cliente = row[2].strip()
    contrato = row[3].strip()
    
    # Valid rows usually have a factura that starts with F- or CC or just have a cliente
    if not cliente and not factura:
        continue
        
    if "saldos 2024" in cliente.lower() or "ingresos almacenes" in cliente.lower():
        continue
        
    if cliente == 'Transportista /CLIENTE':
        continue
        
    # Search for Lote in columns starting from index 4 to the end
    lotes = []
    for cell in row[4:]:
        text = cell.strip()
        if text.startswith('IA-') or 'Conv' in text or 'Org' in text or 'FT' in text:
            lotes.append(text)
            
    if lotes or factura or cliente:
        records.append({
            'factura': factura,
            'cliente': cliente,
            'contrato': contrato,
            'lotes_encontrados': lotes
        })

for r in records:
    print(r)
