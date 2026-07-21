Set-Location $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

Write-Host "[1/5] Actualizando Produccion..." -ForegroundColor Cyan
Push-Location "Produccion"
& $python "scrape_produccion.py"
if ($LASTEXITCODE -ne 0) {
    Pop-Location
    throw "Fallo al actualizar Produccion"
}

& $python "scrape_trazabilidad.py"
if ($LASTEXITCODE -ne 0) {
    Pop-Location
    throw "Fallo al actualizar Trazabilidad 360"
}
Pop-Location

Write-Host "[2/5] Actualizando Calidad (PPRo)..." -ForegroundColor Cyan
Push-Location "PPRo"
& $python "scrape_quality.py" build-dashboard
if ($LASTEXITCODE -ne 0) {
    Pop-Location
    throw "Fallo al actualizar Calidad"
}
Pop-Location

Write-Host "[3/5] Actualizando PPRo (Prerrequisitos)..." -ForegroundColor Cyan
Push-Location "PPRo"
& $python "scrape_ppr.py"
if ($LASTEXITCODE -ne 0) {
    Pop-Location
    throw "Fallo al actualizar PPR"
}
Pop-Location

Write-Host "[4/5] Sincronizando base de datos SQLite (ingama.db)..." -ForegroundColor Cyan
& $python "sync_sqlite.py"
if ($LASTEXITCODE -ne 0) {
    throw "Fallo al actualizar base de datos SQLite"
}

Write-Host "[5/5] Inyectando datos estaticos en HTML..." -ForegroundColor Cyan
& $python "regen_static_agg.py"
if ($LASTEXITCODE -ne 0) {
    throw "Fallo al inyectar datos estaticos en HTML"
}

Write-Host "OK: dashboard actualizado (calidad + produccion + PPR + SQLite + Estatico)." -ForegroundColor Green
Write-Host "Refresca el navegador con Ctrl+F5 o recarga la pagina para ver los ultimos datos." -ForegroundColor Yellow

