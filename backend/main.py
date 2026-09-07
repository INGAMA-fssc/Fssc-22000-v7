"""
backend/main.py
Punto de entrada principal FastAPI para Render.com.
Sirve el dashboard y expone endpoints para datos vivos de Google Sheets.
"""
import os
import json
import threading
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

# ── Rutas base ────────────────────────────────────────────────
ROOT = Path(__file__).parent
MEMORIA = ROOT / "src" / "core" / "memoria_calculos"
DASHBOARD_HTML = ROOT.parent / "index.html"

app = FastAPI(
    title="INGAMA FSSC 22000 — API Backend",
    version="3.0.0",
    description="Datos vivos desde Google Sheets para el Sistema INGAMA"
)

# ── CORS ──────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Helpers ───────────────────────────────────────────────────
def _load_json(path: Path) -> dict:
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def _run_extractor(module_path: str, func_name: str = "build_all", write_func: str = "write_files"):
    """Corre un extractor de Google Sheets y guarda los resultados."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("extractor", module_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        print(f"[SYNC] Ejecutando {module_path}...")
        data = getattr(mod, func_name)()
        if hasattr(mod, write_func):
            getattr(mod, write_func)(data)
            print(f"[OK] {module_path} completado.")
        return data
    except Exception as e:
        print(f"[ERROR] {module_path}: {e}")
        return None

def _auto_sync():
    """Sincroniza todos los módulos desde Google Sheets al arrancar."""
    integrations = ROOT / "src" / "integrations"
    extractors = [
        str(integrations / "extractor_registros_produccion_rc_pd.py"),
        str(integrations / "extractor_registros_calidad_rc_cc.py"),
        str(integrations / "extractor_trazabilidad_lotes_rc_tr.py"),
    ]
    for ext in extractors:
        if os.path.exists(ext):
            _run_extractor(ext)
        else:
            print(f"[WARN] No encontrado: {ext}")
    print("[OK] Auto-sync inicial completado.")


@app.on_event("startup")
def on_startup():
    print("=" * 55)
    print("  INGAMA API v3.0 — Iniciando sincronización (retrasada)...")
    print("=" * 55)
    
    def delayed_sync():
        import time
        time.sleep(15)  # Dar tiempo a Uvicorn para abrir el puerto en Render
        _auto_sync()
        
    t = threading.Thread(target=delayed_sync, daemon=True)
    t.start()


# ── Endpoints ─────────────────────────────────────────────────

@app.get("/api/status")
def get_status():
    """Estado del sistema y fecha de última actualización."""
    files = {
        "produccion": MEMORIA / "datos_generados_produccion_rc_pd.json",
        "calidad": MEMORIA / "datos_generados_calidad_rc_cc.json",
        "trazabilidad": MEMORIA / "datos_generados_trazabilidad_lotes.json",
    }
    status = {}
    for name, path in files.items():
        import datetime
        if path.exists():
            mtime = datetime.datetime.fromtimestamp(path.stat().st_mtime)
            status[name] = {
                "disponible": True,
                "ultima_sync": mtime.isoformat(),
                "tamano_bytes": path.stat().st_size,
            }
        else:
            status[name] = {"disponible": False}
    return {"status": "ok", "datos": status}


@app.get("/api/data/produccion")
def get_produccion():
    """Datos de Producción RC.PD — generados desde Google Sheets."""
    data = _load_json(MEMORIA / "datos_generados_produccion_rc_pd.json")
    if not data:
        raise HTTPException(status_code=503, detail="Datos de producción no disponibles aún. Sincronización en progreso.")
    return JSONResponse(content=data)


@app.get("/api/data/calidad")
def get_calidad():
    """Datos de Calidad RC.CC — generados desde Google Sheets."""
    data = _load_json(MEMORIA / "datos_generados_calidad_rc_cc.json")
    if not data:
        raise HTTPException(status_code=503, detail="Datos de calidad no disponibles aún.")
    return JSONResponse(content={"aggregates": data})


@app.get("/api/data/trazabilidad")
def get_trazabilidad():
    """Datos de Trazabilidad RC.TR — generados desde Google Sheets."""
    data = _load_json(MEMORIA / "datos_generados_trazabilidad_lotes.json")
    if not data:
        raise HTTPException(status_code=503, detail="Datos de trazabilidad no disponibles aún.")
    return JSONResponse(content=data)


@app.get("/api/data/balance")
def get_balance():
    """Datos de Balance de Flujo Zafra RC.PD.01 — generados desde Google Sheets."""
    data = _load_json(MEMORIA / "datos_balance_flujo_zafra.json")
    if not data:
        raise HTTPException(status_code=503, detail="Datos de balance no disponibles aún.")
    return JSONResponse(content=data)


@app.get("/api/data/lote_info")
def get_lote_info():
    """Metadatos de lotes y comercialización."""
    data = _load_json(MEMORIA / "metadatos_lotes_produccion.json")
    if not data:
        raise HTTPException(status_code=503, detail="Datos de lote info no disponibles aún.")
    return JSONResponse(content=data)


@app.post("/api/sync/produccion")
def sync_produccion():
    """Fuerza resincronización de datos de Producción desde Google Sheets."""
    integrations = ROOT / "src" / "integrations"
    ext = str(integrations / "extractor_registros_produccion_rc_pd.py")
    t = threading.Thread(target=_run_extractor, args=(ext,), daemon=True)
    t.start()
    return {"message": "Sincronización de Producción iniciada en segundo plano."}


@app.post("/api/sync/calidad")
def sync_calidad():
    """Fuerza resincronización de datos de Calidad desde Google Sheets."""
    integrations = ROOT / "src" / "integrations"
    ext = str(integrations / "extractor_registros_calidad_rc_cc.py")
    t = threading.Thread(target=_run_extractor, args=(ext,), daemon=True)
    t.start()
    return {"message": "Sincronización de Calidad iniciada en segundo plano."}


@app.post("/api/sync/all")
def sync_all():
    """Fuerza resincronización de TODOS los módulos desde Google Sheets."""
    t = threading.Thread(target=_auto_sync, daemon=True)
    t.start()
    return {"message": "Sincronización completa iniciada en segundo plano."}


# ── Servir Dashboard HTML ─────────────────────────────────────
@app.get("/")
def serve_dashboard():
    if DASHBOARD_HTML.exists():
        return FileResponse(
            str(DASHBOARD_HTML),
            headers={
                "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
                "Pragma": "no-cache",
                "Expires": "0",
            }
        )
    raise HTTPException(status_code=404, detail="Dashboard HTML no encontrado.")


# Servir archivos estáticos (JS, JSON generados)
if MEMORIA.exists():
    app.mount("/static/data", StaticFiles(directory=str(MEMORIA)), name="data")
    app.mount("/backend/src/core/memoria_calculos", StaticFiles(directory=str(MEMORIA)), name="memoria_calculos_compat")
