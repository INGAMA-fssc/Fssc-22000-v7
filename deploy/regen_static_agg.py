"""
deploy/regen_static_agg.py
Inyector de datos en HTML que lee desde backend/src/core/calculos/ e inyecta en los dashboards frontend.
"""
import json
import os
import re

PATH_CALIDAD_RC_CC = os.path.join("backend", "src", "core", "calculos", "datos_generados_calidad_rc_cc.json")
PATH_TRAZABILIDAD_LOTES = os.path.join("backend", "src", "core", "calculos", "datos_generados_trazabilidad_lotes.json")

def ejecutar_inyeccion_estatica():
    print(f"[REGEN_STATIC] Leyendo Calidad desde: {PATH_CALIDAD_RC_CC}")
    aggs_data = {}
    if os.path.exists(PATH_CALIDAD_RC_CC):
        with open(PATH_CALIDAD_RC_CC, "r", encoding="utf-8") as f:
            aggs_data = json.load(f)

    print(f"[REGEN_STATIC] Leyendo Trazabilidad desde: {PATH_TRAZABILIDAD_LOTES}")
    traz_data = {}
    if os.path.exists(PATH_TRAZABILIDAD_LOTES):
        with open(PATH_TRAZABILIDAD_LOTES, "r", encoding="utf-8") as f:
            traz_data = json.load(f)

    html_targets = [
        "index.html",
        "INGAMA_Dashboar Oficial.html",
        os.path.join("frontend", "index.html"),
        os.path.join("frontend", "INGAMA_Dashboar Oficial.html")
    ]

    for html_path in html_targets:
        if not os.path.exists(html_path):
            continue
        print(f"[REGEN_STATIC] Procesando HTML: {html_path}")
        with open(html_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        if "window.AGGREGATES_BY_TAB_GENERATED" in html_content:
            new_js = f"window.AGGREGATES_BY_TAB_GENERATED = {json.dumps(aggs_data, ensure_ascii=False, indent=2)};"
            html_content = re.sub(
                r"window\.AGGREGATES_BY_TAB_GENERATED\s*=\s*\{.*?\};",
                new_js,
                html_content,
                flags=re.DOTALL
            )
            print(f"  [OK] window.AGGREGATES_BY_TAB_GENERATED actualizado en {html_path}")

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
