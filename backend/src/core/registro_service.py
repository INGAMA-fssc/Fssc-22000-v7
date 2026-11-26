"""
backend/src/core/registro_service.py
Lógica de Negocio, Validación FSSC 22000 y Manejo de Registros Dinámicos.
"""
import json
from pathlib import Path
from datetime import datetime, date
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from .database import RegistroPlanta

SCHEMAS_DIR = Path(__file__).resolve().parent.parent / "schemas" / "registros"


def obtener_catalogo_maestro() -> Dict[str, Any]:
    """Carga el catálogo maestro oficial de registros."""
    cat_file = SCHEMAS_DIR / "catalogo_registros.json"
    if cat_file.exists():
        with open(cat_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"error": "Catálogo de esquemas no encontrado"}


def obtener_esquema_por_codigo(codigo: str) -> Optional[Dict[str, Any]]:
    """Busca y entrega el JSON Schema correspondiente a un código (ej. 'RC.CC.07')."""
    codigo_clean = codigo.strip().upper().replace(".", "_")
    for file in SCHEMAS_DIR.glob("*.json"):
        if file.name == "catalogo_registros.json":
            continue
        try:
            with open(file, "r", encoding="utf-8") as f:
                schema = json.load(f)
                meta_cod = schema.get("metadata", {}).get("codigo", "").strip().upper()
                if meta_cod == codigo.strip().upper() or codigo_clean in file.name.upper():
                    return schema
        except Exception:
            continue
    return None


def validar_payload_contra_esquema(schema: Dict[str, Any], datos: Dict[str, Any]) -> List[str]:
    """
    Valida en tiempo de ejecución los límites críticos normativos FSSC 22000.
    Retorna una lista de alertas si hay valores fuera de norma.
    """
    alertas = []
    cuerpo = schema.get("cuerpo", {})
    secciones = cuerpo.get("secciones", [])
    
    # Extraer lista plana de campos con reglas de control
    campos_a_evaluar = []
    for sec in secciones:
        campos_a_evaluar.extend(sec.get("campos", []))
    if "campos" in cuerpo:
        campos_a_evaluar.extend(cuerpo.get("campos", []))

    for campo in campos_a_evaluar:
        cid = campo.get("id")
        val = datos.get(cid)
        if val is None:
            continue

        limites = campo.get("limites_control", {})
        val_critico = campo.get("valor_critico")

        # Validación numérica de límites críticos
        if isinstance(val, (int, float)):
            if "min_critico" in limites and val < limites["min_critico"]:
                msg = campo.get("alerta_fuera_rango", f"Valor {val} inferior al mínimo crítico ({limites['min_critico']}) en {campo.get('label')}.")
                alertas.append(msg)
            if "max_critico" in limites and val > limites["max_critico"]:
                msg = campo.get("alerta_fuera_rango", f"Valor {val} superior al máximo crítico ({limites['max_critico']}) en {campo.get('label')}.")
                alertas.append(msg)

        # Validación categórica (ej. detector de metales debe ser 'ATRAPA ok')
        if val_critico and str(val).strip().lower() != str(val_critico).strip().lower():
            msg = campo.get("alerta_si_falla", f"Falla en {campo.get('label')}: Se esperaba '{val_critico}', se recibió '{val}'.")
            alertas.append(msg)

    return alertas


def guardar_registro_transaccional(db: Session, payload: Dict[str, Any]) -> RegistroPlanta:
    """
    Recibe el paquete enviado desde la app móvil o web, valida y persiste en base de datos.
    """
    codigo = payload.get("codigo_registro", "").strip()
    lote = payload.get("lote_codigo", "").strip()
    datos = payload.get("datos", {})
    firmas = payload.get("firmas_y_fotos", {})

    schema = obtener_esquema_por_codigo(codigo)
    clasificacion = "CALIDAD"
    sheet_id = None
    if schema:
        clasificacion = schema.get("metadata", {}).get("clasificacion_fssc", "CALIDAD")
        sheet_id = schema.get("destino_google_drive", {}).get("spreadsheet_id")

    alertas = validar_payload_contra_esquema(schema, datos) if schema else []
    cumple = len(alertas) == 0

    # Parsear fecha
    f_str = payload.get("fecha_registro")
    f_date = date.today()
    if f_str:
        try:
            f_date = datetime.strptime(f_str, "%Y-%m-%d").date()
        except ValueError:
            pass

    nuevo = RegistroPlanta(
        codigo_registro=codigo,
        clasificacion=clasificacion,
        lote_codigo=lote,
        fecha_registro=f_date,
        hora_registro=payload.get("hora_registro", datetime.now().strftime("%H:%M:%S")),
        turno=payload.get("turno", "General"),
        inspector=payload.get("inspector", "Inspector Planta"),
        datos_payload=datos,
        firmas_y_fotos=firmas,
        cumple_norma=cumple,
        alertas_desvios=alertas,
        estado_drive="PENDIENTE",
        drive_spreadsheet_id=sheet_id
    )

    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo


def obtener_trazabilidad_lote_completa(db: Session, lote_codigo: str) -> List[Dict[str, Any]]:
    """
    Recupera en orden cronológico todos los registros de planta asociados a un lote específico.
    Cumple con el requisito de Trazabilidad 360° en segundos para auditoría FSSC 22000.
    """
    registros = (
        db.query(RegistroPlanta)
        .filter(RegistroPlanta.lote_codigo == lote_codigo.strip())
        .order_by(RegistroPlanta.fecha_registro.asc(), RegistroPlanta.created_at.asc())
        .all()
    )
    resultado = []
    for r in registros:
        resultado.append({
            "id": r.id,
            "codigo": r.codigo_registro,
            "clasificacion": r.clasificacion,
            "fecha": r.fecha_registro.isoformat(),
            "hora": r.hora_registro,
            "turno": r.turno,
            "inspector": r.inspector,
            "cumple": r.cumple_norma,
            "alertas": r.alertas_desvios,
            "datos": r.datos_payload,
            "estado_drive": r.estado_drive,
            "created_at": r.created_at.isoformat() if r.created_at else None
        })
    return resultado
