from fastapi import FastAPI, Depends, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import os
import sys
import json
import datetime
import threading
from fastapi import BackgroundTasks

# Configurar sys.path para poder importar los scripts
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

try:
    from Produccion.scrape_produccion import build_all as build_produccion_all, build_lote_info_pd02
except ImportError:
    build_produccion_all = None
    build_lote_info_pd02 = None

try:
    from PPRo.scrape_quality import build_all as build_calidad_all
except ImportError:
    build_calidad_all = None

try:
    from PPRo.scrape_ppr import build_all as build_ppr_all
except ImportError:
    build_ppr_all = None

try:
    from PPRo.scrape_residuos import build_all as build_residuos_all
except ImportError:
    build_residuos_all = None

from .database import engine, Base, SessionLocal, get_db
from . import models

# Crea las tablas en la base de datos si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI(title="INGAMA API", version="2.0.0")

# Token de seguridad para sincronización
SYNC_TOKEN = os.environ.get("SYNC_TOKEN", "ingama2026")

def verify_sync_token(x_sync_token: str = Header(None)):
    if x_sync_token != SYNC_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid or missing sync token (X-Sync-Token)")
    return x_sync_token

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir archivos estáticos (JS generados de PPRo, Produccion, etc.)
for subdir in ["PPRo", "Produccion"]:
    path = os.path.join(PROJECT_ROOT, subdir)
    if os.path.isdir(path):
        app.mount(f"/{subdir}", StaticFiles(directory=path), name=subdir)

# Ruta absoluta al dashboard oficial
DASHBOARD_PATH = os.path.join(PROJECT_ROOT, "INGAMA_Dashboar Oficial.html")


# ═══════════════════════════════════════════════════════════════
# FUNCIONES DE SINCRONIZACIÓN
# ═══════════════════════════════════════════════════════════════

def _upsert_module(db: Session, module_name: str, data: dict):
    """Inserta o actualiza un módulo en la tabla DashboardData."""
    json_str = json.dumps(data, ensure_ascii=False)
    record = db.query(models.DashboardData).filter(
        models.DashboardData.module_name == module_name
    ).first()
    if not record:
        record = models.DashboardData(module_name=module_name)
        db.add(record)
    record.json_payload = json_str
    # Usar tz UTC y remover info de tz para mantener compatibilidad naive en DB sin warnings de deprecación
    record.last_updated = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    db.commit()
    print(f"  [OK] Modulo '{module_name}' sincronizado ({len(json_str):,} bytes)")


def sync_calidad_background():
    if not build_calidad_all:
        return
    db = SessionLocal()
    try:
        print("[SYNC] Sincronizando Calidad (RC.CC) desde Google Sheets...")
        data = build_calidad_all()
        _upsert_module(db, "calidad", data)
    except Exception as e:
        print(f"[ERROR] Error sincronizando calidad: {e}")
    finally:
        db.close()


def sync_produccion_background():
    if not build_produccion_all:
        return
    db = SessionLocal()
    try:
        print("[SYNC] Sincronizando Produccion (RC.PD) desde Google Sheets...")
        data = build_produccion_all()
        _upsert_module(db, "produccion", data)
        
        if build_lote_info_pd02:
            print("[SYNC] Sincronizando Lote Info PD02...")
            lote_data = build_lote_info_pd02()
            _upsert_module(db, "lote_info_pd02", lote_data)
    except Exception as e:
        print(f"[ERROR] Error sincronizando produccion: {e}")
    finally:
        db.close()


def sync_ppr_background():
    if not build_ppr_all:
        return
    db = SessionLocal()
    try:
        print("[SYNC] Sincronizando PPR desde Google Sheets...")
        data = build_ppr_all()
        _upsert_module(db, "ppr", data)
    except Exception as e:
        print(f"[ERROR] Error sincronizando PPR: {e}")
    finally:
        db.close()


def sync_residuos_background():
    if not build_residuos_all:
        return
    db = SessionLocal()
    try:
        print("[SYNC] Sincronizando Residuos desde Google Sheets...")
        data = build_residuos_all()
        _upsert_module(db, "residuos", data)
    except Exception as e:
        print(f"[ERROR] Error sincronizando Residuos: {e}")
    finally:
        db.close()


def _auto_sync_on_startup():
    """Sincroniza todos los módulos en un hilo separado al arrancar."""
    try:
        sync_calidad_background()
        sync_produccion_background()
        sync_ppr_background()
        sync_residuos_background()
        print("[OK] Auto-sync al arranque completado.")
    except Exception as e:
        print(f"[ERROR] Error en auto-sync: {e}")


@app.on_event("startup")
def on_startup():
    print("=" * 50)
    print("  INGAMA API v2.0 -- Iniciando...")
    print("=" * 50)
    # Lanzar auto-sync en hilo separado para no bloquear el arranque
    t = threading.Thread(target=_auto_sync_on_startup, daemon=True)
    t.start()


# ═══════════════════════════════════════════════════════════════
# RUTAS
# ═══════════════════════════════════════════════════════════════

@app.get("/")
def read_root():
    if os.path.exists(DASHBOARD_PATH):
        return FileResponse(DASHBOARD_PATH)
    return {"error": "Archivo HTML no encontrado."}


@app.get("/api/status")
def get_status(db: Session = Depends(get_db)):
    calidad = db.query(models.DashboardData).filter(models.DashboardData.module_name == "calidad").first()
    produccion = db.query(models.DashboardData).filter(models.DashboardData.module_name == "produccion").first()
    ppr = db.query(models.DashboardData).filter(models.DashboardData.module_name == "ppr").first()
    residuos = db.query(models.DashboardData).filter(models.DashboardData.module_name == "residuos").first()
    return {
        "status": "ok",
        "database": "conectada",
        "time": datetime.datetime.now().isoformat(),
        "modulos": {
            "calidad": {
                "disponible": calidad is not None and calidad.json_payload is not None,
                "ultima_sync": calidad.last_updated.isoformat() if calidad and calidad.last_updated else None,
            },
            "produccion": {
                "disponible": produccion is not None and produccion.json_payload is not None,
                "ultima_sync": produccion.last_updated.isoformat() if produccion and produccion.last_updated else None,
            },
            "ppr": {
                "disponible": ppr is not None and ppr.json_payload is not None,
                "ultima_sync": ppr.last_updated.isoformat() if ppr and ppr.last_updated else None,
            },
            "residuos": {
                "disponible": residuos is not None and residuos.json_payload is not None,
                "ultima_sync": residuos.last_updated.isoformat() if residuos and residuos.last_updated else None,
            },
        },
    }


@app.post("/api/sync/calidad")
def trigger_sync_calidad(background_tasks: BackgroundTasks, token: str = Depends(verify_sync_token)):
    background_tasks.add_task(sync_calidad_background)
    return {"message": "Sincronización de Calidad iniciada en segundo plano."}


@app.post("/api/sync/produccion")
def trigger_sync_produccion(background_tasks: BackgroundTasks, token: str = Depends(verify_sync_token)):
    background_tasks.add_task(sync_produccion_background)
    return {"message": "Sincronización de Producción iniciada en segundo plano."}


@app.post("/api/sync/ppr")
def trigger_sync_ppr(background_tasks: BackgroundTasks, token: str = Depends(verify_sync_token)):
    background_tasks.add_task(sync_ppr_background)
    return {"message": "Sincronización de PPR iniciada en segundo plano."}


@app.post("/api/sync/residuos")
def trigger_sync_residuos(background_tasks: BackgroundTasks, token: str = Depends(verify_sync_token)):
    background_tasks.add_task(sync_residuos_background)
    return {"message": "Sincronización de Residuos iniciada en segundo plano."}


@app.post("/api/sync/all")
def trigger_sync_all(background_tasks: BackgroundTasks, token: str = Depends(verify_sync_token)):
    background_tasks.add_task(sync_calidad_background)
    background_tasks.add_task(sync_produccion_background)
    background_tasks.add_task(sync_ppr_background)
    background_tasks.add_task(sync_residuos_background)
    return {"message": "Sincronización de todos los módulos iniciada."}


@app.get("/api/data/calidad")
def get_calidad_data(db: Session = Depends(get_db)):
    record = db.query(models.DashboardData).filter(models.DashboardData.module_name == "calidad").first()
    if not record or not record.json_payload:
        return {"error": "No hay datos de calidad disponibles aún. Sincronización en progreso..."}
    return json.loads(record.json_payload)


@app.get("/api/data/produccion")
def get_produccion_data(db: Session = Depends(get_db)):
    record = db.query(models.DashboardData).filter(models.DashboardData.module_name == "produccion").first()
    if not record or not record.json_payload:
        return {"error": "No hay datos de producción disponibles aún. Sincronización en progreso..."}
    return json.loads(record.json_payload)


@app.get("/api/data/ppr")
def get_ppr_data(db: Session = Depends(get_db)):
    record = db.query(models.DashboardData).filter(models.DashboardData.module_name == "ppr").first()
    if not record or not record.json_payload:
        try:
            local_path = os.path.join(PROJECT_ROOT, "PPRo", "ppr_aggregates_generated.json")
            if os.path.exists(local_path):
                with open(local_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {"error": "No hay datos de PPR disponibles aún. Sincronización en progreso..."}
    return json.loads(record.json_payload)


@app.get("/api/data/residuos")
def get_residuos_data(db: Session = Depends(get_db)):
    record = db.query(models.DashboardData).filter(models.DashboardData.module_name == "residuos").first()
    if not record or not record.json_payload:
        try:
            local_path = os.path.join(PROJECT_ROOT, "PPRo", "residuos_aggregates_generated.json")
            if os.path.exists(local_path):
                with open(local_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {"error": "No hay datos de residuos disponibles aún. Sincronización en progreso..."}
    return json.loads(record.json_payload)


@app.get("/api/data/lote_info")
def get_lote_info_data(db: Session = Depends(get_db)):
    record = db.query(models.DashboardData).filter(models.DashboardData.module_name == "lote_info_pd02").first()
    if not record or not record.json_payload:
        try:
            local_path = os.path.join(PROJECT_ROOT, "Produccion", "lote_info_pd02.json")
            if os.path.exists(local_path):
                with open(local_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {"error": "No hay datos de información de lotes disponibles aún."}
    return json.loads(record.json_payload)
