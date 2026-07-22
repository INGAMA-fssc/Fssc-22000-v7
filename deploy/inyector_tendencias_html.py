"""
deploy/inyector_tendencias_html.py
Inyector seguro de datos estáticos en HTML.
Inyecta:
  - window.AGGREGATES_BY_TAB_GENERATED (Calidad)
  - window.PRODUCCION_AGGREGATES_GENERATED (Producción RC.PD) con delimitador estricto
  - window.TRAZABILIDAD_DATA_BY_LOTE (Trazabilidad)
"""
import json
import os
import re

PATH_CALIDAD_RC_CC = os.path.join("backend", "src", "core", "memoria_calculos", "datos_generados_calidad_rc_cc.json")
PATH_PRODUCCION_RC_PD = os.path.join("backend", "src", "core", "memoria_calculos", "datos_generados_produccion_rc_pd.json")
PATH_TRAZABILIDAD_LOTES = os.path.join("backend", "src", "core", "memoria_calculos", "datos_generados_trazabilidad_lotes.json")

def ejecutar_inyeccion_estatica():
    print(f"[REGEN_STATIC] Leyendo Calidad desde: {PATH_CALIDAD_RC_CC}")
    aggs_data = {}
    if os.path.exists(PATH_CALIDAD_RC_CC):
        with open(PATH_CALIDAD_RC_CC, "r", encoding="utf-8") as f:
            aggs_data = json.load(f)

    print(f"[REGEN_STATIC] Leyendo Producción desde: {PATH_PRODUCCION_RC_PD}")
    prod_data = {}
    if os.path.exists(PATH_PRODUCCION_RC_PD):
        with open(PATH_PRODUCCION_RC_PD, "r", encoding="utf-8") as f:
            prod_data = json.load(f)

    print(f"[REGEN_STATIC] Leyendo Trazabilidad desde: {PATH_TRAZABILIDAD_LOTES}")
    traz_data = {}
    if os.path.exists(PATH_TRAZABILIDAD_LOTES):
        with open(PATH_TRAZABILIDAD_LOTES, "r", encoding="utf-8") as f:
            traz_data = json.load(f)

    html_targets = [
        "index.html",
        "INGAMA_Dashboar Oficial.html"
    ]

    for html_path in html_targets:
        if not os.path.exists(html_path):
            continue
        print(f"[REGEN_STATIC] Procesando HTML: {html_path}")
        with open(html_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        # 1. Inyectar / Actualizar window.AGGREGATES_BY_TAB_GENERATED
        if "window.AGGREGATES_BY_TAB_GENERATED" in html_content:
            new_js = f"window.AGGREGATES_BY_TAB_GENERATED = {json.dumps(aggs_data, ensure_ascii=False, indent=2)};"
            html_content = re.sub(
                r"window\.AGGREGATES_BY_TAB_GENERATED\s*=\s*\{.*?\};",
                new_js,
                html_content,
                flags=re.DOTALL
            )
            print(f"  [OK] window.AGGREGATES_BY_TAB_GENERATED actualizado en {html_path}")

        # 2. Inyectar / Actualizar window.PRODUCCION_AGGREGATES_GENERATED (usando delimitador estricto)
        new_prod_js = f"window.PRODUCCION_AGGREGATES_GENERATED = /* PRODUCCION_AGGREGATES_BEGIN */ {json.dumps(prod_data, ensure_ascii=False, indent=2)} /* PRODUCCION_AGGREGATES_END */;"
        if "/* PRODUCCION_AGGREGATES_BEGIN */" in html_content:
            html_content = re.sub(
                r"window\.PRODUCCION_AGGREGATES_GENERATED\s*=\s*/\* PRODUCCION_AGGREGATES_BEGIN \*/.*?/\* PRODUCCION_AGGREGATES_END \*/;",
                new_prod_js,
                html_content,
                flags=re.DOTALL
            )
            print(f"  [OK] window.PRODUCCION_AGGREGATES_GENERATED actualizado en {html_path}")
        else:
            if "window.AGGREGATES_BY_TAB_GENERATED =" in html_content:
                html_content = html_content.replace(
                    "window.AGGREGATES_BY_TAB_GENERATED =",
                    new_prod_js + "\n\nwindow.AGGREGATES_BY_TAB_GENERATED =",
                    1
                )
                print(f"  [OK] window.PRODUCCION_AGGREGATES_GENERATED insertado con delimitador en {html_path}")
            else:
                print(f"  [WARN] No se encontró punto de inserción para PRODUCCION_AGGREGATES_GENERATED en {html_path}")

        # 3. Inyectar / Actualizar window.TRAZABILIDAD_DATA_BY_LOTE
        if "window.TRAZABILIDAD_DATA_BY_LOTE" in html_content:
            new_traz_js = f"window.TRAZABILIDAD_DATA_BY_LOTE = {json.dumps(traz_data, ensure_ascii=False, indent=2)};"
            html_content = re.sub(
                r"window\.TRAZABILIDAD_DATA_BY_LOTE\s*=\s*\{.*?\};",
                new_traz_js,
                html_content,
                flags=re.DOTALL
            )
            print(f"  [OK] window.TRAZABILIDAD_DATA_BY_LOTE actualizado en {html_path}")

        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)

if __name__ == "__main__":
    ejecutar_inyeccion_estatica()
