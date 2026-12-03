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
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session

# Importaciones del motor de registros y persistencia
from .src.core.database import init_db, get_db, RegistroPlanta
from .src.core.registro_service import (
    obtener_catalogo_maestro,
    obtener_esquema_por_codigo,
    guardar_registro_transaccional,
    obtener_trazabilidad_lote_completa
)
from .src.integrations.drive_sync_worker import sincronizar_registro_con_google_sheets

# ── Rutas base ────────────────────────────────────────────────
ROOT = Path(__file__).parent
MEMORIA = ROOT / "src" / "core" / "memoria_calculos"
DASHBOARD_HTML = ROOT.parent / "index.html"
MOBILE_APP_HTML = ROOT.parent / "app.html"
PRODUCCION_APP_HTML = ROOT.parent / "produccion.html"

# ── Cliente ligero Supabase REST (para Producción / Catálogo / Lotes) ──
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://wqyxlhiqicsfvbhecgwe.supabase.co").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY") or os.getenv("SUPABASE_ANON_KEY") or ""


def _supabase_headers(prefer: str | None = None) -> dict:
    if not SUPABASE_KEY:
        raise HTTPException(status_code=503, detail="SUPABASE_PUBLISHABLE_KEY no configurada en el servidor.")
    h = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
    }
    if prefer:
        h["Prefer"] = prefer
    return h


def _sb_get(table: str, params: dict | None = None):
    import requests as _req
    r = _req.get(f"{SUPABASE_URL}/rest/v1/{table}", headers=_supabase_headers(), params=params or {}, timeout=15)
    if r.status_code >= 400:
        raise HTTPException(status_code=r.status_code, detail=f"Supabase error ({table}): {r.text}")
    return r.json()


def _sb_post(table: str, payload: dict):
    import requests as _req
    r = _req.post(
        f"{SUPABASE_URL}/rest/v1/{table}",
        headers=_supabase_headers(prefer="return=representation"),
        json=payload,
        timeout=15,
    )
    if r.status_code >= 400:
        raise HTTPException(status_code=r.status_code, detail=f"Supabase insert error ({table}): {r.text}")
    return r.json()


def _sb_delete(table: str, params: dict):
    import requests as _req
    r = _req.delete(f"{SUPABASE_URL}/rest/v1/{table}", headers=_supabase_headers(), params=params, timeout=15)
    if r.status_code >= 400:
        raise HTTPException(status_code=r.status_code, detail=f"Supabase delete error ({table}): {r.text}")
    return {"deleted": True}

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
    print("  INGAMA API v3.0 — Inicializando Base de Datos...")
    print("=" * 55)
    try:
        init_db()
    except Exception as e:
        print(f"[WARN] Error inicializando DB: {e}")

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


# ═══════════════════════════════════════════════════════════════════
# ── MÓDULO DATA-DRIVEN: ENDPOINTS PARA APP MÓVIL Y REGISTROS ────────
# ═══════════════════════════════════════════════════════════════════

@app.get("/api/v1/schemas")
def get_schemas_catalogo():
    """Entrega el catálogo maestro de registros (PPRO, PCC, Calidad)."""
    return JSONResponse(content=obtener_catalogo_maestro())


@app.get("/api/v1/schemas/{codigo}")
def get_schema_detalle(codigo: str):
    """Entrega la especificación JSON de un registro específico (ej. RC.CC.07)."""
    schema = obtener_esquema_por_codigo(codigo)
    if not schema:
        raise HTTPException(status_code=404, detail=f"Esquema para {codigo} no encontrado.")
    return JSONResponse(content=schema)


@app.post("/api/v1/registros/ingesta")
def registrar_formulario_planta(
    background_tasks: BackgroundTasks,
    payload: dict = Body(...),
    db: Session = Depends(get_db)
):
    """
    Recibe los datos del formulario desde el celular o tablet,
    valida límites normativos FSSC 22000, guarda en PostgreSQL en 5ms,
    y encola el volcado hacia Google Sheets y Google Drive en segundo plano.
    """
    codigo = payload.get("codigo_registro")
    lote = payload.get("lote_codigo")
    if not codigo or not lote:
        raise HTTPException(status_code=400, detail="Los campos 'codigo_registro' y 'lote_codigo' son obligatorios.")

    try:
        nuevo_registro = guardar_registro_transaccional(db, payload)
        
        # Encolar volcado asíncrono hacia Google Sheets / Drive
        background_tasks.add_task(sincronizar_registro_con_google_sheets, nuevo_registro.id)

        return {
            "status": "success",
            "message": f"Registro {codigo} almacenado exitosamente.",
            "registro_id": nuevo_registro.id,
            "cumple_fssc": nuevo_registro.cumple_norma,
            "alertas": nuevo_registro.alertas_desvios or [],
            "estado_drive": nuevo_registro.estado_drive
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al guardar registro: {str(e)}")


@app.get("/api/v1/registros/trazabilidad/{lote_codigo}")
def get_trazabilidad_lote(lote_codigo: str, db: Session = Depends(get_db)):
    """Trazabilidad 360° en segundos: todos los registros de planta de un lote."""
    historial = obtener_trazabilidad_lote_completa(db, lote_codigo)
    return {
        "lote_codigo": lote_codigo,
        "total_registros": len(historial),
        "registros": historial
    }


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


# ═══════════════════════════════════════════════════════════════════
# ── MÓDULO PRODUCCIÓN (RC.PD) CONECTADO DIRECTO A SUPABASE ──────────
# ═══════════════════════════════════════════════════════════════════

@app.get("/api/v1/produccion/catalogo")
def api_prod_catalogo():
    """Devuelve todos los registros RC.PD del catálogo maestro en Supabase."""
    rows = _sb_get("catalogo_registros", {
        "modulo": "eq.PRODUCCION",
        "activo": "eq.true",
        "order": "orden_flujo.asc",
    })
    return {"total": len(rows), "registros": rows}


@app.get("/api/v1/produccion/lotes")
def api_prod_lotes():
    """Devuelve los lotes de producción activos desde Supabase."""
    rows = _sb_get("lotes_produccion", {"order": "lote_proveedor.asc"})
    return {"total": len(rows), "lotes": rows}


@app.post("/api/v1/produccion/lotes")
def api_prod_crear_lote(payload: dict = Body(...)):
    """Crea un nuevo lote de producción en Supabase."""
    lote_prov = (payload.get("lote_proveedor") or "").strip()
    if not lote_prov:
        raise HTTPException(status_code=400, detail="El campo 'lote_proveedor' es obligatorio.")
    row = {
        "lote_proveedor": lote_prov,
        "lote_trazabilidad": (payload.get("lote_trazabilidad") or "").strip() or None,
        "tipo_producto": payload.get("tipo_producto") or "CONVENCIONAL",
        "recepcion_mp_kg": payload.get("recepcion_mp_kg"),
    }
    created = _sb_post("lotes_produccion", row)
    return {"status": "success", "lote": created[0] if isinstance(created, list) and created else created}


@app.get("/api/v1/produccion/registros")
def api_prod_listar_registros(lote_id: str | None = None, codigo_registro: str | None = None):
    """Lista filas diarias de registros_produccion y calcula totales en vivo tipo Excel."""
    params = {"order": "fecha_registro.asc,created_at.asc", "limit": "500"}
    if lote_id:
        params["lote_id"] = f"eq.{lote_id}"
    if codigo_registro:
        params["codigo_registro"] = f"eq.{codigo_registro}"

    rows = _sb_get("registros_produccion", params)

    tot_in = 0.0
    tot_out = 0.0
    tot_merma = 0.0
    tot_cajas = 0
    payload_sums: dict[str, float] = {}

    for r in rows:
        if r.get("kilos_entrada") is not None:
            tot_in += float(r["kilos_entrada"])
        if r.get("kilos_salida") is not None:
            tot_out += float(r["kilos_salida"])
        if r.get("merma_kg") is not None:
            tot_merma += float(r["merma_kg"])
        if r.get("total_cajas") is not None:
            tot_cajas += int(r["total_cajas"])
        dp = r.get("datos_payload") or {}
        if isinstance(dp, dict):
            for k, v in dp.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    payload_sums[k] = round(payload_sums.get(k, 0.0) + float(v), 2)

    merma_pct_total = round((tot_merma / tot_in) * 100, 2) if tot_in > 0 else 0.0
    return {
        "total_filas": len(rows),
        "registros": rows,
        "totales": {
            "kilos_entrada": round(tot_in, 2),
            "kilos_salida": round(tot_out, 2),
            "merma_kg": round(tot_merma, 2),
            "merma_pct": merma_pct_total,
            "total_cajas": tot_cajas,
            "payload_sums": payload_sums,
        },
    }


@app.post("/api/v1/produccion/registros")
def api_prod_guardar_registro(payload: dict = Body(...)):
    """Inserta un nuevo registro diario de Producción en Supabase."""
    lote_id = payload.get("lote_id")
    codigo = payload.get("codigo_registro")
    if not lote_id or not codigo:
        raise HTTPException(status_code=400, detail="'lote_id' y 'codigo_registro' son obligatorios.")

    k_in = payload.get("kilos_entrada")
    k_out = payload.get("kilos_salida")
    merma_kg = payload.get("merma_kg")
    merma_pct = payload.get("merma_pct")

    if k_in is not None and k_out is not None and merma_kg is None:
        merma_kg = round(float(k_in) - float(k_out), 3)
    if k_in and float(k_in) > 0 and merma_kg is not None and merma_pct is None:
        merma_pct = round((float(merma_kg) / float(k_in)) * 100, 2)

    row = {
        "lote_id": lote_id,
        "codigo_registro": codigo,
        "fecha_registro": payload.get("fecha_registro") or None,
        "turno": payload.get("turno") or "Mañana",
        "planilla": (payload.get("planilla") or "").strip() or None,
        "responsable_control": (payload.get("responsable_control") or "").strip() or None,
        "responsable_seguimiento": (payload.get("responsable_seguimiento") or "").strip() or None,
        "kilos_entrada": k_in,
        "kilos_salida": k_out,
        "merma_kg": merma_kg,
        "merma_pct": merma_pct,
        "total_cajas": payload.get("total_cajas"),
        "datos_payload": payload.get("datos_payload") or {},
        "cumple_norma": payload.get("cumple_norma", True),
        "estado_drive": "PENDIENTE",
        "origen": "APP_WEB",
    }
    if not row["fecha_registro"]:
        del row["fecha_registro"]

    created = _sb_post("registros_produccion", row)
    return {
        "status": "success",
        "registro": created[0] if isinstance(created, list) and created else created,
    }


@app.delete("/api/v1/produccion/registros/{registro_id}")
def api_prod_eliminar_registro(registro_id: str):
    """Elimina una fila de registros_produccion por ID."""
    return _sb_delete("registros_produccion", {"id": f"eq.{registro_id}"})


# ── Servir App Web de Producción (Celular / Tablet / PC + Vista Excel) ──
@app.get("/produccion")
def serve_produccion_app():
    if PRODUCCION_APP_HTML.exists():
        return FileResponse(
            str(PRODUCCION_APP_HTML),
            headers={
                "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
                "Pragma": "no-cache",
                "Expires": "0",
            }
        )
    raise HTTPException(status_code=404, detail="App de Producción no encontrada.")


# ── Servir App Web Móvil para Celulares (PWA) ────────────────
@app.get("/app")
@app.get("/celular")
def serve_mobile_app():
    if MOBILE_APP_HTML.exists():
        return FileResponse(
            str(MOBILE_APP_HTML),
            headers={
                "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
                "Pragma": "no-cache",
                "Expires": "0",
            }
        )
    raise HTTPException(status_code=404, detail="App Web Móvil no encontrada.")


# Servir archivos estáticos (JS, JSON generados)
if MEMORIA.exists():
    app.mount("/static/data", StaticFiles(directory=str(MEMORIA)), name="data")
    app.mount("/backend/src/core/memoria_calculos", StaticFiles(directory=str(MEMORIA)), name="memoria_calculos_compat")
