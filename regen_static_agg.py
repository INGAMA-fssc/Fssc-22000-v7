"""
regen_static_agg.py
Lee los datos generados de PPRo (Calidad RC.CC) y Producción (RC.PD) e inyecta los agregados en HTML.
"""
import json
import os

# Rutas principales en Español
PATH_CALIDAD_RC_CC = os.path.join("PPRo", "datos_generados_calidad_rc_cc.json")
if not os.path.exists(PATH_CALIDAD_RC_CC):
    PATH_CALIDAD_RC_CC = os.path.join("PPRo", "aggregates_by_tab_generated.json")

PATH_METADATOS_CALIDAD = os.path.join("PPRo", "metadatos_planta_calidad.json")
if not os.path.exists(PATH_METADATOS_CALIDAD):
    PATH_METADATOS_CALIDAD = os.path.join("PPRo", "dashboard_meta_generated.json")

PATH_TRAZABILIDAD_LOTES = os.path.join("Produccion", "datos_generados_trazabilidad_lotes.json")
if not os.path.exists(PATH_TRAZABILIDAD_LOTES):
    PATH_TRAZABILIDAD_LOTES = os.path.join("Produccion", "trazabilidad_lote_generated.json")

def ejecutar_inyeccion_estatica():
    print(f"[REGEN_STATIC] Leyendo Calidad (RC.CC) desde: {PATH_CALIDAD_RC_CC}")
    aggs_data = {}
    if os.path.exists(PATH_CALIDAD_RC_CC):
        with open(PATH_CALIDAD_RC_CC, "r", encoding="utf-8") as f:
            aggs_data = json.load(f)

    print(f"[REGEN_STATIC] Leyendo Trazabilidad Lotes desde: {PATH_TRAZABILIDAD_LOTES}")
    traz_data = {}
    if os.path.exists(PATH_TRAZABILIDAD_LOTES):
        with open(PATH_TRAZABILIDAD_LOTES, "r", encoding="utf-8") as f:
            traz_data = json.load(f)

    for html_path in ["index.html", "INGAMA_Dashboar Oficial.html"]:
        if not os.path.exists(html_path):
            continue
        print(f"[REGEN_STATIC] Procesando HTML: {html_path}")
        with open(html_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        # Inyectar AGGREGATES_BY_TAB_GENERATED
        if "window.AGGREGATES_BY_TAB_GENERATED" in html_content:
            new_js = f"window.AGGREGATES_BY_TAB_GENERATED = {json.dumps(aggs_data, ensure_ascii=False, indent=2)};"
            import re
            html_content = re.sub(
                r"window\.AGGREGATES_BY_TAB_GENERATED\s*=\s*\{.*?\};",
                new_js,
                html_content,
                flags=re.DOTALL
            )
            print(f"  [OK] window.AGGREGATES_BY_TAB_GENERATED actualizado en {html_path}")

        # Inyectar TRAZABILIDAD_DATA_BY_LOTE
        if "window.TRAZABILIDAD_DATA_BY_LOTE" in html_content:
            new_traz_js = f"window.TRAZABILIDAD_DATA_BY_LOTE = {json.dumps(traz_data, ensure_ascii=False, indent=2)};"
            import re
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
