@echo off
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%"

echo [1/3] Actualizando Calidad (PPRo)...
pushd "PPRo"
"%ROOT%backend\.venv\Scripts\python.exe" "scrape_quality.py" build-dashboard
if errorlevel 1 (
  popd
  echo ERROR: fallo al actualizar Calidad.
  exit /b 1
)
popd

echo [2/3] Actualizando Produccion...
pushd "Produccion"
"%ROOT%backend\.venv\Scripts\python.exe" "scrape_produccion.py"
if errorlevel 1 (
  popd
  echo ERROR: fallo al actualizar Produccion.
  exit /b 1
)
popd

echo [3/3] Actualizando PPR (graficos prerrequisitos)...
pushd "PPR"
"%ROOT%backend\.venv\Scripts\python.exe" "generar_ppr_charts.py"
if errorlevel 1 (
  popd
  echo ERROR: fallo al actualizar PPR.
  exit /b 1
)
popd

echo [4/4] Sincronizando base de datos SQLite (ingama.db)...
"%ROOT%backend\.venv\Scripts\python.exe" "sync_sqlite.py"
if errorlevel 1 (
  echo ERROR: fallo al actualizar base de datos SQLite.
  exit /b 1
)

echo.
echo OK: dashboard actualizado (calidad + produccion + PPR + SQLite).
echo Refresca el navegador con Ctrl+F5.
exit /b 0
