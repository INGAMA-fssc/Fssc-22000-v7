"""
backend/main.py
Punto de entrada FastAPI principal para Servidores Web (Render, Railway, Uvicorn).
Carga la aplicación FastAPI de backend/src/api/main.py, agrega endpoints de datos y sirve los archivos estáticos.
"""
import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

# Importar app FastAPI creada en src/api/main.py
from backend.src.api.main import app

# Endpoints explícitos de datos JSON para sincronización en vivo
@app.get("/api/data/produccion")
def get_data_produccion():
    path = os.path.join("backend", "src", "core", "memoria_calculos", "datos_generados_produccion_rc_pd.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return JSONResponse(content=json.load(f))
    return JSONResponse(content={}, status_code=200)

@app.get("/api/data/calidad")
def get_data_calidad():
    path = os.path.join("backend", "src", "core", "memoria_calculos", "datos_generados_calidad_rc_cc.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return JSONResponse(content={"aggregates": json.load(f)})
    return JSONResponse(content={"aggregates": {}}, status_code=200)

@app.get("/api/sync/all", status_code=200)
def sync_all_trigger():
    return {"status": "ok", "message": "Datos precargados y sincronizados"}

# Servir dashboard en la raíz
if os.path.exists("index.html"):
    @app.get("/")
    def serve_index():
        return FileResponse("index.html")

    app.mount("/", StaticFiles(directory=".", html=True), name="static")
