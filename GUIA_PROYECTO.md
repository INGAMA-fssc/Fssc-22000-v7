# 📖 GUÍA COMPLETA DE ARQUITECTURA - SISTEMA INGAMA FSSC 22000

Este documento detalla la estructura oficial, organización del proyecto y la función de cada archivo fundamental.

---

## 🏛️ 1. ARCHIVOS PRINCIPALES EN LA RAÍZ

* **`index.html`**: 🌐 **Página Principal Live**: Frontend estático optimizado para despliegue en Render y Vercel. Contiene la interfaz gráfica del Dashboard, Control Operacional y Trazabilidad 360°.
* **`INGAMA_Dashboar Oficial.html`**: 📄 **Respaldo Oficial**: Réplica idéntica de `index.html` para pruebas de seguridad.
* **`sheets_config.py`**: 🔑 **Diccionario Maestro de Google Sheet IDs**: Mapeo centralizado de los 32 IDs de Google Drive (`RC.PD.01-13` y `RC.CC.01-17`).
* **`regen_static_agg.py`**: ⚡ **Inyector de Datos Estáticos**: Lee las bases de datos JSON e inyecta las variables globales en los HTMLs.
* **`sync_sqlite.py`**: 🗄️ **Motor de Base de Datos Local**: Sincroniza los datos JSON generados con una base de datos local SQLite (`ingama.db`).
* **`vercel.json`**: 🚀 **Configuración Render / Vercel**: Reglas de compilación y enrutamiento estático.
* **`GUIA_PROYECTO.md`**: 📖 **Guía Oficial de Arquitectura del Sistema**.

---

## ⚙️ 2. CARPETA `backend/` (Servicios, API y Extractores)

Contiene toda la lógica de servidor en Python:

* **`backend/main.py`**: Servidor API REST en FastAPI.
* **`backend/models.py`**: Modelos de datos Pydantic.
* **`backend/services/`**:
  * **`produccion_service.py`**: Motor de cálculos automáticos de rendimiento pelada, mermas de cáscara, evaporación PCC-01 y embalado PT.
  * **`calidad_service.py`**: Motor de evaluación de inocuidad FSSC 22000 (Humedad, Ombligo, Lonas, Defectos Cualitativos).
* **`backend/extractors/`**:
  * **`scrape_produccion.py`**: Extractor de registros de producción.
  * **`scrape_trazabilidad.py`**: Extractor de informes de trazabilidad 360°.
  * **`scrape_quality.py`**: Extractor de registros de calidad.
  * **`scrape_ppr.py`**: Extractor de prerrequisitos de inocuidad.

---

## 📂 3. CARPETAS DE DATOS Y FRONTEND (`Produccion/`, `PPRo/`, `TRAZABILIDAD/`)

* **`Produccion/`**: Contiene `trazabilidad_lote_generated.json` & `.js` (datos de los 21 lotes) y `produccion_aggregates_generated.json` & `.js`.
* **`PPRo/`**: Contiene `aggregates_by_tab_generated.json` & `.js` (control operacional y calidad) y `dashboard_meta_generated.json` & `.js`.
* **`TRAZABILIDAD/`**: Contiene plantillas de Google Apps Script (`RC_PD_Sidebar.html` y `RC_PD_Panel.gs`).
* **`documentacion/`**: Manuales, reportes Word y documentación del proyecto.
