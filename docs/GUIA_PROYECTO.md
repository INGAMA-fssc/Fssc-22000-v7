# 🧠 GUÍA DE ARQUITECTURA ÉLITE GEMINI AI - SISTEMA INGAMA FSSC 22000

Este documento especifica la estructura de arquitectura por capas e intenciones (*Clean Architecture*) oficial del proyecto INGAMA.

---

## 🏛️ ESTRUCTURA GENERAL DEL PROYECTO

```
mi-proyecto/
├── index.html                                  # Interfaz visual principal (Render / Vercel Live)
├── INGAMA_Dashboar Oficial.html                # Respaldo oficial del Dashboard
│
├── frontend/                                   # Interfaz visual, paneles de usuario y datasets estáticos
│   ├── datos_generados_calidad_rc_cc.json / .js
│   ├── datos_generados_produccion_rc_pd.json / .js
│   ├── datos_generados_trazabilidad_lotes.json / .js
│   ├── metadatos_planta_calidad.json / .js
│   ├── datos_generados_prerrequisitos_ppro.json / .js
│   ├── datos_generados_residuos_planta.json / .js
│   └── resumen_kpis_produccion.json / .js
│
├── backend/                                    # Motor de datos, APIs y lógica del sistema
│   └── src/
│       ├── api/                                # Rutas, endpoints y controladores web
│       │   └── main.py
│       ├── core/                               # 🧠 EL CORAZÓN: Lógica de negocio y CÁLCULOS
│       │   ├── calculos/                       # Fórmulas puras, algoritmos y estadísticas
│       │   │   └── produccion_service.py       # Fórmulas % Rendimiento Pelada, mermas
│       │   ├── rules/                          # Límites, tolerancias y reglas de validación FSSC 22000
│       │   │   └── calidad_service.py          # Humedad <= 23%, Ombligo < 2%, Lonas < 3%
│       │   └── reports/                        # Agregadores para generar resúmenes o métricas
│       │       └── tendencias_service.py       # Unificador máster de tendencias
│       ├── models/                             # Esquemas de base de datos y tipado
│       │   ├── models.py
│       │   └── database.py
│       └── integrations/                       # Conexiones externas (Google Sheets Scrapers / APIs)
│           ├── sheets_config.py
│           ├── scrape_produccion.py
│           ├── scrape_trazabilidad.py
│           ├── scrape_quality.py
│           └── scrape_ppr.py
│   └── tests/                                  # Pruebas automatizadas de fórmulas y validaciones
│
├── deploy/                                     # Configuración para servidores y contenedores
│   ├── regen_static_agg.py                     # Inyector de agregados a HTML
│   ├── requirements.txt                        # Librerías de Python
│   ├── vercel.json / render.yaml              # Ajustes de despliegue en la nube
│   ├── sync_sqlite.py / ingama.db             # Base de Datos local SQLite
│   └── ACTUALIZAR_DASHBOARD.ps1 / .cmd        # Scripts de actualización automática
│
└── docs/                                       # Manuales técnicos, especificaciones y reportes FSSC 22000
    ├── GUIA_PROYECTO.md
    ├── INFORME_FULLSTACK_DASHBOARD.docx
    ├── INFORME_FULLSTACK_DASHBOARD_COMPLETO.docx
    └── INFORME_FULLSTACK_DASHBOARD_FINAL.docx
```

---

## 🛠️ DESCRIPCIÓN DE COMPONENTES DEL BACKEND

1. **`backend/src/core/calculos/`**:
   * Contiene algoritmos matemáticos puros para rendimientos pelada, mermas de cáscara y evaporación en secadores PCC-01.
2. **`backend/src/core/rules/`**:
   * Reglas de validación FSSC 22000 para evaluación de inocuidad (% Humedad MP vs PT, % Ombligo, % Lonas 1 y 2, Defectos Cualitativos).
3. **`backend/src/core/reports/`**:
   * Agregadores máster que procesan los reportes de tendencias.
4. **`backend/src/integrations/`**:
   * Scrapers y conectores con Google Drive API / Google Sheets.
