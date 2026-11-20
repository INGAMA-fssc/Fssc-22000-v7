# ⚙️ REGLAS DE DESARROLLO, POLÍTICAS Y CONFIGURACIÓN — INGAMA

Este documento establece las políticas obligatorias de trabajo, configuración técnica, estándares de commits y continuidad operativa para cualquier desarrollador, asistente de IA o colaborador en el repositorio INGAMA.

---

## 🚨 REGLA DE ORO: POLÍTICA DE ARCHIVOS TEMPORALES Y USO DE `temp/`

> [!IMPORTANT]
> **QUEDA TERMINANTEMENTE PROHIBIDO CREAR ARCHIVOS TEMPORALES, LOGS O SCRIPTS SUELTOS EN LA RAÍZ DEL PROYECTO.**
> La raíz del proyecto (`c:\ANTIGRAVITY\INGAMA\`) debe contener **únicamente los 7 archivos del sistema**:
> `index.html`, `package.json`, `vercel.json`, `render.yaml`, `requirements.txt`, `.gitignore` y `.vercelignore`.

### ¿Dónde va todo lo temporal, de prueba o borrador?
Todo archivo transitorio o de soporte **DEBE crearse obligatoriamente dentro de la carpeta [temp/](file:///c:/ANTIGRAVITY/INGAMA/temp/)**:
1. **Scripts de prueba o experimento**: Scripts `test_*.py`, `debug_*.py`, `patch_*.py`, `gen_v*.py`.
2. **Volcados de datos y diagnósticos**: Archivos `.txt`, `.json`, `.csv`, `.log`, `.html` generados para inspeccionar datos.
3. **Borradores de documentos o propuestas**: Archivos `.docx`, `.xlsx` generados para revisión intermedia.

### Comportamiento de Git con `temp/`
En [.gitignore](file:///c:/ANTIGRAVITY/INGAMA/.gitignore) está configurada la regla:
```gitignore
temp/*
!temp/.gitkeep
!temp/README.md
```
Esto garantiza que **nada de lo que se cree dentro de `temp/` contaminará el historial de Git ni el repositorio en la nube**.

---

## 🤖 DIRECTIVAS PARA ASISTENTES Y AGENTES DE IA

Cualquier asistente de IA (Antigravity, Gemini, Claude, Cursor, Copilot) debe seguir las directivas estipuladas en [docs/AGENTS.md](file:///c:/ANTIGRAVITY/INGAMA/docs/AGENTS.md):
1. **Nunca crear archivos en la raíz**. Usar siempre `temp/`.
2. **No tocar ni editar `.venv/`**.
3. **No simular datos ficticios**. Si falta un dato en Google Sheets, presentar `N/A` o guión (`-`).
4. **Validar antes de hacer cambios**: Si se modifica un extractor o ruta de la API, probar la importación con Python antes de dar por cerrada la tarea.

---

## 🛡️ REGLA 2: ARCHIVOS Y CARPETAS INTOCABLES

1. **`.venv/` (Entorno Virtual de Python)**:
   * Es la caja de herramientas interna de la máquina local.
   * **NUNCA** editar archivos dentro de `.venv/Lib/site-packages/`.
   * **NUNCA** intentar versionar o subir `.venv/` a Git.
2. **Memoria de Cálculos en Producción**:
   * Los archivos `backend/src/core/memoria_calculos/*.json` y `*.js` son generados automáticamente por los extractores. No deben editarse a mano salvo emergencias justificadas.
3. **Estructura Base del Dashboard**:
   * `index.html` es una aplicación SPA completa (~850 KB). Cualquier cambio debe ser probado localmente antes de hacer commit.

---

## ☁️ REGLA 3: CONFIGURACIÓN DE SERVIDORES Y VARIABLES DE ENTORNO

Para garantizar la seguridad del proyecto, **ninguna clave privada o token secreto se guarda en los archivos del código fuente**. Se configuran en la nube:

### 1. Vercel (Frontend & Serverless API)
* **Función**: Despliega `index.html` y ejecuta la función serverless [api/sync.js](file:///c:/ANTIGRAVITY/INGAMA/api/sync.js).
* **Variable de Entorno Obligatoria**:
  * `GITHUB_PAT`: Token de acceso personal de GitHub con permisos de escritura en el repositorio para disparar el flujo de sincronización automática.
* **Archivo de Configuración**: [vercel.json](file:///c:/ANTIGRAVITY/INGAMA/vercel.json) redirige las llamadas `/api/*` hacia el servidor backend en Render.

### 2. Render.com (Backend API)
* **Función**: Ejecuta el servidor FastAPI con Uvicorn en Python 3.12.
* **Variable de Entorno**:
  * `SYNC_TOKEN`: Clave de seguridad para autorizar sincronizaciones manuales desde endpoints POST.
* **Comandos de Inicio ([render.yaml](file:///c:/ANTIGRAVITY/INGAMA/render.yaml))**:
  * `buildCommand: pip install -r backend/reqs.txt`
  * `startCommand: uvicorn backend.main:app --host 0.0.0.0 --port $PORT`

### 3. GitHub Actions (Sincronización en la Nube)
* **Archivo**: [.github/workflows/sync_data.yml](file:///c:/ANTIGRAVITY/INGAMA/.github/workflows/sync_data.yml)
* **Disparador**: Evento `repository_dispatch` de tipo `sync_data`.
* **Acción**: Ejecuta los extractores de Python, extrae los datos de Google Sheets y hace `git commit` y `git push` automáticamente de la memoria de cálculos.

---

## 🔄 REGLA 4: PROCEDIMIENTO PARA ACTUALIZAR DATOS MANUALMENTE

Cuando se registran nuevos lotes o datos en Google Sheets y se requiere actualizar la memoria local:

```powershell
# Opción 1: Ejecutar el script automatizado (recomendado en Windows)
.\deploy\ACTUALIZAR_DASHBOARD.cmd

# Opción 2: Ejecutar los extractores directamente con Python
python backend/src/integrations/extractor_registros_produccion_rc_pd.py
python backend/src/integrations/extractor_registros_calidad_rc_cc.py build-dashboard
python backend/src/integrations/extractor_trazabilidad_lotes_rc_tr.py
python backend/src/integrations/extractor_balance_flujo_zafra.py
```

### Scripts Auxiliares en `deploy/`:
* **`ACTUALIZAR_DASHBOARD.cmd` / `.ps1`**: Ejecuta secuencialmente los extractores de Producción, Calidad y Trazabilidad, regenera las tendencias e inyecta los datos actualizados.
* **`FIJAR_VENV.ps1`**: Asocia y activa el entorno virtual `.venv` local para scripts de terminal en Windows.
* **`inyector_tendencias_html.py`**: Actualiza dinámicamente los bloques de tendencias en `index.html`.

---

## 💻 REGLA 5: CONTINUIDAD OPERATIVA Y TRABAJO EN OTRA COMPUTADORA

Si necesitas continuar el trabajo desde otra computadora:

1. **Instalar Git y VS Code** (o Antigravity).
2. **Clonar el repositorio**:
   ```bash
   git clone https://github.com/moronever21-dot/INGAMA.git
   cd INGAMA
   ```
3. **Crear y activar el entorno virtual de Python**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. **Flujo de sincronización de código**:
   * Antes de empezar a trabajar: `git pull origin main`
   * Al terminar cambios: `git add .`, `git commit -m "..."`, `git push origin main`
   * *Nota*: Si trabajas en carpetas sincronizadas en la nube (como OneDrive), asegúrate de que Git sea la fuente de verdad para evitar conflictos de sobrescritura simultánea.

---

## 📝 REGLA 6: GUÍA ESTÁNDAR DE COMMITS EN GIT

Para mantener un historial limpio, claro y fácil de auditar:

### Estructura Recomendada:
```text
tipo: alcance breve

descripción concreta del cambio
```

### Tipos Permitidos:
* **`feat:`** Nueva funcionalidad o nuevo módulo/lote implementado.
* **`fix:`** Corrección de bugs, fórmulas o visualización.
* **`refactor:`** Mejora interna del código sin cambiar el resultado visual o funcional.
* **`chore:`** Tareas de mantenimiento, limpieza de archivos o dependencias.
* **`docs:`** Actualizaciones de documentación o manuales.

### Plantillas por Tipo de Cambio:

#### 1. Cambio en Módulo de Calidad (RC.CC)
```text
fix: RC.CC.05 ajustar cálculo de humedad en cilindros

- actualiza parser en backend/src/integrations/extractor_registros_calidad_rc_cc.py
- regenera memoria de cálculos datos_generados_calidad_rc_cc.json
- ajusta visualización en index.html
```

#### 2. Cambio en Módulo de Producción (RC.PD)
```text
feat: RC.PD.10 incluir campo de cajas exportadas por lote

- actualiza extracción en extractor_registros_produccion_rc_pd.py
- regenera metadatos_lotes_produccion.json
```

#### 3. Cambio de Interfaz o Estilos
```text
fix: dashboard corregir alineación de tarjetas de trazabilidad 360

- ajusta reglas CSS en index.html
- mantiene layout glassmorphism responsive
```

#### 4. Mantenimiento y Documentación
```text
chore: limpieza de archivos temporales y actualización de guías oficiales
```
