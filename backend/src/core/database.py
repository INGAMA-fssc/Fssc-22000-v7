"""
backend/src/core/database.py
Capa de Persistencia Transaccional para Registros de Planta (INGAMA FSSC 22000).
Soporta PostgreSQL (Supabase / Render Postgres) con fallback automático a SQLite local.
"""
import os
import uuid
from datetime import datetime, date
from pathlib import Path
from sqlalchemy import (
    create_engine, Column, String, Date, DateTime, Boolean, Text, JSON
)
from sqlalchemy.orm import declarative_base, sessionmaker

# ── Configuración de Conexión ──────────────────────────────────────────
# En Supabase o Render se configura la variable de entorno: DATABASE_URL
import re

raw_db_url = os.getenv("DATABASE_URL", "")
# Eliminar cualquier salto de línea, retorno de carro o espacio accidental
DATABASE_URL = re.sub(r'[\r\n\t\s]+', '', raw_db_url)

engine = None

if DATABASE_URL:
    try:
        import re
        # Compatibilidad SQLAlchemy: asegurar driver explícito psycopg2 o psycopg
        if DATABASE_URL.startswith("postgres://"):
            DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)
        elif DATABASE_URL.startswith("postgresql://") and not DATABASE_URL.startswith("postgresql+"):
            DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

        # Si el usuario dejó corchetes literales [ ] en la contraseña, los limpiamos automáticamente
        DATABASE_URL = re.sub(r':\[(.*?)\]@', r':\1@', DATABASE_URL)

        # Asegurar sslmode=require para conexiones seguras a Supabase
        if "supabase.co" in DATABASE_URL or "pooler.supabase.com" in DATABASE_URL:
            if "sslmode=" not in DATABASE_URL:
                sep = "&" if "?" in DATABASE_URL else "?"
                DATABASE_URL = f"{DATABASE_URL}{sep}sslmode=require"

        engine = create_engine(
            DATABASE_URL,
            pool_pre_ping=True,
            pool_recycle=300,
            connect_args={"connect_timeout": 10} if "sqlite" not in DATABASE_URL else {}
        )
        print("[DATABASE] Motor PostgreSQL configurado correctamente.")
    except Exception as e:
        print(f"[DATABASE] ADVERTENCIA: Error al configurar DATABASE_URL ({e}). Usando SQLite local de respaldo.")
        engine = None

def _get_sqlite_path() -> Path:
    """Devuelve una ruta escribible para SQLite (usa /tmp en Vercel)."""
    if os.getenv("VERCEL"):
        temp_dir = Path("/tmp") / "ingama_temp"
    else:
        temp_dir = Path(__file__).resolve().parent.parent.parent.parent / "temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    return temp_dir / "ingama_local.db"


if engine is None:
    # Fallback para desarrollo local o si DATABASE_URL no es válida: SQLite en temp/
    sqlite_path = _get_sqlite_path()
    engine = create_engine(f"sqlite:///{sqlite_path}", connect_args={"check_same_thread": False})
    print(f"[DATABASE] Usando almacenamiento local de respaldo: {sqlite_path}")

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ── Tabla Maestra Única para todos los ~200 Registros ───────────────────
class RegistroPlanta(Base):
    """
    Tabla maestra que almacena cualquier formato de planta (PCC, PPRO, Calidad, etc.)
    utilizando una columna JSON indexable para flexibilidad 100% data-driven.
    """
    __tablename__ = "registros_planta"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    codigo_registro = Column(String(30), nullable=False, index=True)   # ej. 'RC.CC.07', 'RC.PD.09'
    clasificacion = Column(String(20), nullable=False, index=True)     # 'PCC', 'PPRO', 'CALIDAD'
    lote_codigo = Column(String(50), nullable=False, index=True)       # ej. 'LOTE-2026-045'
    fecha_registro = Column(Date, nullable=False, default=date.today, index=True)
    hora_registro = Column(String(20), nullable=True)
    turno = Column(String(30), nullable=True)                          # 'Mañana', 'Tarde', 'Noche'
    inspector = Column(String(100), nullable=True)

    # 🌟 Payload dinámico: contiene todos los datos específicos del formulario según su JSON Schema
    datos_payload = Column(JSON, nullable=False)
    firmas_y_fotos = Column(JSON, nullable=True)

    # Evaluación de Inocuidad FSSC 22000
    cumple_norma = Column(Boolean, default=True)
    alertas_desvios = Column(JSON, nullable=True)                      # Lista de desvíos detectados automáticamente

    # Control de Sincronización con Google Drive
    estado_drive = Column(String(20), default="PENDIENTE", index=True) # 'PENDIENTE', 'SINCRONIZADO', 'ERROR'
    drive_spreadsheet_id = Column(String(100), nullable=True)
    drive_fila_insertada = Column(String(50), nullable=True)
    error_sync = Column(Text, nullable=True)
    sync_timestamp = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    """Crea la tabla en la base de datos si no existe."""
    global engine, SessionLocal
    try:
        Base.metadata.create_all(bind=engine)
        print("[DATABASE] Tablas inicializadas correctamente en base de datos.")
    except Exception as e:
        print(f"[DATABASE] ADVERTENCIA: Falló conexión inicial ({e}). Conmutando a almacenamiento local...")
        sqlite_path = _get_sqlite_path()
        engine = create_engine(f"sqlite:///{sqlite_path}", connect_args={"check_same_thread": False})
        SessionLocal.configure(bind=engine)
        Base.metadata.create_all(bind=engine)
        print("[DATABASE] Respaldo local inicializado exitosamente.")


def get_db():
    """Generador de sesión para inyección de dependencias en FastAPI."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
