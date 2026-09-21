import json

def analyze():
    with open('backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    print("# Análisis Profundo de RC.CC.06 (Filtrado por Tipo)\n")

    for lot_name, modules in data.items():
        if "RC.CC.06" not in modules:
            continue
        rc06 = modules["RC.CC.06"].get("controles", {})
        if not rc06:
            continue
            
        types = [k for k in rc06.keys() if k.startswith("trazabilidad_360_")]
        if not types:
            continue
            
        print(f"## Lote: {lot_name}")
        print("| Tipo | Fechas Encontradas | Total Bolsas Procesadas | Cajas Reembazadas (Promedio) |")
        print("|---|---|---|---|")
        for t_key in types:
            tipo = t_key.replace("trazabilidad_360_", "")
            
            # trazabilidad
            traz_items = rc06[t_key].get("valor", [])
            total_cajas = sum(x["total_cajas"] for x in traz_items)
            num_fechas = len(traz_items)
            
            # promedio
            prom_key = f"Cajas Reembazadas (Promedio)_{tipo}"
            prom_val = "N/A"
            if prom_key in rc06:
                prom_val = rc06[prom_key].get("valor", "N/A")
                
            print(f"| {tipo} | {num_fechas} | {total_cajas} | {prom_val} |")
        print("\n")

if __name__ == '__main__':
    analyze()
