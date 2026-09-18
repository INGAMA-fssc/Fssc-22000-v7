import json

try:
    with open('backend/src/core/memoria_calculos/datos_balance_flujo_zafra.json', 'r', encoding='utf-8') as f:
        flujo = json.load(f)

    with open('backend/src/core/memoria_calculos/datos_generados_produccion_rc_pd.json', 'r', encoding='utf-8') as f:
        prod = json.load(f)

    with open('backend/src/core/memoria_calculos/metadatos_lotes_produccion.json', 'r', encoding='utf-8') as f:
        almacen = json.load(f)

    rcPd10 = prod.get('RC.PD.10', {}).get('byTab', {})
    almacen_map = almacen.get('_almacen_pt_el_alto', {})

    for row in flujo.get('filas', []):
        if row.get('_tipo') in ('TOTAL_GENERAL', 'TOTALES'): continue
        lote = row.get('lote_proveedor')
        
        ia = None
        if lote:
            if lote.startswith('M'):
                num = lote[1:].strip()
                ia = f'IA-{num}'
            elif lote.startswith('IA'):
                ia = lote
        
        if not ia: continue

        # Frontend mock logic
        rawVal = almacen_map.get(ia)
        if rawVal is None:
            ia_stripped = ia.replace(' ', '').replace('-', '')
            for k, v in almacen_map.items():
                if ia_stripped in k.replace(' ', '').replace('-', ''):
                    rawVal = v
                    break

        if rawVal is not None:
            ptCajasStr = '-'
            if lote in rcPd10:
                tab = rcPd10[lote].get('tabla_total', {})
                ptCajasStr = tab.get('cajas', '-')
            
            cajas_str = str(ptCajasStr) if ptCajasStr != '-' else '0'
            cajas_clean = cajas_str.replace(',', '').replace('.', '')
            try:
                numPtCajas = float(cajas_clean) if cajas_clean else 0
            except ValueError:
                numPtCajas = 0
                
            saldoVal = numPtCajas - rawVal
            print(f"Lote: {lote} | IA: {ia} | ptCajasStr: '{ptCajasStr}' -> numPtCajas: {numPtCajas} | rawVal (Cajas Vendidas): {rawVal} -> Saldo: {saldoVal}")
except Exception as e:
    print("Error:", e)
