# 🧠 GUÍA DE ARQUITECTURA ÉLITE EN ESPAÑOL - SISTEMA INGAMA FSSC 22000

Este documento especifica la estructura oficial e intenciones (*Clean Architecture*) del sistema INGAMA totalmente traducida y auto-explicativa en español.

---

## 🏛️ ESTRUCTURA GENERAL DEL PROYECTO

```
mi-proyecto/
├── index.html                                  # 🌐 Interfaz visual principal (Render / Vercel Live Entrypoint)
├── INGAMA_Dashboar Oficial.html                # 📄 Respaldo oficial del Dashboard
│
├── backend/                                    # ⚙️ MOTOR DE DATOS, APIS Y LÓGICA DE NEGOCIO
│   └── src/
│       ├── api/                                # Rutas, endpoints y controladores web
│       │   └── main.py                         # REST API FastAPI
│       ├── core/                               # 🧠 EL CORAZÓN: LÓGICA Y CÁLCULOS
│       │   ├── calculos/                       # 📊 Fórmulas puras, algoritmos y DATOS GENERADOS
│       │   │   ├── calculos_rendimientos_produccion_rc_pd.py  # Fórmulas % Rendimiento Pelada, mermas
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
│       ├── models/                             # Esquemas de base de datos Pydantic / SQLAlchemy
│       │   ├── models.py
│       │   └── database.py
│       └── integrations/                       # Extractores de Google Drive API y conectores
│           ├── configuracion_ids_google_sheets.py            # Mapa Maestro de 32 IDs de Google Drive
│           ├── extractor_registros_produccion_rc_pd.py       # Extractor RC.PD.01-13
│           ├── extractor_registros_calidad_rc_cc.py          # Extractor RC.CC.01-17
│           ├── extractor_trazabilidad_lotes_rc_tr.py          # Extractor Trazabilidad 21 Lotes
│           └── extractor_prerrequisitos_inocuidad_ppro.py    # Extractor POES, Metales y Trampas
│   └── tests/                                  # Pruebas automatizadas de fórmulas y validaciones
│
├── deploy/                                     # 🚀 CONFIGURACIÓN DE DESPLIEGUE Y OPERACIONES
│   ├── inyector_tendencias_html.py             # Inyector que lee desde backend/src/core/calculos/
│   ├── sincronizador_base_datos_sqlite.py      # Sincronización SQLite
│   ├── requirements.txt / render.yaml / vercel.json
│   └── ACTUALIZAR_DASHBOARD.ps1 / .cmd
│
└── docs/                                       # 📖 MANUALES TÉCNICOS Y ESPECIFICACIONES FSSC 22000
    ├── GUIA_PROYECTO.md
    ├── INFORME_FULLSTACK_DASHBOARD.docx
    ├── INFORME_FULLSTACK_DASHBOARD_COMPLETO.docx
    └── INFORME_FULLSTACK_DASHBOARD_FINAL.docx
```
