-- =====================================================================
-- MIGRACIÓN: ARQUITECTURA ESCALABLE DE PRODUCCIÓN Y TRAZABILIDAD INGAMA
-- Tablas: catalogo_registros, lotes_produccion, registros_produccion
-- Vista:  v_trazabilidad_produccion
-- =====================================================================

-- 1. Catálogo Maestro de Registros (~200 formatos FSSC 22000 / Calidad / Producción / PPR)
CREATE TABLE IF NOT EXISTS public.catalogo_registros (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    codigo_registro text NOT NULL UNIQUE,
    nombre text NOT NULL,
    modulo text NOT NULL CHECK (modulo IN ('PRODUCCION', 'CALIDAD', 'PPR', 'TRAZABILIDAD')),
    clasificacion text NOT NULL CHECK (clasificacion IN ('PCC', 'PPRO', 'PPR', 'OPERATIVO', 'CALIDAD')),
    etapa_proceso text,
    orden_flujo integer NOT NULL DEFAULT 0,
    drive_spreadsheet_id text,
    metodo_busqueda text NOT NULL DEFAULT 'PESTANA_LOTE',
    schema_campos jsonb NOT NULL DEFAULT '{}'::jsonb,
    limites_criticos jsonb NOT NULL DEFAULT '{}'::jsonb,
    activo boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_cat_modulo ON public.catalogo_registros (modulo);
CREATE INDEX IF NOT EXISTS idx_cat_clasificacion ON public.catalogo_registros (clasificacion);

ALTER TABLE public.catalogo_registros ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Authenticated read catalogo_registros"
    ON public.catalogo_registros FOR SELECT
    TO authenticated
    USING (true);

-- 2. Tabla Eje de Trazabilidad: Lotes de Producción
CREATE TABLE IF NOT EXISTS public.lotes_produccion (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    lote_proveedor text NOT NULL UNIQUE,
    lote_trazabilidad text,
    tipo_producto text NOT NULL DEFAULT 'CONVENCIONAL',
    proveedor text,
    procedencia text,
    fecha_recepcion date,
    recepcion_mp_kg numeric(12,3),
    total_cajas_producidas integer,
    rendimiento_pct numeric(6,2),
    planillas_calidad jsonb NOT NULL DEFAULT '[]'::jsonb,
    estado text NOT NULL DEFAULT 'EN_PROCESO' CHECK (estado IN ('EN_PROCESO', 'TERMINADO', 'EXPORTADO', 'BLOQUEADO')),
    metadatos jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_lotes_trazabilidad ON public.lotes_produccion (lote_trazabilidad);
CREATE INDEX IF NOT EXISTS idx_lotes_estado ON public.lotes_produccion (estado);
CREATE INDEX IF NOT EXISTS idx_lotes_fecha_recepcion ON public.lotes_produccion (fecha_recepcion);

ALTER TABLE public.lotes_produccion ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Authenticated full access lotes_produccion"
    ON public.lotes_produccion FOR ALL
    TO authenticated
    USING (true)
    WITH CHECK (true);

-- 3. Tabla Transaccional de Producción (RC.PD.02 a RC.PD.15+)
CREATE TABLE IF NOT EXISTS public.registros_produccion (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    lote_id uuid NOT NULL REFERENCES public.lotes_produccion(id) ON DELETE RESTRICT,
    codigo_registro text NOT NULL REFERENCES public.catalogo_registros(codigo_registro) ON DELETE RESTRICT,
    fecha_registro date NOT NULL DEFAULT current_date,
    turno text,
    planilla text,
    responsable_control text,
    responsable_seguimiento text,
    kilos_entrada numeric(12,3),
    kilos_salida numeric(12,3),
    merma_kg numeric(12,3),
    merma_pct numeric(6,2),
    total_cajas integer,
    datos_payload jsonb NOT NULL DEFAULT '{}'::jsonb,
    cumple_norma boolean NOT NULL DEFAULT true,
    alertas_desvios jsonb NOT NULL DEFAULT '[]'::jsonb,
    estado_drive text NOT NULL DEFAULT 'SINCRONIZADO' CHECK (estado_drive IN ('PENDIENTE', 'SINCRONIZADO', 'ERROR')),
    drive_spreadsheet_id text,
    drive_tab_name text,
    origen text NOT NULL DEFAULT 'GOOGLE_SHEETS' CHECK (origen IN ('GOOGLE_SHEETS', 'APP_WEB', 'API')),
    origen_row_hash text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_reg_prod_lote_id ON public.registros_produccion (lote_id);
CREATE INDEX IF NOT EXISTS idx_reg_prod_codigo ON public.registros_produccion (codigo_registro);
CREATE INDEX IF NOT EXISTS idx_reg_prod_fecha ON public.registros_produccion (fecha_registro);
CREATE INDEX IF NOT EXISTS idx_reg_prod_lote_codigo_fecha ON public.registros_produccion (lote_id, codigo_registro, fecha_registro DESC);
CREATE INDEX IF NOT EXISTS idx_reg_prod_payload_gin ON public.registros_produccion USING gin (datos_payload);
CREATE UNIQUE INDEX IF NOT EXISTS idx_reg_prod_origen_hash
    ON public.registros_produccion (origen_row_hash)
    WHERE origen_row_hash IS NOT NULL;

ALTER TABLE public.registros_produccion ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Authenticated full access registros_produccion"
    ON public.registros_produccion FOR ALL
    TO authenticated
    USING (true)
    WITH CHECK (true);

-- 4. Vista de Trazabilidad de Producción por Lote y Etapa
CREATE OR REPLACE VIEW public.v_trazabilidad_produccion
WITH (security_invoker = true) AS
SELECT
    l.id AS lote_id,
    l.lote_proveedor,
    l.lote_trazabilidad,
    l.tipo_producto,
    l.estado AS estado_lote,
    c.orden_flujo,
    c.codigo_registro,
    c.nombre AS nombre_registro,
    c.clasificacion,
    c.etapa_proceso,
    rp.id AS registro_id,
    rp.fecha_registro,
    rp.planilla,
    rp.kilos_entrada,
    rp.kilos_salida,
    rp.merma_kg,
    rp.merma_pct,
    rp.total_cajas,
    rp.cumple_norma,
    rp.origen,
    rp.datos_payload,
    rp.created_at
FROM public.lotes_produccion l
JOIN public.registros_produccion rp ON rp.lote_id = l.id
JOIN public.catalogo_registros c ON c.codigo_registro = rp.codigo_registro;

COMMENT ON TABLE public.catalogo_registros IS 'Diccionario maestro de los ~200 formatos INGAMA (Producción, Calidad, PPR, Trazabilidad).';
COMMENT ON TABLE public.lotes_produccion IS 'Tabla eje de trazabilidad por lote de proveedor y lote interno.';
COMMENT ON TABLE public.registros_produccion IS 'Registros transaccionales de Producción (RC.PD.02 a RC.PD.15+) con métricas indexadas y payload JSONB.';
