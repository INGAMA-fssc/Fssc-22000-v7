# PRE-REQUISITOS INGAMA DASHBOARD 2026

## 📋 Tabla de Contenidos
- [Requisitos del Sistema](#requisitos-del-sistema)
- [Instalación](#instalación)
- [Configuración](#configuración)
- [Estructura de Carpetas](#estructura-de-carpetas)
- [Datos y Google Sheets](#datos-y-google-sheets)
- [Ejecución del Dashboard](#ejecución-del-dashboard)
- [Verificación](#verificación)
- [Solución de Problemas](#solución-de-problemas)

---

## Requisitos del Sistema

### Hardware Mínimo
- **CPU**: Intel i5 / AMD Ryzen 5 (2 cores mínimo)
- **RAM**: 8 GB
- **Almacenamiento**: 2 GB libres
- **Red**: Conexión a internet para Google Sheets

### Sistema Operativo
- Windows 10/11 (recomendado)
- macOS 10.14+
- Linux (Ubuntu 18.04+)

### Software Requerido
- **Python**: 3.12+ (recomendado: 3.12.10)
- **Git**: 2.30+
- **VS Code**: Latest (opcional pero recomendado)

---

## Instalación

### 1. Clonar Repositorio
```bash
git clone https://github.com/moronever21-dot/INGAMA.git
cd INGAMA
```

### 2. Crear Entorno Virtual
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar Dependencias
```bash
pip install -r requirements.txt
```

#### Paquetes Principales
- **FastAPI**: 0.138.2 (backend ASGI)
- **Uvicorn**: 0.49.0 (servidor)
- **SQLAlchemy**: 2.0.51 (ORM)
- **Pandas**: 2.2.3 (procesamiento datos)
- **Requests**: 2.31.0 (HTTP)

---

## Configuración

### Google Sheets
No se requiere API key. El dashboard usa Google Sheets públicos (acceso vía `gviz/tq`).

Los IDs de hojas están en `sheets_config.py`:

```python
PPR_SHEETS = {
    "CONTROL_PLAGAS": "1Lrs4UFXJSEmTyuyGMwFMf78bpbjxvZNf",
    "LIMPIEZA_DESINFECCION": "19lKYweHbMm0hD_ADeTGFA6cDKnYH2a9kijJ6LFU1obI",
    "HIGIENE_PERSONAL": "1m7TWDl9dxK4betTK4n1667m-_QFD5m-VnbQR-18GbRg",
    "8.2.4_a_Infraestructuras": "1CqMlL6QoA9wGanTfxMO4tuZ5Nm7o_aDC",
    # ... 11 cláusulas ISO/TS 22002-1
}
```

### Base de Datos
- **SQLite**: `ingama.db` (auto-creada en raíz)
- **Tablas**: `dashboard_data`, `cache`, `logs`
- **Ubicación**: `/c/VS code/INGAMA/ingama.db`

---

## Estructura de Carpetas

```
INGAMA/
├── backend/
│   ├── __init__.py
│   ├── main.py          # FastAPI principal
│   ├── database.py      # SQLAlchemy config
│   ├── models.py        # Modelos ORM
│   └── ...
├── PPRo/
│   ├── scrape_ppr.py    # Scraper datos PPR
│   ├── scrape_quality.py
│   ├── ppr_aggregates_generated.json
│   └── ppr_aggregates_generated.js
├── Produccion/
├── TRAZABILIDAD/
├── scratch/             # Scripts de análisis
├── sheets_config.py     # IDs Google Sheets
├── sync_sqlite.py       # Sincronización BD
├── index.html           # Dashboard frontend
├── requirements.txt
├── .env (opcional)
└── ingama.db           # BD local (generada)
```

---

## Datos y Google Sheets

### Módulos PPR Disponibles

#### 3 Consolidados
1. **Control de Plagas** (Roedores, Insectos, Aves)
2. **Limpieza y Desinfección** (31 áreas)
3. **Higiene Personal** (9 áreas)
4. **Eliminación de Residuos** (Cumplimiento § 8.2.7)

#### 11 Cláusulas FSSC 22000 v6 § 8.2.4
1. **Infraestructuras** (Localización, diseño, construcción)
2. **Servicios** (Aire, agua, energía)
3. **Control de Plagas y Residuos** (Plan, monitoreo)
4. **Mantenimiento y Equipos** (Idoneidad, validación)
5. **Gestión de Proveedores** (Calificación, auditoría)
6. **Materiales Comprados** (Especificación, control)
7. **Prevención Contaminación Cruzada** (Layout, procesos)
8. **Sanitización** (Frecuencia, productos, procedimientos)
9. **Higiene del Personal** (Capacitación, equipos, salud)
10. **Información del Producto** (Trazabilidad, etiquetado)
11. **Otros Aspectos** (Transporte, almacenamiento)

---

## Ejecución del Dashboard

### 1. Activar Entorno Virtual
```bash
# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 2. Iniciar Backend (FastAPI)
```bash
python -m uvicorn backend.main:app --reload --port 8000
```

**Salida esperada:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### 3. Abrir Dashboard
- **URL**: http://localhost:8000
- **Puerto**: 8000 (configurable)

---

## Verificación

### Test de Requisitos
```bash
python verify_prerequisites.py
```

**Checklist**
- [OK] Python 3.12+
- [OK] Entorno virtual activado
- [OK] Paquetes instalados
- [OK] BD existe y accesible
- [OK] sheets_config.py válido
- [OK] Conectividad internet
- [OK] Puerto 8000 disponible

### Validar Datos PPR
```bash
curl http://localhost:8000/api/data/ppr
```

Respuesta esperada:
```json
{
  "analytics": [...],
  "control_plagas": {...},
  "limpieza": {...},
  "higiene": {...},
  "8.2.4_a_infraestructuras": {...},
  "last_updated": "2026-07-01T..."
}
```

---

## Solución de Problemas

### Puerto 8000 Ocupado
```bash
# Cambiar puerto
uvicorn backend.main:app --port 8001
```

### BD Bloqueada
```bash
# Windows
taskkill /F /IM python.exe
rm ingama.db
# Reiniciar servidor
```

### Conexión Google Sheets Falla
- Verificar internet: `ping google.com`
- Verificar ID hoja en sheets_config.py
- Confirmar hoja pública (no requiere auth)

### Python No Encontrado
```bash
# Usar ruta completa
C:\Users\HP\AppData\Local\Programs\Python\Python312\python.exe -m venv .venv
```

---

## Contacto y Soporte

**Empresa**: INGAMA  
**Normas**: FSSC 22000 v6, ISO/TS 22002-1, HACCP  
**Repositorio**: https://github.com/moronever21-dot/INGAMA  
**Última actualización**: 2026-07-01
