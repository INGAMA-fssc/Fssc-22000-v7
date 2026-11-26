-- =====================================================================
-- TABLA MAESTRA DE REGISTROS DE PLANTA INGAMA (FSSC 22000 v6)
-- Base de datos: PostgreSQL en Supabase
-- =====================================================================

-- 1. Habilitar extensión para generación de UUIDs (si no está activa)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 2. Crear la tabla maestra 'registros_planta'
CREATE TABLE IF NOT EXISTS registros_planta (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    codigo_registro VARCHAR(30) NOT NULL,        -- ej. 'RC.CC.07', 'RC.PD.09', 'RC.CC.1.1'
    clasificacion VARCHAR(20) NOT NULL,          -- 'PCC', 'PPRO', 'CALIDAD'
    lote_codigo VARCHAR(50) NOT NULL,            -- ej. 'RG 01-CV', 'LOTE-2026-045'
    fecha_registro DATE NOT NULL DEFAULT CURRENT_DATE,
    hora_registro VARCHAR(20),                   -- ej. '09:30:00'
    turno VARCHAR(30),                           -- 'Mañana', 'Tarde', 'Noche'
    inspector VARCHAR(100),                      -- Nombre del inspector o responsable

    -- 🌟 PAYLOAD DINÁMICO JSONB: Almacena cualquier formulario de los 200 registros
    datos_payload JSONB NOT NULL,
    firmas_y_fotos JSONB,                        -- URLs de fotos de incidencias y firma táctil

    -- Control de Inocuidad FSSC 22000
    cumple_norma BOOLEAN DEFAULT TRUE,
    alertas_desvios JSONB,                       -- Lista de alertas si hubo violación de límites críticos

    -- Control de Sincronización hacia Google Drive / Google Sheets
    estado_drive VARCHAR(20) DEFAULT 'PENDIENTE', -- 'PENDIENTE', 'SINCRONIZADO', 'ERROR'
    drive_spreadsheet_id VARCHAR(100),
    drive_fila_insertada VARCHAR(50),
    error_sync TEXT,
    sync_timestamp TIMESTAMP WITH TIME ZONE,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 3. Índices de Alto Rendimiento para Búsquedas en Milisegundos
CREATE INDEX IF NOT EXISTS idx_reg_lote ON registros_planta(lote_codigo);
CREATE INDEX IF NOT EXISTS idx_reg_codigo ON registros_planta(codigo_registro);
CREATE INDEX IF NOT EXISTS idx_reg_clasificacion ON registros_planta(clasificacion);
CREATE INDEX IF NOT EXISTS idx_reg_fecha ON registros_planta(fecha_registro);
CREATE INDEX IF NOT EXISTS idx_reg_estado_drive ON registros_planta(estado_drive);

-- 4. Índice GIN sobre el payload JSONB para consultas analíticas instantáneas
CREATE INDEX IF NOT EXISTS idx_reg_datos_gin ON registros_planta USING gin (datos_payload);

-- Comentario explicativo en la tabla
COMMENT ON TABLE registros_planta IS 'Tabla única transaccional para la ingesta de los 200 registros FSSC 22000 de INGAMA con soporte JSONB.';
