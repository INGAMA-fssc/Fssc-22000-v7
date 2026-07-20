# 📖 GUÍA OFICIAL DE ARQUITECTURA POR CAPAS ESTÁNDAR - INGAMA FSSC 22000

Este documento detalla la estructura oficial de nivel empresarial del proyecto.

---

## 🏛️ 1. ARCHIVOS PRINCIPALES EN LA RAÍZ

* **`index.html`**: 🌐 **Frontend Live Entrypoint**: Página principal estática optimizada para despliegue en Render y Vercel.
* **`INGAMA_Dashboar Oficial.html`**: 📄 **Respaldo Oficial del Dashboard**: Réplica de seguridad idéntica a `index.html`.
* **`sheets_config.py`**: 🔑 **Mapa Maestro de IDs**: Mapeo centralizado de los 32 IDs de Google Drive (`RC.PD.01-13` y `RC.CC.01-17`).
* **`regen_static_agg.py`**: ⚡ **Inyector de Capa Frontend**: Lee desde `frontend/` e inyecta los agregados en HTML.
* **`GUIA_PROYECTO.md`**: 📖 **Guía Oficial de Arquitectura por Capas**.

---

## ⚙️ 2. CAPA BACKEND (`backend/`)

Contiene la API REST, modelos de datos, servicios matemáticos y extractores de Google Drive:

* **`backend/main.py`**: Servidor API REST FastAPI.
* **`backend/models.py`**: Modelos de datos Pydantic.
* **`backend/database.py`**: Conexión a Base de Datos / SQLAlchemy.
* **`backend/services/`**:
  * **`produccion_service.py`**: Fórmulas matemáticas RC.PD (rendimiento pelada, mermas de cáscara, evaporación PCC-01, embalado).
  * **`calidad_service.py`**: Fórmulas de inocuidad FSSC 22000 (% Humedad, % Ombligo, % Lonas 1 y 2, Defectos Cualitativos).
  * **`tendencias_service.py`**: Motor unificador máster de tendencias.
* **`backend/extractors/`**:
  * Extractores Python de Google Drive (`scrape_produccion.py`, `scrape_trazabilidad.py`, `scrape_quality.py`, `scrape_ppr.py`).

---

## 🎨 3. CAPA FRONTEND (`frontend/`)

Contiene las bases de datos de tendencias y trazabilidad listas para consumo en la web:

* `frontend/datos_generados_calidad_rc_cc.json` / `.js`
* `frontend/datos_generados_produccion_rc_pd.json` / `.js`
* `frontend/datos_generados_trazabilidad_lotes.json` / `.js`
* `frontend/metadatos_planta_calidad.json` / `.js`
* `frontend/datos_generados_prerrequisitos_ppro.json` / `.js`
* `frontend/datos_generados_residuos_planta.json` / `.js`
* `frontend/resumen_kpis_produccion.json` / `.js`

---

## 📜 4. CAPA NORMATIVA Y AUDITORÍA FSSC 22000 (`fssc22000_normativa/`)

Almacena los informes del sistema en Word (`.docx`) y Markdown (`.md`) para auditorías FSSC 22000.

---

## 🚀 5. CAPA DE DESPLIEGUE Y OPERACIONES

Archivos de soporte para despliegue en la nube (`requirements.txt`, `render.yaml`, `vercel.json`, `ingama.db`, `ACTUALIZAR_DASHBOARD.ps1`).
