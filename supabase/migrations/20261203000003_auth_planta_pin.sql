-- =====================================================================
-- MIGRACIÓN: Acceso con Correo + Código (PIN) para App Web de Planta
-- =====================================================================

ALTER TABLE public.usuarios_planta
    ADD COLUMN IF NOT EXISTS codigo_hash text;

-- Función RPC segura para iniciar sesión por correo + código sin exponer hashes
CREATE OR REPLACE FUNCTION public.login_planta(p_email text, p_codigo text)
RETURNS jsonb
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
DECLARE
    v_user record;
    v_hash text;
BEGIN
    v_hash := encode(sha256((trim(p_codigo) || ':ingama_salt_2026')::bytea), 'hex');

    SELECT id, email, nombre, area, rol, registros_permitidos, puede_ver_dashboard
      INTO v_user
      FROM public.usuarios_planta
     WHERE lower(email) = lower(trim(p_email))
       AND codigo_hash = v_hash
       AND activo = true
     LIMIT 1;

    IF NOT FOUND THEN
        RETURN jsonb_build_object('ok', false, 'error', 'Correo o código de acceso incorrecto.');
    END IF;

    RETURN jsonb_build_object(
        'ok', true,
        'id', v_user.id,
        'email', v_user.email,
        'nombre', v_user.nombre,
        'area', v_user.area,
        'rol', v_user.rol,
        'registros_permitidos', v_user.registros_permitidos
    );
END;
$$;

GRANT EXECUTE ON FUNCTION public.login_planta(text, text) TO anon, authenticated;

-- Actualizar nombre real de RC.PD.07 en catálogo
UPDATE public.catalogo_registros
   SET nombre = 'Ingreso y Salida de MPSC a Sancochado',
       updated_at = now()
 WHERE codigo_registro = 'RC.PD.07';

-- Registrar encargado de prueba: Elmo F. Espinoza Trujillo (RC.PD.01, 03, 05, 07)
INSERT INTO public.usuarios_planta
  (email, nombre, area, rol, registros_permitidos, puede_ver_dashboard, codigo_hash)
VALUES
  (
    'ingamaproduccion@gmail.com',
    'Elmo F. Espinoza Trujillo',
    'PRODUCCION',
    'OPERADOR',
    ARRAY['RC.PD.01', 'RC.PD.03', 'RC.PD.05', 'RC.PD.07'],
    false,
    encode(sha256(('ELMO-2026:ingama_salt_2026')::bytea), 'hex')
  ),
  (
    'ingamafssc@gmail.com',
    'Administrador INGAMA',
    'DIRECCION',
    'ADMIN',
    ARRAY['*'],
    true,
    encode(sha256(('INGAMA-ADMIN:ingama_salt_2026')::bytea), 'hex')
  )
ON CONFLICT (email) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  area = EXCLUDED.area,
  rol = EXCLUDED.rol,
  registros_permitidos = EXCLUDED.registros_permitidos,
  codigo_hash = EXCLUDED.codigo_hash,
  activo = true,
  updated_at = now();
