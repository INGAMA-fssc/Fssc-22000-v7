# 📘 GUÍA MAESTRA DEL PROYECTO — INGAMA FSSC 22000

Sistema Integral de Gestión de Inocuidad, Trazabilidad 360° y Control de Procesos para Planta Agroindustrial.

---

## 1. ¿Qué es el Proyecto INGAMA?

**INGAMA** es una plataforma tecnológica full-stack diseñada para la digitalización, visualización y auditoría en tiempo real de los procesos de planta bajo el esquema internacional de inocuidad alimentaria **FSSC 22000 v6**.

El sistema resuelve tres desafíos críticos de la planta:
1. **Paperless y Centralización**: Reemplaza el manejo de múltiples hojas de cálculo dispersas por un centro de control unificado.
2. **Trazabilidad 360° en Segundos**: Permite rastrear cualquier lote de producción desde la materia prima en campo hasta el producto terminado y comercializado en cuestión de segundos (cumplimiento estricto para auditorías FSSC 22000).
3. **Control Room con Datos Reales**: Monitorea parámetros de calidad (humedad, defectos, mermas, pesos) y producción sin datos simulados, señalando alertas inmediatas ante desvíos de calidad.

---

## 2. Arquitectura del Sistema

El flujo completo de datos opera en 4 capas conectadas:

```mermaid
flowchart TD
    subgraph Origen ["1. Origen de Datos (Planta)"]
        GS["Google Sheets Máster<br/>• RC.CC (Calidad)<br/>• RC.PD (Producción)<br/>• RC.TR (Trazabilidad)<br/>• Balance de Zafra<br/>• Prerrequisitos PPRs"]
    end

    subgraph Backend ["2. Motor de Ingestión y API (Render)"]
        EXT["Extractores Python (backend/src/integrations/)<br/>• Limpieza y normalización de lotes<br/>• Parsing de tablas GViz/HTML/CSV"]
        API["FastAPI REST Server (backend/main.py)<br/>• Endpoints: /api/data/*, /api/sync/*"]
        MEM["Memoria de Cálculos (backend/src/core/memoria_calculos/)<br/>• Archivos estructurados JSON y JS"]
    end

    subgraph CI_CD ["3. Automatización en la Nube"]
        VAPI["Vercel Serverless (api/sync.js)"]
        GHA["GitHub Actions (.github/workflows/sync_data.yml)<br/>• Descarga hojas y actualiza datos"]
    end

    subgraph Frontend ["4. Panel de Control Visual (Vercel)"]
        UI["Dashboard Glassmorphism (index.html)<br/>• 14 Gráficos interactivos (Chart.js)<br/>• Filtros dinámicos por Lote<br/>• Exportación a Word/PDF"]
    end

    GS -->|Consulta HTTP GViz| EXT
    EXT -->|Genera datos| MEM
    MEM --> API
    MEM -->|Carga directa offline/fallback| UI
    API -->|Datos en vivo JSON| UI
    UI -->|Botón Sincronizar| VAPI
    VAPI -->|Dispatch repository event| GHA
    GHA -->|Ejecuta extractores y push a Git| MEM
```

---

## 3. Módulos Funcionales

### A. Módulo de Calidad (RC.CC)
Gestiona los 17 registros de control de calidad de la planta:
* **RC.CC.01 a RC.CC.04**: Recepción de materia prima, pesado y control inicial.
* **RC.CC.05 a RC.CC.10**: Monitoreo en línea de proceso (humedad, defectos visuales, temperatura, calibración).
* **RC.CC.11 a RC.CC.17**: Control de producto terminado, envasado, detección de metales y liberación de lotes.

### B. Módulo de Producción (RC.PD)
Monitorea los rendimientos, flujos y balances de masa:
* **RC.PD.01**: Balance de flujo global de zafra y rendimiento de pelada.
* **RC.PD.02 a RC.PD.09**: Procesamiento diario, registros de tolva, zaranda y mermas.
* **RC.PD.10 a RC.PD.15**: Empaque, producto terminado, rechazos y saldos de almacén.

### C. Módulo de Trazabilidad 360° (RC.TR)
Reconstruye la cadena completa de custodia de un lote activo:
* **RC.TR.01**: Materia prima y proveedores de campo.
* **RC.TR.02**: Procesamiento en planta y rendimiento.
* **RC.TR.03**: Análisis de calidad y liberación de inocuidad.
* **RC.TR.04**: Almacenamiento y despacho.
* **RC.TR.05**: Comercialización y cliente final.

---

## 4. Los 11 Programas de Prerrequisitos FSSC 22000 § 8.2.4 (ISO/TS 22002-1)

El sistema integra y monitorea los 11 Programas de Prerrequisitos (PPRs) normativos:

| Cláusula | Programa de Prerrequisito | Puntos de Control y Requisitos | Google Sheet ID Asociado |
| :--- | :--- | :--- | :--- |
| **8.2.4_a** | **Infraestructuras** | Layout según flujo operacional, separación de áreas por riesgo, acceso controlado. | `1CqMlL6QoA9wGanTfxMO4tuZ5Nm7o_aDC` |
| **8.2.4_b** | **Servicios (Aire, Agua, Energía)** | Aire comprimido sin contaminantes, agua potable/no potable segregadas, efluentes. | `1Lw-ijZ_-tX3ev-T1iDFbsrpP5mzjbmAv` |
| **8.2.4_c** | **Control de Plagas y Residuos** | Monitoreo de 45 trampas de roedores (26 áreas), 13 de insectos (7 áreas), 2 de aves (§ 8.2.7). | `1KC_7lW_0bVC50n_SO1tp2ja65GGhEJl8` |
| **8.2.4_d** | **Idoneidad y Mantenimiento** | Calibración periódica de balanzas/termómetros, mantenimiento preventivo y correctivo. | `1n9ylyLGgUFhYKalgMgv_b6RESMAw8DMX` |
| **8.2.4_e** | **Gestión de Proveedores** | Evaluación continua, certificados de conformidad de materias primas e insumos. | `1u-4TuZshjuxdYpCzeEpQLOI68bN_HvnM` |
| **8.2.4_f** | **Materiales Comprados** | Especificación técnica, certificados de análisis y almacenamiento seguro. | `1UaVEp4FGgVTCDPAVJCjK8s7yMHOG_NzS` |
| **8.2.4_g** | **Prevención Contaminación Cruzada** | Segregación física, flujos unidireccionales, validación de limpieza de líneas. | `1T6PNKk6TBl3cmxpguVMTzeEW7_xM_rfN` |
| **8.2.4_h** | **Sanitización** | Procedimientos POES validados, concentraciones químicas y frecuencias de lavado. | `1mtlAM2ScbzRYjNUA3so7ltkkQSUAWfZJ` |
| **8.2.4_i** | **Higiene del Personal** | Capacitación HACCP/BPM, indumentaria adecuada, control de salud e higiene. | `1RVvVPejRZSonvtkfLkFueuZq-diFXKYp` |
| **8.2.4_j** | **Información del Producto** | Rotulado, declaraciones de alérgenos, codificación de trazabilidad lote a lote. | `1s9RTgG0474_ig4K0VBWu_wFtih9kKBCw` |
| **8.2.4_k** | **Transporte y Almacenamiento** | Condiciones de transporte, protección contra adulteración (Food Defense § 8.2.4). | `1SGCMllVypdEb7EUtY3-BlG6BKA8VQAVs` |

---

## 5. Reglas de Negocio Clave

### 1. Principio de Veracidad de Datos Reales (Cero Datos Inventados)
Si una hoja de cálculo no contiene información registrada para un lote o fecha, el sistema presenta explícitamente `N/A` o guión (`-`). Jamás se simulan números para llenar gráficos en auditorías oficiales.

### 2. Regla de Fechas de Trazabilidad (Días Hábiles sin Domingos)
Para calcular fechas proyectadas de entrega o vencimiento en `RC.TR.02`, la función `addBusinessDays(startDate, days)` suma exclusivamente días laborables (lunes a sábado), saltando automáticamente los días domingo:

$$\text{Fecha Final} = \text{Fecha Inicial} + n \text{ días laborables} \quad (\text{domingos excluidos})$$

---

## 6. Requisitos Técnicos y Entorno de Ejecución

| Componente | Especificación Mínima | Recomendado |
| :--- | :--- | :--- |
| **Python** | 3.11+ | Python 3.12 (utilizado en Render y GitHub Actions) |
| **Dependencias** | `fastapi`, `uvicorn`, `requests`, `gspread`, `openpyxl` | Ver [backend/reqs.txt](file:///c:/ANTIGRAVITY\INGAMA\backend\reqs.txt) |
| **Node.js** | 18+ (para funciones serverless en Vercel) | Node 20 LTS |
| **Navegador** | Chrome / Edge / Firefox modernos con soporte ES6 | 100% responsive con soporte Glassmorphism |
| **Servidores** | Render.com (Backend Web Service) + Vercel (Frontend SPA) | Integración continua con GitHub Actions |

---

## 7. Estructura Oficial del Repositorio

```text
c:\ANTIGRAVITY\INGAMA\
├── index.html            # Dashboard Frontend principal (SPA)
├── package.json          # Metadatos del frontend para Vercel
├── vercel.json           # Ruteo y proxy de APIs hacia Render
├── render.yaml           # Especificación de despliegue de FastAPI en Render
├── requirements.txt      # Dependencias raíz de Python
├── .gitignore            # Exclusión estricta de temporales y entornos
├── .vercelignore         # Archivos ignorados por Vercel
│
├── api/                  # Serverless function en Vercel (sync.js)
├── backend/              # Servidor FastAPI, extractores y memoria de datos
│   ├── main.py           # Punto de entrada de la API
│   ├── reqs.txt          # Dependencias de Python del backend
│   └── src/
│       ├── core/         # Memoria de cálculos y reglas
│       └── integrations/ # Extractores de Google Sheets (RC.CC, RC.PD, RC.TR)
├── planta-app/           # PWA Móvil independiente para encargados de planta (ingama-planta.vercel.app)
│   ├── index.html        # App quirúrgica (RC.PD.01, 03, 05, 07 + Trazabilidad + Firma Táctil + Offline)
│   ├── api/sync-drive.js # Proxy Serverless hacia Google Apps Script (Datos Producción 2027)
│   └── google-apps-script-2027.gs # Script unificado para Google Drive (01, 03, 05, 07 + Firmas)
├── supabase/migrations/  # Esquema PostgreSQL escalable (catalogo_registros, lotes, registros, usuarios_planta)
├── deploy/               # Scripts operativos de despliegue y actualización (.cmd, .ps1)
├── docs/                 # Documentación maestra y manuales del proyecto
│   ├── GUIA_PROYECTO.md               # Esta Guía Maestra
│   ├── GUIA_PLANTA_APP_Y_SUPABASE.md  # Especificación completa de INGAMA Planta, Fórmulas, Firmas y Supabase
│   ├── ESPECIFICACION_ESQUEMAS_REGISTROS.md # Especificación de registros y matrices PPRO/PCC
│   ├── REGLAS_Y_CONFIGURACION.md      # Reglas de desarrollo, commits y configuración
│   ├── AGENTS.md                      # Directivas para Asistentes e IAs
│   └── informes_historicos/           # Archivos e informes previos archivados
└── temp/                 # CARPETA ÚNICA DE TEMPORALES Y PRUEBAS (Ignorada por Git)
```
