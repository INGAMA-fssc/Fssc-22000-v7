import sys, pathlib, json
sys.path.append(str(pathlib.Path('backend/src/integrations').absolute()))
import extractor_registros_produccion_rc_pd as ext
import time

def main():
    print("Iniciando actualizacion dinamica de RC.TR.04 para todos los lotes...")
    sheet_id = ext.PRODUCTION_SHEETS['RC.PD.12']
    tabs = ext.get_tabs(sheet_id)
    tabs_by_name = {t['name'].strip().upper(): t for t in tabs}

    json_path = pathlib.Path('backend/src/core/memoria_calculos/datos_generados_trazabilidad_lotes.json')
    js_path = pathlib.Path('backend/src/core/memoria_calculos/datos_generados_trazabilidad_lotes.js')
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    for lot_key, lot_data in data.items():
        prov = lot_data.get('lote_proveedor', '').strip().upper()
        if not prov:
            continue
            
        print(f"Buscando lote {prov} en RC.PD.12...")
        tab = tabs_by_name.get(prov)
        if not tab:
            print(f"  -> No se encontro pestaña para {prov}")
            continue
            
        try:
            rows = ext.get_sheet_rows_csv(sheet_id, tab['gid'])
            time.sleep(1) # delay to avoid 429 Too Many Requests
            
            medium = 0
            midget = 0
            tinny = 0
            chipp = 0
            bab = 0
            bn = 0
            be = 0
            
            # Buscar desde abajo el ultimo registro con valores en la columna "Ing."
            found = False
            for r in reversed(rows):
                if len(r) > 23:
                    v_med = ext.parse_number(r[3])
                    v_mid = ext.parse_number(r[6])
                    
                    # Si Medium y Midget tienen valores validos en la columna "Ing."
                    if v_med is not None and v_mid is not None and (v_med > 0 or v_mid > 0):
                        medium = v_med or 0
                        midget = v_mid or 0
                        tinny = ext.parse_number(r[9]) or 0
                        chipp = ext.parse_number(r[12]) or 0
                        bab = ext.parse_number(r[15]) or 0
                        bn = ext.parse_number(r[18]) or 0
                        be = ext.parse_number(r[21]) or 0
                        found = True
                        break
            
            total_cajas = medium + midget + tinny + chipp + bab + bn + be
            print(f"  -> {prov} = {total_cajas} cajas (MED:{medium} MID:{midget} TINNY:{tinny})")
            
            # Update data
            if 'rc_tr_04' not in lot_data:
                lot_data['rc_tr_04'] = {}
                
            lot_data['rc_tr_04']['custodia_cliente_cajas'] = int(total_cajas)
            lot_data['rc_tr_04']['desglose_calidades'] = {
                "medium": medium,
                "midget": midget,
                "tinny": tinny,
                "chipped": chipp,
                "broken_ab": bab,
                "broken_n": bn,
                "broken_e": be
            }
            if 'materiales_embalaje' not in lot_data['rc_tr_04']:
                lot_data['rc_tr_04']['materiales_embalaje'] = {}
            lot_data['rc_tr_04']['materiales_embalaje']['bolsas_usadas'] = int(total_cajas)
            lot_data['rc_tr_04']['materiales_embalaje']['cartones_usados'] = int(total_cajas)
            
        except Exception as e:
            print(f"  -> Error procesando {prov}: {str(e)}")

    # Save
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        
    js_content = "window.TRAZABILIDAD_DATA = " + json.dumps(data, ensure_ascii=False, indent=2) + ";"
    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js_content)
        
    print("¡Proceso completado exitosamente!")

if __name__ == '__main__':
    main()
