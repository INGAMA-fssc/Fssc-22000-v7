# 🧠 GUÍA DE ARQUITECTURA LÓGICA POR CAPAS - SISTEMA INGAMA FSSC 22000

Este documento especifica la estructura oficial por capas e intenciones (*Clean Architecture*) del sistema.

---

## 🏛️ ESTRUCTURA GENERAL DEL PROYECTO

```
mi-proyecto/
├── index.html                                  # Entrypoint Live directo (Render / Vercel Live)
├── INGAMA_Dashboar Oficial.html                # Respaldo oficial del Dashboard
│
├── frontend/                                   # 🎨 INTERFAZ VISUAL Y DASHBOARDS WEB
│   ├── index.html                              # Dashboard Principal Live en Frontend
│   └── INGAMA_Dashboar Oficial.html            # Dashboard Respaldo Oficial
│
├── backend/                                    # ⚙️ MOTOR DE DATOS, APIS Y LÓGICA DE NEGOCIO
│   └── src/
│       ├── api/                                # Rutas, endpoints y controladores web
│       │   └── main.py                         # FastAPI REST API
│       ├── core/                               # 🧠 EL CORAZÓN: LÓGICA Y CÁLCULOS
│       │   ├── calculos/                       # 📊 Fórmulas puras, algoritmos y DATOS GENERADOS
│       │   │   ├── produccion_service.py       # Fórmulas % Rendimiento Pelada, mermas
│       │   │   ├── datos_generados_calidad_rc_cc.json / .js
│       │   │   ├── datos_generados_produccion_rc_pd.json / .js
│       │   │   ├── datos_generados_trazabilidad_lotes.json / .js
│       │   │   ├── metadatos_planta_calidad.json / .js
│       │   │   ├── datos_generados_prerrequisitos_ppro.json / .js
│       │   │   ├── datos_generados_residuos_planta.json / .js
│       │   │   └── resumen_kpis_produccion.json / .js
│       │   ├── rules/                          # Reglas FSSC 22000 y validaciones de calidad
│       │   │   └── calidad_service.py          # Humedad <= 23%, Ombligo < 2%, Lonas < 3%
│       │   └── reports/                        # Agregadores máster y métricas
│       │       └── tendencias_service.py       # Unificador máster de tendencias
│       ├── models/                             # Esquemas de base de datos Pydantic / SQLAlchemy
│       │   ├── models.py
│       │   └── database.py
│       └── integrations/                       # Extractores de Google Drive API y conectores
│           ├── sheets_config.py
│           ├── scrape_produccion.py
│           ├── scrape_trazabilidad.py
│           ├── scrape_quality.py
│           └── scrape_ppr.py
│   └── tests/                                  # Pruebas automatizadas de fórmulas y validaciones
│
├── deploy/                                     # 🚀 CONFIGURACIÓN DE DESPLIEGUE Y OPERACIONES
│   ├── regen_static_agg.py                     # Inyector que lee desde backend/src/core/calculos/
│   ├── requirements.txt / render.yaml / vercel.json
│   ├── sync_sqlite.py / ingama.db
│   └── ACTUALIZAR_DASHBOARD.ps1 / .cmd
│
└── docs/                                       # 📖 MANUALES TÉCNICOS Y ESPECIFICACIONES FSSC 22000
    ├── GUIA_PROYECTO.md
    ├── INFORME_FULLSTACK_DASHBOARD.docx
    ├── INFORME_FULLSTACK_DASHBOARD_COMPLETO.docx
    └── INFORME_FULLSTACK_DASHBOARD_FINAL.docx
```

---

## 💡 RAZÓN TÉCNICA DE LA SEPARACIÓN LÓGICA

1. **`frontend/`**: Contiene la capa de presentación visual (vistas HTML, estilos CSS y comportamiento de interfaz).
2. **`backend/src/core/calculos/`**: Almacena las entradas y salidas de los motores de cálculo (algoritmos Python de rendimientos y archivos JSON/JS generados con las métricas computadas).
