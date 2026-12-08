CREATE OR REPLACE FUNCTION public.listar_personal_sgia()
RETURNS TABLE (
  nombre text,
  area text,
  rol text,
  registros_permitidos text[],
  puede_ver_dashboard boolean,
  activo boolean
)
LANGUAGE sql
SECURITY DEFINER
SET search_path = public
AS $$
  SELECT nombre, area, rol, registros_permitidos, puede_ver_dashboard, activo
  FROM public.usuarios_planta
  ORDER BY rol ASC, nombre ASC;
$$;

GRANT EXECUTE ON FUNCTION public.listar_personal_sgia() TO anon, authenticated;
