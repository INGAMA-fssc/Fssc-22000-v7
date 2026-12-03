-- =====================================================================
-- MIGRACIÓN: Políticas RLS para acceso desde la App Web / API (MVP)
-- Permite lectura del catálogo/lotes y captura diaria en registros_produccion
-- =====================================================================

CREATE POLICY "Anon read catalogo_registros"
    ON public.catalogo_registros FOR SELECT
    TO anon
    USING (true);

CREATE POLICY "Anon read lotes_produccion"
    ON public.lotes_produccion FOR SELECT
    TO anon
    USING (true);

CREATE POLICY "Anon insert update lotes_produccion"
    ON public.lotes_produccion FOR INSERT
    TO anon
    WITH CHECK (true);

CREATE POLICY "Anon full access registros_produccion"
    ON public.registros_produccion FOR ALL
    TO anon
    USING (true)
    WITH CHECK (true);
