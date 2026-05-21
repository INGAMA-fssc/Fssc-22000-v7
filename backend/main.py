from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
import sys
import json
import datetime
from fastapi import BackgroundTasks

# Configurar sys.path para poder importar los scripts de la carpeta Produccion
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from Produccion.scrape_produccion import build_all as build_produccion_all
except ImportError:
    build_produccion_all = None

from .database import engine, Base, get_db
from . import models

# Crea las tablas en la base de datos si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI(title="INGAMA API", version="1.0.0")

# Configurar CORS para permitir que el Frontend (Vite/React) se comunique con el Backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # En producción se restringe a la URL del frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ruta absoluta al dashboard oficial
DASHBOARD_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "INGAMA_Dashboar Oficial.html")

@app.get("/")
def read_root():
    if os.path.exists(DASHBOARD_PATH):
        return FileResponse(DASHBOARD_PATH)
    return {"error": "Archivo HTML no encontrado."}

@app.get("/api/status")
def get_status(db: Session = Depends(get_db)):
    return {"status": "ok", "database": "conectada", "time": datetime.datetime.now().isoformat()}

def sync_produccion_background(db: Session):
    if build_produccion_all:
        try:
            data = build_produccion_all()
            json_str = json.dumps(data, ensure_ascii=False)
            
            # Guardar en base de datos
            record = db.query(models.DashboardData).filter(models.DashboardData.module_name == "produccion").first()
            if not record:
                record = models.DashboardData(module_name="produccion")
                db.add(record)
            
            record.json_payload = json_str
            record.last_updated = datetime.datetime.utcnow()
            db.commit()
        except Exception as e:
            print(f"Error sincronizando produccion: {e}")

@app.post("/api/sync/produccion")
def trigger_sync_produccion(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Inicia una sincronización forzada en segundo plano."""
    background_tasks.add_task(sync_produccion_background, db)
    return {"message": "Sincronización de Producción iniciada en segundo plano."}

@app.get("/api/data/produccion")
def get_produccion_data(db: Session = Depends(get_db)):
    """Obtiene los últimos datos cacheados en la base de datos SQLite."""
    record = db.query(models.DashboardData).filter(models.DashboardData.module_name == "produccion").first()
    if not record or not record.json_payload:
        return {"error": "No hay datos de producción disponibles aún. Ejecuta /api/sync/produccion."}
    return json.loads(record.json_payload)

