"""
backend/src/integrations/drive_sync_worker.py
Worker asíncrono para volcar registros operacionales hacia Google Sheets y Google Drive.
Lee el esquema JSON de cada registro para ordenar las columnas y ejecutar el append.
"""
import os
import json
from datetime import datetime
from pathlib import Path
from typing import Optional
from sqlalchemy.orm import Session
from ..core.database import RegistroPlanta, SessionLocal
from ..core.registro_service import obtener_esquema_por_codigo

GOOGLE_CREDS_PATH = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "")


def formatear_fila_para_sheet(schema: dict, registro: RegistroPlanta) -> list:
    """Ordena los valores del payload según la lista de columnas definida en el esquema."""
    destino = schema.get("destino_google_drive", {})
    cols = destino.get("columnas_orden", [])
    
    fila = []
    datos = registro.datos_payload or {}
    firmas = registro.firmas_y_fotos or {}

    for col in cols:
        col_clean = col.lower().strip()
        if col_clean in ("timestamp", "fecha_hora"):
            val = f"{registro.fecha_registro} {registro.hora_registro}"
        elif col_clean == "fecha":
            val = str(registro.fecha_registro)
        elif col_clean == "hora":
            val = str(registro.hora_registro)
        elif col_clean in ("lote_codigo", "lote"):
            val = registro.lote_codigo
        elif col_clean == "inspector":
            val = registro.inspector
        elif col_clean == "turno":
            val = registro.turno
        elif col_clean in ("correlativo", "id"):
            val = registro.id[:8]
        elif col_clean in ("firma_url", "firma"):
            val = firmas.get("firma_url", "FIRMADO_DIGITALMENTE")
        else:
            val = datos.get(col, "")
        fila.append(val if val is not None else "")
    return fila


def sincronizar_registro_con_google_sheets(registro_id: str):
    """
    Tarea en segundo plano que toma un registro por ID y lo escribe en su Google Sheet.
    Si las credenciales de Google aún no están configuradas en Render, mantiene el estado
    PENDIENTE sin bloquear la operación en planta.
    """
    db = SessionLocal()
    try:
        reg = db.query(RegistroPlanta).filter(RegistroPlanta.id == registro_id).first()
        if not reg:
            return

        schema = obtener_esquema_por_codigo(reg.codigo_registro)
        if not schema:
            reg.error_sync = f"Esquema no encontrado para {reg.codigo_registro}"
            reg.estado_drive = "ERROR"
            db.commit()
            return

        sheet_id = schema.get("destino_google_drive", {}).get("spreadsheet_id")
        sheet_name = schema.get("destino_google_drive", {}).get("sheet_name", "Hoja1")

        if not sheet_id:
            reg.error_sync = "No hay spreadsheet_id configurado en el esquema"
            reg.estado_drive = "ERROR"
            db.commit()
            return

        fila = formatear_fila_para_sheet(schema, reg)

        # Si hay credenciales de Service Account configuradas en el entorno:
        if GOOGLE_CREDS_PATH and os.path.exists(GOOGLE_CREDS_PATH):
            try:
                import gspread
                gc = gspread.service_account(filename=GOOGLE_CREDS_PATH)
                sh = gc.open_by_key(sheet_id)
                try:
                    worksheet = sh.worksheet(sheet_name)
                except Exception:
                    worksheet = sh.get_worksheet(0)
                worksheet.append_row(fila, value_input_option="USER_ENTERED")
                reg.estado_drive = "SINCRONIZADO"
                reg.sync_timestamp = datetime.utcnow()
                reg.error_sync = None
                print(f"[DRIVE-SYNC] Registro {reg.id[:8]} ({reg.codigo_registro}) sincronizado a Sheet {sheet_id[:8]}...")
            except Exception as e:
                reg.estado_drive = "ERROR"
                reg.error_sync = str(e)
                print(f"[DRIVE-SYNC ERROR] Fallo al escribir en Google Sheets: {e}")
        else:
            # Modo desarrollo o sin credenciales directas de escritura: queda en buffer
            print(f"[DRIVE-SYNC INFO] Registro {reg.id[:8]} encolado (pendiente de credenciales de Google Drive).")
            reg.estado_drive = "PENDIENTE"

        db.commit()
    finally:
        db.close()
