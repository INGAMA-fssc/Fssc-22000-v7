import json

def verify_cc05_integrity():
    with open('backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    for lot_name, lot_data in data.items():
        cc05 = lot_data.get('RC.CC.05')
        if not cc05 or 'controles' not in cc05:
            continue
            
        controles = cc05['controles']
        muestras_dict = controles.get('muestras_detalle', {})
        if isinstance(muestras_dict, dict):
            muestras = muestras_dict.get('valor', [])
        else:
            muestras = muestras_dict
        if not muestras:
            continue
            
        print(f"\n--- LOTE: {lot_name} ---")
        print(f"Total Muestras: {len(muestras)}")
        
        # Group raw muestras by date and tipo
        raw_grouped = {}
        for m in muestras:
            t = str(m.get('tipo', '')).strip().upper()
            d = m.get('fecha', '').strip()
            if t not in raw_grouped:
                raw_grouped[t] = {}
            if d not in raw_grouped[t]:
                raw_grouped[t][d] = []
            raw_grouped[t][d].append(m)
            
        for t in raw_grouped.keys():
            if not t: continue
            print(f"  Tipo encontrado en muestras: {t} (en {len(raw_grouped[t])} fechas distintas)")
            
            # Check precalculated
            key_danadas = f"% Danadas_{t}"
            if key_danadas in controles:
                labels = controles[key_danadas].get('labels', [])
                hist = controles[key_danadas].get('hist', [])
                print(f"    - Precalculado {key_danadas}: {len(hist)} valores, {len(labels)} labels")
                
                # Check if labels match dates
                dates_in_raw = list(raw_grouped[t].keys())
                dates_in_labels = [lbl.split(' ')[0] for lbl in labels]
                
                missing_in_labels = [d for d in dates_in_raw if d not in dates_in_labels]
                if missing_in_labels:
                    print(f"    [WARNING] Faltan estas fechas en los labels: {missing_in_labels}")
                else:
                    print(f"    [OK] Todas las fechas de {t} estan en los labels.")
            else:
                print(f"    [ERROR] No se genero precalculado para {t}!")

if __name__ == '__main__':
    verify_cc05_integrity()
