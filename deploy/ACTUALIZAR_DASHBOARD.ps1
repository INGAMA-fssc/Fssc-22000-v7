# =========================================================
#   INGAMA FSSC 22000 v6 - ACTUALIZADOR AUTOMÁTICO POWERSHELL
# =========================================================

$ErrorActionPreference = "Stop"
$Root = Resolve-Path "$PSScriptRoot\.."
$Python = "$Root\.venv\Scripts\python.exe"

Write-Host "=========================================================" -ForegroundColor Cyan
Write-Host "  INGAMA FSSC 22000 v6 - ACTUALIZACIÓN AUTOMÁTICA" -ForegroundColor Cyan
Write-Host "=========================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/3] Ejecutando Extractores de Google Drive..." -ForegroundColor Yellow
& $Python "$Root\backend\src\integrations\extractor_registros_produccion_rc_pd.py"
& $Python "$Root\backend\src\integrations\extractor_registros_calidad_rc_cc.py" build-dashboard
& $Python "$Root\backend\src\integrations\extractor_trazabilidad_lotes_rc_tr.py"

Write-Host "[2/3] Ejecutando Motor Unificador de Tendencias y Normas FSSC 22000..." -ForegroundColor Yellow
& $Python "$Root\backend\src\core\reports\unificador_tendencias_reportes.py"

Write-Host "[3/3] Inyectando datos calculados en index.html..." -ForegroundColor Yellow
& $Python "$Root\deploy\inyector_tendencias_html.py"

Write-Host ""
Write-Host "=========================================================" -ForegroundColor Green
Write-Host "  ✅ ÉXITO: Dashboard INGAMA actualizado correctamente." -ForegroundColor Green
Write-Host "  Por favor refresca tu navegador con Ctrl + F5." -ForegroundColor Green
Write-Host "=========================================================" -ForegroundColor Green
