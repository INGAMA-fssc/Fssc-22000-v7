@echo off
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%"

echo [1/5] Actualizando Produccion...
pushd "Produccion"
"%ROOT%.venv\Scripts\python.exe" "scrape_produccion.py"
if errorlevel 1 (
  popd
  echo ERROR: fallo al actualizar Produccion.
  exit /b 1
)
popd

echo [2/5] Actualizando Calidad (PPRo)...
pushd "PPRo"
"%ROOT%.venv\Scripts\python.exe" "scrape_quality.py" build-dashboard
if errorlevel 1 (
  popd
  echo ERROR: fallo al actualizar Calidad.
  exit /b 1
)
popd

echo [3/5] Actualizando PPRo (Prerrequisitos)...
pushd "PPRo"
"%ROOT%.venv\Scripts\python.exe" "scrape_ppr.py"
if errorlevel 1 (
  popd
  echo ERROR: fallo al actualizar PPR.
  exit /b 1
)
popd

echo [4/5] Sincronizando base de datos SQLite (ingama.db)...
"%ROOT%.venv\Scripts\python.exe" "sync_sqlite.py"
if errorlevel 1 (
  echo ERROR: fallo al actualizar base de datos SQLite.
  exit /b 1
)

echo [5/5] Inyectando datos estaticos en HTML...
"%ROOT%.venv\Scripts\python.exe" "regen_static_agg.py"
if errorlevel 1 (
  echo ERROR: fallo al inyectar datos estaticos.
  exit /b 1
)

echo.
echo OK: dashboard actualizado (calidad + produccion + PPR + SQLite + Estatico).
echo Refresca el navegador con Ctrl+F5.
exit /b 0

