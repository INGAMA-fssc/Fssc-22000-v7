@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo =========================================================
echo   INGAMA FSSC 22000 v6 - ACTUALIZADOR AUTOMÁTICO
echo =========================================================
echo.

set "ROOT=%~dp0..\"

echo [1/3] Ejecutando Extractores de Google Drive...
"%ROOT%.venv\Scripts\python.exe" "%ROOT%backend\src\integrations\extractor_registros_produccion_rc_pd.py"
"%ROOT%.venv\Scripts\python.exe" "%ROOT%backend\src\integrations\extractor_registros_calidad_rc_cc.py" build-dashboard
"%ROOT%.venv\Scripts\python.exe" "%ROOT%backend\src\integrations\extractor_trazabilidad_lotes_rc_tr.py"

echo [2/3] Ejecutando Motor Unificador de Tendencias y Normas...
"%ROOT%.venv\Scripts\python.exe" "%ROOT%backend\src\core\reports\unificador_tendencias_reportes.py"

echo [3/3] Inyectando datos calculados en HTML...
"%ROOT%.venv\Scripts\python.exe" "%ROOT%deploy\inyector_tendencias_html.py"

echo.
echo =========================================================
echo  ✅ ÉXITO: Dashboard INGAMA actualizado correctamente.
echo  Por favor refresca tu navegador con Ctrl + F5.
echo =========================================================
exit /b 0
