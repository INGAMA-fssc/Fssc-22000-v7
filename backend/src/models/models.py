"""
backend/models.py
Modelos Pydantic para Registros de Producción y Calidad
"""
from pydantic import BaseModel
from typing import Optional, List

class ProduccionResumen(BaseModel):
    lote: str
    materia_prima_kilos: float
    materia_prima_sacos: int
    pelada_kilos: float
    pelada_rendimiento_pct: float
    deshidratado_kilos: float
    embalado_cajas: int
    embalado_kilos: float

class CalidadResumen(BaseModel):
    lote: str
    humedad_mp_pct: float
    ombligo_pct: float
    lona1_pct: float
    lona2_pct: float
    danadas_pct: float
    severas_pct: float
    broken_a_pct: float
    pcc02_detector_metales: str
    ppro_trampas_magneticas: str

class LoteTrazabilidadFull(BaseModel):
    lote_name: str
    produccion: ProduccionResumen
    calidad: CalidadResumen
