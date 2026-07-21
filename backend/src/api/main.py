"""
backend/main.py
Servidor API Backend - Sistema de Gestión FSSC 22000 Beneficiadora INGAMA
"""
import json
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.models import ProduccionResumen, CalidadResumen, LoteTrazabilidadFull
from backend.services.produccion_service import (
    calcular_rendimiento_pelada,
    calcular_deshidratado_pcc01,
    calcular_embalado_pt
)
from backend.services.calidad_service import (
    evaluar_humedad_recepcion,
    evaluar_control_ombligo,
    evaluar_caida_lonas,
    evaluar_defectos_cualitativos
)

app = FastAPI(
    title="INGAMA FSSC 22000 API Backend",
    version="1.0.0",
    description="API para Cálculos Automáticos de Producción (RC.PD) y Calidad (RC.CC)"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_PATH = os.path.join("Produccion", "trazabilidad_lote_generated.json")

def _cargar_base_datos_lotes() -> dict:
    if not os.path.exists(DATABASE_PATH):
        return {}
    with open(DATABASE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/")
def read_root():
    return {
        "sistema": "BENEFICIADORA INGAMA S.A.",
        "norma": "FSSC 22000 v6",
        "estado": "API Backend Operativa"
    }

@app.get("/api/lotes", response_model=List[str])
def listar_lotes():
    """Retorna la lista de todos los 21 lotes procesados"""
    db = _cargar_base_datos_lotes()
    return list(db.keys())

@app.get("/api/lote/{lote_id}")
def obtener_detalle_lote(lote_id: str):
    """Retorna los datos precalculados de trazabilidad para un lote específico"""
    db = _cargar_base_datos_lotes()
    if lote_id not in db:
        raise HTTPException(status_code=404, detail=f"Lote '{lote_id}' no encontrado.")
    return db[lote_id]
