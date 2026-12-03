-- =====================================================================
-- MIGRACIÓN: Tabla de Usuarios y Permisos por Área / Registro (RBAC)
-- Lista para asignar correos exclusivos y restringir registros por área
-- =====================================================================

CREATE TABLE IF NOT EXISTS public.usuarios_planta (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    auth_user_id uuid UNIQUE,
    email text NOT NULL UNIQUE,
    nombre text NOT NULL,
    area text NOT NULL DEFAULT 'PRODUCCION',
    rol text NOT NULL DEFAULT 'OPERADOR' CHECK (rol IN ('OPERADOR', 'SUPERVISOR', 'ADMIN')),
    registros_permitidos text[] NOT NULL DEFAULT ARRAY[]::text[],
    puede_ver_dashboard boolean NOT NULL DEFAULT false,
    activo boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_usuarios_planta_email ON public.usuarios_planta (email);
CREATE INDEX IF NOT EXISTS idx_usuarios_planta_area ON public.usuarios_planta (area);

ALTER TABLE public.usuarios_planta ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users read own profile"
    ON public.usuarios_planta FOR SELECT
    TO authenticated
    USING (auth.uid() = auth_user_id);

COMMENT ON TABLE public.usuarios_planta IS 'Control de acceso por correo, área y lista exacta de registros permitidos (ej. RC.PD.01, RC.PD.03).';
