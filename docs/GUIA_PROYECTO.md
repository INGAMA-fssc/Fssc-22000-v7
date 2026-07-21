# 🧠 GUÍA COMPLETA DE ARQUITECTURA Y MANUAL DEL FUTURO - INGAMA FSSC 22000 v6

Este documento constituye la **Guía Maestra Técnica y Operativa** para el desarrollo, mantenimiento y escalado del sistema INGAMA.

---

## 🏛️ 1. ESTRUCTURA GENERAL DEL PROYECTO (ARQUITECTURA ÉLITE)

```
c:\ANTIGRAVITY\INGAMA\
│
├── index.html                                  # 🌐 Interfaz visual principal (Render / Vercel Live Entrypoint)
├── INGAMA_Dashboar Oficial.html                # 📄 Respaldo oficial del Dashboard
│
├── backend/                                    # ⚙️ MOTOR DE DATOS, APIS Y LÓGICA DE NEGOCIO
│   └── src/
│       ├── api/                                # Rutas, endpoints y controladores web
│       │   └── main.py                         # FastAPI REST API (`/api/lotes`, `/api/lote/{lote_id}`)
│       ├── core/                               # 🧠 EL CORAZÓN: LÓGICA Y CÁLCULOS
│       │   ├── calculos/                       # 📊 Fórmulas puras, algoritmos y DATOS GENERADOS
│       │   │   ├── calculos_rendimientos_produccion_rc_pd.py  # Algoritmos de pelada %, mermas
│       │   │   ├── datos_generados_calidad_rc_cc.json / .js
│       │   │   ├── datos_generados_produccion_rc_pd.json / .js
│       │   │   ├── datos_generados_trazabilidad_lotes.json / .js
│       │   │   ├── metadatos_planta_calidad.json / .js
│       │   │   ├── datos_generados_prerrequisitos_ppro.json / .js
│       │   │   ├── datos_generados_residuos_planta.json / .js
│       │   │   └── resumen_kpis_produccion.json / .js
│       │   ├── rules/                          # Reglas FSSC 22000 y validaciones de calidad
│       │   │   └── reglas_inocuidad_calidad_rc_cc.py         # Humedad <= 23%, Ombligo < 2%, Lonas < 3%
│       │   └── reports/                        # Agregadores máster y métricas
│       │       └── unificador_tendencias_reportes.py         # Unificador máster de tendencias
│       ├── models/                             # Esquemas de base de datos Pydantic
│       │   └── models.py                       # Schemas de respuesta REST
│       └── integrations/                       # Extractores de Google Drive API y conectores
│           ├── configuracion_ids_google_sheets.py            # Mapa Maestro de 32 IDs de Google Drive
│           ├── extractor_registros_produccion_rc_pd.py       # Extractor RC.PD.01-13
│           ├── extractor_registros_calidad_rc_cc.py          # Extractor RC.CC.01-17
│           ├── extractor_trazabilidad_lotes_rc_tr.py          # Extractor Trazabilidad 21 Lotes
│           └── extractor_prerrequisitos_inocuidad_ppro.py    # Extractor POES, Metales y Trampas
│
├── deploy/                                     # 🚀 CONFIGURACIÓN DE DESPLIEGUE Y OPERACIONES
│   ├── inyector_tendencias_html.py             # Inyector estático a index.html
│   ├── requirements.txt                        # Librerías de Python para Render / Vercel
│   ├── render.yaml / vercel.json              # Configuración de Servidores en la Nube
│   ├── ACTUALIZAR_DASHBOARD.ps1                # Script de actualización automática PowerShell
│   └── ACTUALIZAR_DASHBOARD.cmd                # Script de actualización automática CMD
│
└── docs/                                       # 📖 MANUALES TÉCNICOS Y ESPECIFICACIONES FSSC 22000
    ├── GUIA_PROYECTO.md                        # Esta Guía Oficial
    ├── INFORME_FULLSTACK_DASHBOARD.docx
    ├── INFORME_FULLSTACK_DASHBOARD.md
    ├── INFORME_FULLSTACK_DASHBOARD_COMPLETO.docx
    └── INFORME_FULLSTACK_DASHBOARD_FINAL.docx
```

---

## 🔮 2. GUÍA DE PASOS A FUTURO (¿CÓMO ESCALAR EL SISTEMA?)

### A. ¿Cómo agregar un nuevo Lote en el futuro? (ej: `RG 22-CV`)
1. Agrega los datos correspondientes en el Google Sheet máster de Producción o Calidad.
2. Ejecuta **`deploy/ACTUALIZAR_DASHBOARD.cmd`**.
3. El extractor `extractor_trazabilidad_lotes_rc_tr.py` detectará automáticamente la nueva pestaña y actualizará el archivo `backend/src/core/calculos/datos_generados_trazabilidad_lotes.json`.
4. El inyector actualizará el selector en `index.html` sin tocar código HTML.

### B. ¿Cómo modificar un límite o norma de calidad FSSC 22000?
1. Abre **`backend/src/core/rules/reglas_inocuidad_calidad_rc_cc.py`**.
2. Modifica el límite deseado (ejemplo: cambiar la tolerancia de Humedad del 23.0% al 22.5%).
3. Ejecuta `unificador_tendencias_reportes.py` e `inyector_tendencias_html.py`.

### C. ¿Cómo agregar una nueva fórmula matemática de producción?
1. Abre **`backend/src/core/calculos/calculos_rendimientos_produccion_rc_pd.py`**.
2. Agrega la nueva función matemática.
3. Importa la función dentro de `backend/src/core/reports/unificador_tendencias_reportes.py`.

---

## 🚀 3. FLUJO DE TRABAJO CON GIT Y DESPLIEGUE EN RENDER

Cada vez que realices cambios y quieras que se reflejen automáticamente en tu servidor web en la nube:

```bash
git add .
git commit -m "feat: descripción de los nuevos cambios o lotes"
git push
```
Render detectará el `git push` en la rama `main` y compilará la versión más reciente en cuestión de segundos.
