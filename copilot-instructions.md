# Instrucciones del proyecto INGAMA — FSSC 22000 v6

## ⚠️ LEER SIEMPRE AL INICIO DE CADA CHAT
Este archivo es la memoria persistente del proyecto. Cada chat nuevo debe leerlo completo para retomar el trabajo sin que Ever tenga que explicar nada desde cero.
Ever trabaja solo, desde distintas PCs. GitHub es la fuente de verdad y Vercel es el entorno de producción.

---

## Sobre Ever (el usuario)
- Nombre: **Ever**
- Trabaja solo — no hay colaboradores.
- Accede desde distintas PCs (trabajo y casa) — siempre hacer `git pull` al empezar.
- Visión comercial: Crear su propia **agencia de IA**, replicando este sistema FSSC 22000 a otras empresas del sector alimentario.
- Los datos de Google Sheets están en Google Drive y se extraen vía scraping público en Python para alimentar la base de datos de la planta.

---

## Repositorio y Arquitectura de Despliegue
- **GitHub:** https://github.com/moronever21-dot/INGAMA (rama `main`).
- **Despliegue Continuo (CD):** El dashboard está publicado en **Vercel** y se reconstruye automáticamente en cada `git push` a la rama `main`.
- **Base de Datos local:** `ingama.db` (SQLite) actúa como almacén rápido y caché local de datos de calidad y producción para evitar llamadas excesivas a Google Sheets.
- **Backend FastAPI:** Servidor en `backend/main.py` corriendo localmente (puerto `8000`) para servir los datos de la base de datos a la interfaz.
- **Sincronizador SQLite:** El script `sync_sqlite.py` jala los datos del scraping de Google Sheets y los inyecta en caliente en `ingama.db`.

---

## Estructura de carpetas
- `INGAMA_Dashboar Oficial.html` → **Archivo principal del Dashboard** (Frontend premium con glassmorphism multi-tema esmeralda/oro, Chart.js y plugins).
- `PPRo/`         → Scripts de scraping de Calidad (`scrape_quality.py`), datos generados (`aggregates_by_tab_generated.json`, `.js`) e index del dashboard de calidad.
- `Produccion/`   → Scripts de scraping y procesamiento de Producción (`scrape_produccion.py`, `produccion_aggregates_generated.json`, `.js`).
- `TRAZABILIDAD/` → Código de Apps Script para Google Sheets (`RC.PD` + `RC.CC`).
- `backend/`      → Backend en FastAPI (`main.py`) y entorno virtual de Python.
- `sheets_config.py` → **Archivo central de IDs** — única fuente de IDs de Google Sheets de la planta.
- `sync_sqlite.py` → Sincronizador que lee los JSON generados por los scrapers y los carga en `ingama.db`.

---

## IDs de Google Sheets — Registros de Calidad (RC.CC)
> Usar estos IDs para: Dashboard Calidad (PPRo), App de Auditoría, App Cliente, Chatbot OCR

| Código     | Google Sheet ID                                  | Descripción |
|------------|--------------------------------------------------|-------------|
| RC.CC.01   | `1d0prT3LWszhEhg4zvmgBxQf4bxrLz_e7kF8AAhNijcE` | Control de Calidad 01 |
| RC.CC.1.1  | `1YhGfSrQ3YtOL535wnerlmCYNxPni8ThzX41WDfy-Fs4` | Control de Calidad 1.1 |
| RC.CC.02   | `180CSHCjVKgng9xKAYFTthUfNr_qhNKeGuEXjIPF7tLU` | Control de Calidad 02 |
| RC.CC.04   | `1HHW21Eql5j_AlgWrEg92hquBqkEo6t7wCiqpZ2fO_8g` | Control de Calidad 04 |
| RC.CC.05   | `19tAPT8hR8gUziLQNxVL5V0eo866C4IUr9ljzXWI5mnA` | Control de Calidad 05 (PLLs) |
| RC.CC.06   | `1Azuyxj2TNKLmNzqx6QvYCLHTlF9v7xr3CJkK0_mt0uI` | Control de Calidad 06 |
| RC.CC.07   | `1o9WflLxWc2CzcMb_kbXVAq7aGCvfWDx-aVqKAkDsRR0` | Control de Calidad 07 |
| RC.CC.08   | `1QEiNvG3e4qz9REdlro3O5_7oI26uwy92VwpHFabgCPM` | Control de Calidad 08 |
| RC.CC.09   | `1UNmL2BFzyBM-MXShC5lpxaMOstnkLh3NO8lXJeQyK5o` | Control de Calidad 09 |
| RC.CC.10   | `1OKBjSUd7rIdDkHs2fh6Jmp2vudXVcLjtBcq43r7J4CU` | Control de Calidad 10 |
| RC.CC.11   | `1apbRKPoVq8OXEYfGviZXBRkMvGc-W9Rdy--9RwDXVwI` | Control de Calidad 11 |
| RC.CC.13   | `1xCVOvIesYySTqYB9qbroVoJtCHhfgPd6Wo0xg5ceZq0` | Control de Calidad 13 |
| RC.CC.14   | `16mBCHcPztf_YGDI_zqmU5idmzllhw40-rIpyleZgLI0` | Control de Calidad 14 (mismo sheet que RC.CC.16) |
| RC.CC.16   | `16mBCHcPztf_YGDI_zqmU5idmzllhw40-rIpyleZgLI0` | Control de Calidad 16 (alias de RC.CC.14) |
| RC.CC.17   | `1ZRXfyPBLpqDc0ycwpEG_nkhWd36kCT78calkszVeSvs` | Control de Calidad 17 |

---

## IDs de Google Sheets — Registros de Producción (RC.PD)
> Usar estos IDs para: Dashboard Producción, Trazabilidad, App Cliente

| Código     | Google Sheet ID                                  | Descripción |
|------------|--------------------------------------------------|-------------|
| RC.PD.01   | `14E6s93GykPGqpVJH9f4gyKiXYV5yutpIvWOAFF7OmYg` | Hoja maestra/consolidado (EXTERNAL_RC_PD_01_ID) |
| RC.PD.02   | `1_aWiCwHrAx1bHpJ3twchTRwX0sCRtmwglVkPE7WrN04` | Producción 02 — contiene lista de lotes G6:G15 |
| RC.PD.03   | `1Ueb02r1KKiCSlsgr0DFm4LJNLSvHwMtpjsnMmLf82d8` | Producción 03 |
| RC.PD.04   | `1fOGAkJ1Yes7WDPusEEjbt71LBw6SP72bReHnCa44wKE` | Producción 04 |
| RC.PD.05   | `1l_WaU1PekIp_Cyk79jGhEGhtZkWJ0X6pOnupCnAhSQQ` | Producción 05 |
| RC.PD.06   | `17KcWzCQeIyGdsn9YNTjPNtqd7dq1kcB7aQVIGqXKyL8` | Producción 06 |
| RC.PD.07   | `1z7zUKc2-kS2BZA6e7Wakzuk0tgoBeV5_F8quvTu2qrA` | Producción 07 |
| RC.PD.08   | `1D9R19nsSb0bhqBgEWBCEbeDDdyOmpams8sLMhCAqdf4` | Producción 08 |
| RC.PD.09   | `1Ruel5WGlQtLjHIdXsX3LhV6bI3VaxiI4rk_C5qCNvlU` | Producción 09 |
| RC.PD.10   | `1IadQ8KERDI8rvKLBKervoSyaotP2Opdtu_n3FmgTJT4` | Producción 10 |
| RC.PD.11   | `1Ld8XA13BnSBYoJ6uMsQiptu7v_t4uKFdXwfBwtnFYaI` | Producción 11 |
| RC.PD.12   | `1W5eGAe2LOzIrQax_wLI386oZpDXQiAdp9rGgWxdqLQ4` | Producción 12 |
| RC.PD.13   | `1p9v0jkbcKgul_Ba40-2166b0vOucHh53U3qbp6aib0M` | Producción 13 |

> **Nota técnica**: todos los sheets son públicos. Se leen vía endpoint `gviz/tq` sin API key ni autenticación.
> URL patrón: `https://docs.google.com/spreadsheets/d/{ID}/gviz/tq?tqx=out:json`

---

## ✅ Lotes Canónicos del Sistema (18 lotes — Fuente de Verdad)

Esta es la lista oficial de lotes de la planta. Cualquier dato que no pertenezca a esta lista es basura y debe ignorarse.

```
RG 01-CV, RG 02-CV, RG 03-CV, RG 04-CV, RG 05-CV
DA 01-CV, DA 02-CV
FV 01-CV, FV 02-CV
RE 01-CV
BSI 01-26, BSI 02-26, BSI 03-26, BSI 04-26, BSI 05-26
AA 01-26, AA 02-26, AA 03-26
```

### ⚠️ Reglas críticas de normalización y scraping:
- **`BSI 01` (sin `-26`) es el mismo lote que `BSI 01-26`**. El primer tab en Google Sheets RC.CC se llamaba históricamente `BSI 01` sin sufijo. Siempre tratar `BSI 01` como `BSI 01-26`. En `scrape_quality.py`, todas las agrupaciones se hacen bajo `'BSI 01-26'`.
- **Lógica adaptativa con offset en `RC.CC.09`**: Para evitar falsos negativos, el parser de `RC.CC.09` detecta dinámicamente un desplazamiento de una columna a la derecha (offset = 1) cuando la primera columna está vacía y la segunda contiene la etiqueta, y extrae los resultados toxicológicos de Aflatoxinas de forma robusta a partir de la celda de resultados.
- **Límite de PLL para `RC.CC.02`**: El registro `RC.CC.02` solo tiene datos reales hasta `BSI 03-26` (PLL 75). Cualquier PLL >= 76 en este registro es omitida (devuelve `None` en `group_name`) para evitar la inyección de datos ficticios para lotes posteriores.
- La función `sameTab(a, b)` en el dashboard ya normaliza quitando `-26` y espacios para comparar. Sin embargo, el nombre canónico en la BD y el HTML **siempre debe ser `BSI 01-26`**.
- Los tabs en producción que NO son lotes (ej: `RC.CC.01`, `ZAFRA 2023`, `Bolsas Pinchas`, `RA 03-CVC`, `RC.TR.XX`) deben ser ignorados al construir `TAB_REFERENCE`.
- El filtro de lotes válidos usa regex: `/^(RG|BSI|DA|AA|FV|RE)\s*\d+/i`

---

## Lotes reales por Registro RC.CC (extraídos de ingama.db — Junio 2026)

| Registro | N° Lotes | Lotes que tienen datos reales |
|----------|-----------|-------------------------------|
| RC.CC.01 | 13 | RG 01-CV, RG 02-CV, RG 03-CV, RG 04-CV, DA 01-CV, DA 02-CV, FV 01-CV, RE 01-CV, BSI 01-26, BSI 02-26, BSI 03-26, AA 01-26, AA 02-26 |
| RC.CC.1.1| 9  | RG 01-CV, RG 02-CV, RG 03-CV, RG 04-CV, DA 01-CV, FV 01-CV, BSI 01-26, AA 01-26, AA 02-26 |
| RC.CC.02 | 13 | RG 01-CV, RG 02-CV, RG 04-CV, DA 01-CV, DA 02-CV, FV 01-CV, FV 02-CV, RE 01-CV, BSI 01-26, BSI 02-26, BSI 03-26, AA 01-26, AA 02-26 |
| RC.CC.04 | 12 | RG 01-CV, RG 02-CV, RG 03-CV, RG 04-CV, DA 01-CV, DA 02-CV, FV 01-CV, FV 02-CV, RE 01-CV, BSI 01-26, BSI 02-26, BSI 03-26 |
| RC.CC.05 | 8  | RG 01-CV, RG 02-CV, RG 03-CV, RG 04-CV, DA 01-CV, DA 02-CV, FV 01-CV, BSI 01-26 |
| RC.CC.06 | 16 | Todos los 16 lotes excepto FV 02-CV y AA 03-26 |
| RC.CC.07 | 16 | Todos los 16 lotes excepto FV 02-CV y AA 03-26 |
| RC.CC.08 | 13 | RG 01-CV, RG 02-CV, RG 03-CV, RG 04-CV, DA 01-CV, DA 02-CV, FV 01-CV, RE 01-CV, BSI 01-26, BSI 02-26, BSI 03-26, AA 01-26, AA 02-26 |
| RC.CC.09 | 8  | RG 01-CV, RG 02-CV, RG 03-CV, RG 04-CV, DA 01-CV, BSI 01-26, AA 01-26, AA 02-26 |
| RC.CC.11 | 10 | RG 01-CV, RG 02-CV, RG 03-CV, RG 04-CV, DA 01-CV, DA 02-CV, FV 01-CV, BSI 01-26, AA 01-26, AA 02-26 |
| RC.CC.13 | 14 | + AA 03-26 vs RC.CC.08 |
| RC.CC.14 | 10 | + AA 03-26 vs RC.CC.11 |
| RC.CC.17 | 16 | Todos los 16 lotes excepto FV 02-CV y AA 03-26 |

> **Nota:** Los lotes `AA 03-26` y `FV 02-CV` solo existen en Calidad (RC.CC). No tienen tabs en los registros de producción (RC.PD). Son lotes válidos y deben mostrarse.

---

## Estado actual del proyecto (Fase 1 — Completada y Refinada)

| Módulo | Estado | Archivo principal |
|--------|--------|-------------------|
| **Dashboard Calidad (Tendencias FSSC)** | ✅ Funcionando con datos reales por lote por registro. | `INGAMA_Dashboar Oficial.html` |
| **Dashboard Producción (Control Room)** | ✅ Funcionando con scraping e integración en base de datos. | `Produccion/scrape_produccion.py` |
| **Trazabilidad RC.PD + RC.CC** | ✅ Funcionando (cadena de 6 pasos anti-timeout en Google Sheets). | `TRAZABILIDAD/RC_PD_Panel.gs` |
| **Configuración central de IDs** | ✅ Funcionando de forma centralizada. | `sheets_config.py` |
| **Base de Datos SQLite** | ✅ `ingama.db` integrada y sincronizada. | `ingama.db` |
| **Servidor Backend** | ✅ API local en FastAPI respondiendo en puerto 8000. | `backend/main.py` |

---

## Arquitectura de Datos — Flujo Completo

```
Google Sheets (públicos, gviz/tq)
        │
        ▼
PPRo/scrape_quality.py        Produccion/scrape_produccion.py
        │                                   │
        ▼                                   ▼
PPRo/aggregates_by_tab_generated.json   Produccion/produccion_aggregates_generated.json
PPRo/dashboard_meta_generated.json      Produccion/lote_info_pd02.json
        │                                   │
        └─────────────┬─────────────────────┘
                      ▼
              sync_sqlite.py
                      │
                      ▼
                 ingama.db
           (tabla: dashboard_data)
           módulos: 'calidad', 'produccion'
                      │
          ┌───────────┴───────────┐
          ▼                       ▼
   backend/main.py          (Static embed)
   /api/data/calidad    window.AGGREGATES_BY_TAB_GENERATED
   /api/data/produccion window.PRODUCCION_AGGREGATES_GENERATED
          │
          ▼
 INGAMA_Dashboar Oficial.html
 (updateLotsList + renderXXX functions)
```

### Estructura del JSON de Calidad (`aggregates_by_tab_generated.json`)
```json
{
  "RG 01-CV": {
    "RC.CC.01": {
      "muestras": N,
      "controles": {
        "% Podrida (Lona)": { "valor": 2.25, "hist": [2.1, 2.3, ...] },
        "% Ombligo (Lona)": { "valor": 1.57, "hist": [...] }
      }
    },
    "RC.CC.02": { ... },
    ...
  },
  "RG 02-CV": { ... },
  "BSI 01-26": { ... }   ← nombre SIEMPRE con -26
}
```

### Estructura del JSON de Producción (`produccion_aggregates_generated.json`)
```json
{
  "RC.PD.02": {
    "codigo": "RC.PD.02",
    "byTab": {
      "AA 01-26": { "metrics": { "Kilos MPH": 5000, ... } },
      "BSI 01-26": { ... }
    }
  },
  "RC.PD.05": { ... }
}
```

---

## Lógica de Resolución de Lotes en el Dashboard (JavaScript)

### TAB_REFERENCE — Lista maestra de lotes
```javascript
window.TAB_REFERENCE = [
  "RG 01-CV", "RG 02-CV", "BSI 01-26", "DA 01-CV", "AA 01-26", "AA 02-26",
  "RG 03-CV", "RG 04-CV", "FV 01-CV", "DA 02-CV", "RE 01-CV", "FV 02-CV",
  "AA 03-26", "BSI 02-26", "BSI 03-26", "BSI 04-26", "BSI 05-26", "RG 05-CV"
];
```
- Se construye inicialmente como constante hardcodeada (18 lotes reales).
- Se actualiza dinámicamente en `updateLotsList()` fusionando datos de AGGREGATES + PRODUCCION, filtrando con regex `/^(RG|BSI|DA|AA|FV|RE)\s*\d+/i` para excluir tabs basura.
- Ordenada por `REFERENCE_ORDER` (orden cronológico de lotes en planta).

### Funciones clave de resolución de datos

#### `getRCCCValForLot(lotName, code, metricName)` — Calidad
1. Si `meta.origen === 'produccion'` → delega a `getProdValForTab()`.
2. Busca `window.AGGREGATES_BY_TAB_GENERATED[lotName][code].controles[metricName].valor`.
3. Matching flexible: primero exacto, luego normalizado (sin espacios, sin `-26`, uppercase).
4. Retorna `null` si no hay dato — **nunca retorna fallback ficticio**.

#### `getProdValForTab(tabName, sheetCode, metricName, fallback)` — Producción
1. Busca `window.PRODUCCION_AGGREGATES_GENERATED[sheetCode].byTab[tabName].metrics[metricName]`.
2. Si `tabName === "TODAS"` → promedia o suma todos los lotes (suma para `kg`/`sacos`/`cajas`).
3. Matching flexible igual que calidad (normalización de nombres).
4. Retorna `fallback` (normalmente `null`) si no hay dato.

#### `getLotCriticidad(lotName, code)` — Clasificación de Criticidad
1. Obtiene el valor real del lote para el registro seleccionado via `getRCCCValueForMetric()`.
2. Convierte textos cualitativos: `"SI"/"ACEPTADO"/"CONTROLADO"` → `100`, `"NO"/"RECHAZADO"` → `0`.
3. Calcula score vs límites críticos y de alerta:
   - `score > 10` → status `fail` (CRÍTICO)
   - `score > 5` → status `warn` (ADVERTENCIA)
   - Resto → status `ok` (CONFORME)
4. Para registros multi-parámetro → devuelve el **peor parámetro** (worst case).

#### `getLotsForRegister(code)` — Lotes con datos reales por registro
Filtra `window.AGGREGATES_BY_TAB_GENERATED` para retornar solo los lotes que tienen `valor !== null` en algún control del registro `code`. Usado para badge de conteo y tooltips en UI.

---

## Características de Diseño del Dashboard Premium (INGAMA Oficial)
1. **Pestañas principales:** 3 tabs en el encabezado:
   - *🖥️ Control Room (Registros)*: Layout de 5 columnas del flujo de planta con 14 micro-gráficos reactivos por lote seleccionado.
   - *⛓️ Cadena de Proceso*: Acordeones dinámicos de las 6 etapas físicas con gráficos comparativos globales.
   - *📈 Tendencias FSSC 22000*: Selector de 13 registros de inocuidad (RC.CC), gráficos históricos por lote, tabla de Clasificación de Criticidad y límites críticos documentados.
2. **Sistema Multi-Tema Adaptativo:** Variables CSS (`var(--danger)`, `var(--accent2)`, `var(--accent)`) para alto contraste diurno ☀️ y neón glowing nocturno 🌙.
3. **Resaltado Crítico de PCCs:** Los Puntos Críticos de Control (PCC-01 y PCC-02) poseen pastillas rojas y recuadro translúcido glowing carmesí para llamar la atención del auditor.
4. **Plugin `barLabels` Inline:** Motor personalizado de Chart.js que inyecta valores directamente sobre barras usando `JetBrains Mono` 8.5px.
5. **Agregación Lote "TODAS":** Selección especial que ejecuta `getLotObject()` en caliente calculando promedios y sumas reales de toda la planta.
6. **Badge dinámico de lotes por registro:** Cada tarjeta RC.CC en Control Room muestra cuántos lotes tienen datos reales (`X Lotes`) con tooltip hover listando los nombres exactos.
7. **Clasificación de Criticidad por Lotes:** Tabla ordenada de mayor a menor desviación respecto a límites de inocuidad FSSC 22000, con origen `Real` o `Estimado`, acción correctiva recomendada y badge de status.

---

## TRAZABILIDAD — Cadena de 6 pasos (anti-timeout)
- Paso A1a (1/6): `pullLotePasoA1a` → jala RC.PD.02–13
- Paso A1b (2/6): `pullLotePasoA1b` → jala RC.CC Grupo 1
- Paso A2a (3/6): `pullLotePasoA2a` → consolida RC.CC.04 / RC.CC.11 (`_consolidarPorNombreTab_`)
- Paso A2b (4/6): `pullLotePasoA2b` → consolida RC.CC.05 PLLs (`_consolidarPorNombreTab_`)
- Paso B1  (5/6): `pullLotePasoB1`  → jala RC.PD.01 (directo + fallback)
- Paso B2  (6/6): `pullLotePasoB2`  → consolida RC.CC.02 / RC.CC.13 (`_consolidarPorCelda_`)
- `CONTROL_TIMESTAMP_CELL = "C3"`
- Todos los pasos tienen live-view: `master.setActiveSheet(sheet)` + `SpreadsheetApp.flush()`

---

## Reglas de trabajo
- **Leer este archivo al inicio de cada chat para retomar el contexto.**
- **Prioridad: Datos reales.** Si no hay dato → mostrar `"-"` o `➖ SIN DATOS`, nunca fallback estático.
- **BSI 01 = BSI 01-26.** Siempre usar el nombre con sufijo `-26` en BD, JSON y HTML.
- **Consistencia Visual:** Mantener la paleta Esmeralda (`#059669`) y Oro (`#b08a3e`) en modo claro y oscuro.
- No mover bloques visuales del dashboard sin que Ever lo pida.
- No romper la lógica de consolidación de TRAZABILIDAD — está funcionando.
- Si se toca `RC_PD_Panel.gs`, actualizar también `RC_PD_Sidebar.html`.
- **Sincronización:** Cada vez que modifiques datos de planillas o dashboard, ejecuta `sync_sqlite.py` para compilar y sincronizar con SQLite.
- Código limpio y parametrizable — pensar siempre en replicabilidad a otras empresas.
- Cuando se añada un nuevo registro (RC.CC.XX o RC.PD.XX), agregarlo en `sheets_config.py`.
- **No mezclar tabs de registros/trazabilidad con lotes reales.** El filtro regex `/^(RG|BSI|DA|AA|FV|RE)\s*\d+/i` es el guardián de `TAB_REFERENCE`.

---

## Flujo de Sincronización Diario (Ever/Agente)
Al finalizar cada sesión de trabajo, el Agente debe invocar la sincronización y recordar a Ever realizar el commit y push:
```powershell
python sync_sqlite.py
git add .
git commit -m "feat/style/fix: <descripción corta de lo completado hoy>"
git push origin main
```

---

## Roadmap FSSC 22000 v6 — INGAMA

### Fase 1 (actual): Sistema automatizado base (COMPLETADA y REFINADA)
- Dashboards de calidad y producción scrapeando Google Sheets públicas.
- Trazabilidad automática RC.PD ↔ RC.CC via Apps Script.
- Integración robusta SQLite + FastAPI.
- Todo centralizado en GitHub, publicado en Vercel.
- Datos 100% reales: cero fallbacks ficticios. Missing data = `null` / `"-"` / `➖ SIN DATOS`.
- Normalización completa de nombres de lotes (`BSI 01` → `BSI 01-26`).
- TAB_REFERENCE canónico de 18 lotes verificados contra la BD.

### Fase 2: Apps (En Desarrollo)
- **App de Auditoría**: interfaz web/móvil para que auditores internos/externos revisen registros.
  - Usará los IDs de RC.CC y RC.PD para leer datos en tiempo real de `ingama.db`.
- **App Cliente**: vista simplificada del estado del sistema de calidad para el cliente final de INGAMA.

### Fase 3: Chatbot OCR (Digitalización de Registros Físicos)
- Los encargados de área toman foto del registro físico (papel) y la mandan por WhatsApp o App Web hacia la API.
- La API de IA (Claude/GPT vision) extrae el contenido: texto, números, firma, fecha.
- El sistema lo carga automáticamente al Google Sheet correspondiente (RC.CC o RC.PD).
- Se conserva el formato y lo que escribieron a mano.
- **IDs a usar**: los de la tabla RC.CC arriba, según el tipo de registro fotografiado.

### Fase 4: Agencia de IA (Escalamiento Comercial)
- Replicar todo el sistema a otras empresas del sector alimentario.
- `sheets_config.py` es el archivo único que cambia por empresa — el resto del código no se toca (replicabilidad inmediata).
- Documentar bien para que otro desarrollador pueda tomar el proyecto.

---

## Guía del Agente
Solicita al agente:
*Detalla el proceso de elaboración y los pasos a continuar del proyecto INGAMA.*
El agente leerá la carpeta y dará un informe basado en los datos del proyecto y los pasos que se consideraron para la culminación del proyecto.

---

## Digitalización de Registros
Los encargados de esta operación se encargan de enviar fotografías vía app web hacia la API de código para su respectiva extracción automatizada vía IA y almacenamiento directo en Google Sheets.
