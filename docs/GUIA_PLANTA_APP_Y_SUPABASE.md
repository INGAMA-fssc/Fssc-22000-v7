# 📱 GUÍA OFICIAL Y ESPECIFICACIÓN TÉCNICA — INGAMA PLANTA (PWA) + SUPABASE + GOOGLE DRIVE 2027

Este documento registra la arquitectura, reglas operativas, fórmulas exactas, protocolo de doble firma digital y modelo escalable de base de datos en **Supabase** construidos para la captura en piso de planta (**INGAMA Planta**) y su sincronización con **Google Drive** y el **Dashboard Gerencial**.

---

## 1. Arquitectura de Separación Estricta (2 Aplicaciones Independientes)

Por seguridad operativa y confidencialidad (sin usar siglas normativas con copyright en URLs públicas):

| Aplicación | URL de Producción (Vercel) | Carpeta en Repo | Propósito y Usuarios |
| :--- | :--- | :--- | :--- |
| **INGAMA Planta (PWA Móvil)** | `https://ingama-planta.vercel.app` | [planta-app/](file:///c:/ANTIGRAVITY/INGAMA/planta-app/) | App instalable para encargados de área en planta. Muestra **únicamente** los registros `RC.*` asignados al usuario y el panel de trazabilidad operativa. **Nunca** incluye enlaces al Dashboard gerencial. |
| **INGAMA Sistema (Dashboard)** | `https://ingama-sistema.vercel.app` | Raíz (`index.html`, `backend/`) | Centro de control gerencial, analítica, auditoría y futura bandeja de **2da Firma de Autorización (Seguimiento)**. |

---

## 2. Identidad Visual, Interfaz Móvil y Acceso por Rol

* **Paleta Oficial INGAMA**: Azul Marino Real (`#0A2463`) y Rojo Carmesí (`#C8102E`) extraídos del isotipo oficial `IG` transparente ([logo.png](file:///c:/ANTIGRAVITY/INGAMA/planta-app/logo.png)), con soporte para **Tema Claro y Tema Oscuro** (`☀️ / 🌙`).
* **Instalación como App Nativa (PWA)**: Configurada con [manifest.json](file:///c:/ANTIGRAVITY/INGAMA/planta-app/manifest.json) y Service Worker offline [sw.js](file:///c:/ANTIGRAVITY/INGAMA/planta-app/sw.js).
* **Autenticación Segura en Supabase**: Tabla `public.usuarios_planta` validada mediante RPC `SECURITY DEFINER` `public.login_planta(p_email, p_codigo)` con hash `pgcrypto`:
  * **Encargado de Producción** (`Elmo F. Espinoza Trujillo` — `ingamaproduccion@gmail.com`): acceso exclusivo a `RC.PD.01`, `RC.PD.03`, `RC.PD.05`, `RC.PD.07` y `🔀 Trazabilidad`.
  * **Administrador** (`ingamafssc@gmail.com`): acceso global (`*`).
* **Barra Inferior de Acciones**: Fija al alcance del pulgar con:
  * `📁 Recientes` (exclusivo en `RC.PD.01`, despliega los CPs agrupados en acordeón por Lote).
  * `📊 Hoja` (previsualización idéntica a la planilla oficial y descarga `.xls`).
  * `✍️ Firmar*` / `✅ Firmado` (firma digital táctil obligatoria).
  * `💾 Guardar` / `💾 Actualizar` (guardado en vivo o en cola offline).

---

## 3. Lógica Quirúrgica y Fórmulas Exactas por Registro (`01`, `03`, `05`, `07`)

### 3.1 `RC.PD.01` — Recepción de Materia Prima (Por CP)
* **Correlativo Automático**: Calcula automáticamente el siguiente número de CP disponible (`max(CP) + 1`, ej. `000003` tras `000001` y `000002`).
* **Tipo de Materia Prima (Selección Múltiple)**: Permite combinaciones reales de recepción (ej. `ORGÁNICO + FAIR TRADE`, solo `ORGÁNICO` o `CONVENCIONAL`), marcando las casillas `E8`, `L8` y `P8` en Google Sheets.
* **Pesaje en 4 Órdenes × 10 Pesadas** (hasta 40 pesadas por CP):
  * $\text{Descuento de Sacos (kg)} = \text{Total Sacos} \times 0.3$
  * $\text{Total Descuentos (kg)} = \text{Desc. Sacos} + \text{Impurezas (kg)} + \text{Corte (kg)}$
  * $\text{Peso Neto (kg)} = \text{Peso Bruto} - \text{Total Descuentos}$
  * $\text{Total Cajas} = \frac{\text{Peso Neto}}{\text{Peso Compra Caja (ej. 22.0 o 22.6 kg)}}$
* **Agrupación por Lote en `📁 Recientes`**: Agrupa todos los CPs bajo su **Lote Proveedor + Lote Trazabilidad**, mostrando total de CPs, kilos netos acumulados, cajas totales y estado de sincronización con Drive.

### 3.2 `RC.PD.03` — Pre-Limpieza y Clasificado
* **Conversión Automática por Calibre** (`LARGE`, `MEDIUM`, `MEZCLADA`, `MIDGET`, `TINNY`):
  * $\text{Kilos Calibre} = \text{Bolsas} \times 60$
* **Control Acumulado y Saldo del Lote**:
  * Botón `⚡ Traer Kg de RC.PD.01` suma automáticamente los kilos netos recibidos de ese lote en `RC.PD.01`.
  * $\text{Saldo MPH Sin Clasificar} = \text{Cantidad Kg Lote} - \text{Acumulado Clasificado} - \text{Otros (Ombligos/Tierra/Cocos)} - \text{Pérdida Humedad}$

### 3.3 `RC.PD.05` — Control de Ingreso de Almendra a Cilindros (**PPRO-03**)
* **Carga por Corrida en 3 Cilindros (`Cil. 1`, `Cil. 2`, `Cil. 3`)**: Registra `Peso (kg)`, `%H Ingreso` y `%H Salida` en los 5 calibres.
* **Vigilancia Automática de Límite Operacional (`PPRO-03`)**:
  * Rango normativo de `% Humedad de Salida`: **12.0% a 18.0%**. Si cualquier cilindro sale de rango, activa alerta visual roja inmediata y registra `cumple_norma = false` + desvío en `alertas_desvios`.
* **Balance de Salida Consolidada y Mermas**:
  * $\text{Merma Total (kg)} = \text{Almendra Negra} + \text{Otras Impurezas} + \text{Pérdida Humedad}$
  * $\text{Merma (\%)} = \frac{\text{Merma Total (kg)} \times 100}{\text{Total Ingreso (Cil 1+2+3)}}$

### 3.4 `RC.PD.07` — Ingreso y Salida de MPSC a Sancochado (Kardex en Vivo)
* Opera como Kardex continuo por Lote y por calibre (`LARGE`, `MEDIUM`, `MIDGET`, `TINY`):
  * **Modo A (`📥 Ingreso a Depósito`)**: Suma kilos secos clasificados al stock del depósito.
  * **Modo B (`📤 Salida a Sancochado — Nº Plla`)**: Descuenta kilos enviados a sancochado registrando `%H`, `%Corte` y `Peso de Caja`.
  * $\text{Saldo Calibre} = \sum \text{Ingresos Calibre} - \sum \text{Salidas Calibre}$

### 3.5 Panel `🔀 Trazabilidad` en Vivo (`01 → 03 → 05 → 07`)
* Consolida en tiempo real todos los registros de Supabase por Lote mostrando el flujo completo de masa:
  `MP Neta (01)` → `Clasificado y Saldo sin clasificar (03)` → `Seco Bueno, Merma de Secado y estado PPRO-03 (05)` → `Ingreso Depósito, Salida Sancochado y Saldos por Calibre (07)`, además de **Merma Acumulada** y **Rendimiento Global (%)**.

---

## 4. Protocolo de Doble Firma Digital (Planta → Dashboard)

Para garantizar trazabilidad auditable sin riesgo de pérdida de datos en planta:

1. **1ra Firma — Responsable de Control (Obligatoria en `INGAMA Planta`)**:
   * Se estampa con el dedo en la barra inferior (`✍️ Firmar*` → `✅ Firmado`) en `01`, `03`, `05` y `07`.
   * Sin esta firma no se permite guardar (si el operador pulsa `💾 Guardar`, se abre automáticamente el lienzo con el botón `✅ Firmar y Guardar Ahora`).
   * El registro se guarda de inmediato en **Supabase** y **Google Drive** con:
     * `firma_control`: imagen PNG compacta (`data:image/png;base64,...`)
     * `firma_control_por` y `firma_control_fecha`
     * `estado_aprobacion`: `'PENDIENTE_SEGUIMIENTO'`
     * `firma_seguimiento`: `null`
2. **2da Firma — Responsable de Seguimiento (Fase Autorización en `INGAMA Sistema` Dashboard)**:
   * El supervisor revisará los registros con `estado_aprobacion = 'PENDIENTE_SEGUIMIENTO'` desde el Dashboard gerencial.
   * Al autorizar con su firma digital, el sistema actualizará `firma_seguimiento`, `firma_seguimiento_por`, `firma_seguimiento_fecha` y cambiará `estado_aprobacion` a `'APROBADO'`, estampando también la 2da firma en la hoja de Google Drive.

---

## 5. Edición en Vivo (`PATCH`), Cola Offline y Sincronización con Google Drive 2027

* **Edición sin Duplicados (`✏️ Editar`)**: Disponible en `01`, `03`, `05` y `07`. Actualiza la fila existente en Supabase vía `PATCH` y reescribe limpiamente la pestaña en Google Drive (en `03/05/07` envía `filas_lote` completas del lote para reconstruir la pestaña exacta sin duplicar filas).
* **Modo Offline Automático**: Si no hay internet en planta, los registros firmados de `01`, `03`, `05` y `07` se almacenan en `localStorage` (`ingama_offline_queue_v1`) y se envían solos en cuanto vuelve la señal (`window.addEventListener('online', ...)`).
* **Conexión a Carpeta `Datos Producción 2027`** (`1k8jvnGyLOoNdj2guJ_KKWE6ckf87-Qc7`) mediante proxy serverless [api/sync-drive.js](file:///c:/ANTIGRAVITY/INGAMA/planta-app/api/sync-drive.js) y script unificado [google-apps-script-2027.gs](file:///c:/ANTIGRAVITY/INGAMA/planta-app/google-apps-script-2027.gs):

| Código | Archivo en `Datos Producción 2027` | Spreadsheet ID | Estructura de Pestañas |
| :--- | :--- | :--- | :--- |
| **`RC.PD.01`** | `RC.PD.01` | `1Te0Y_BDVk7TeBhW84HIocVK7potDeAD65TAiOiyPykU` | 1 pestaña por CP (`000001`, `000002`, ...) clonada de plantilla oficial |
| **`RC.PD.02`** | `RC.PD.02` | `1_BuyFsNwZBmGhBY9XzIkfOFTKc2ZsQKaY0kiNkJ4feA` | 1 pestaña por Lote (Resumen Consolidado de CPs de `RC.PD.01`) |
| **`RC.PD.03`** | `RC.PD.03` | `1MHFf_S64MDX3ESzyv1UFwDOWK1SfIHxHKXrAQvaTZ9Q` | 1 pestaña por Lote (`RG 01-CV`, ...) con fórmulas `=Bol*60` y saldos |
| **`RC.PD.04`** | `RC.PD.04` | `1IaWUVrat-NDpfNCa1KNiebrxeRdOPHoD6bKqsKg7-vg` | 1 pestaña por Lote (Pre-Limpieza Digital con acumulados por calibre) |
| **`RC.PD.05`** | `RC.PD.05` | `1lVguGljb-e1ighSVayAx77yfjol6vy1qP1vkizpGLIc` | 1 pestaña por Lote con bloques de 3 cilindros por corrida y mermas |
| **`RC.PD.07`** | `RC.PD.07` | `1z-tkPzDyZ5HG0N3dKcpTmXOj3wPQdxO2ZGzDuPYSX0E` | 1 pestaña por Lote con Kardex continuo Depósito ↔ Sancochado |

---

## 6. ¿Cómo van `03`, `05`, `07` y los Futuros Registros (`02..15`, `RC.CC`, `PPR`) en Supabase?

**La arquitectura en Supabase (`wqyxlhiqicsfvbhecgwe`) ya está 100% definida y lista para escalar a los ~200 registros sin crear una tabla distinta por cada formato.**

Opera sobre **3 tablas maestras relacionales + JSONB indexado** (definidas en [20261203000000_create_produccion_schema.sql](file:///c:/ANTIGRAVITY/INGAMA/supabase/migrations/20261203000000_create_produccion_schema.sql)):

1. **`public.catalogo_registros`** *(Diccionario Maestro)*:
   * Ya tiene precargados los **15 registros de Producción (`RC.PD.01` a `RC.PD.15`)** con su `orden_flujo`, `clasificacion` (`OPERATIVO`, `PPRO`, `PCC`), `etapa_proceso` y `drive_spreadsheet_id`.
   * Para agregar cualquier registro futuro (`RC.PD.08`, `RC.PD.09 PCC-01`, `RC.CC.*`, `PPR.*`), solo se inserta su fila en `catalogo_registros` y se asigna el código al encargado en `usuarios_planta.registros_permitidos`.
2. **`public.lotes_produccion`** *(Eje Único de Trazabilidad)*:
   * Conecta todos los registros alrededor del mismo `lote_id` (`lote_proveedor` ↔ `lote_trazabilidad`).
3. **`public.registros_produccion`** *(Tabla Transaccional Universal de Producción)*:
   * **Columnas relacionales fijas e indexadas** (comunes a `01, 03, 05, 07` y futuros `02..15` para reportes instantáneos y cruces SQL en `v_trazabilidad_produccion`):
     * `lote_id`, `codigo_registro`, `fecha_registro`, `planilla`
     * `responsable_control`, `responsable_seguimiento`
     * `kilos_entrada`, `kilos_salida`, `merma_kg`, `merma_pct`, `total_cajas`
     * `cumple_norma`, `alertas_desvios`
     * `estado_drive`, `drive_spreadsheet_id`, `drive_tab_name`, `origen`
   * **Columna flexible `datos_payload` (`JSONB` con índice GIN)**:
     * Guarda la anatomía quirúrgica propia de cada registro sin alterar la tabla:
       * En **`RC.PD.01`**: `pesadas[]` (hasta 40), `condiciones_transporte`, `resumen`, `firma_control`, `firma_seguimiento`.
       * En **`RC.PD.03`**: `zaranda`, bolsas y kilos de los 5 calibres (`bLarge..bTin`), `otrosKg`, `humedadKg`, firmas.
       * En **`RC.PD.05`**: `proceso_numero`, `presion_caldero`, matriz `cilindros[1..3][calibre]`, `metricas`, firmas.
       * En **`RC.PD.07`**: `tipo_mov` (`INGRESO`/`SALIDA`), `n_plla`, `ingreso{4 calibres}`, `salida{4 calibres con %H, %Corte, Caja}`, firmas.
       * En **futuros registros (`RC.PD.09` Horno PCC-01, `RC.PD.10` Embalado, `RC.PD.11` Sellado, etc.)**: usarán exactamente esta misma tabla `registros_produccion` guardando sus kilos/cajas en las columnas estándar y sus campos específicos (temperaturas de horno, tiempos, calidades de exportación, etc.) dentro de `datos_payload`.

---

## 7. Estructura 2027 Independiente en Google Drive: `SISTEMA INGAMA 2027 Automatizacion`

Para mantener separación total respecto a 2026, toda la operación 2027 vive en la nueva carpeta raíz **`SISTEMA INGAMA 2027 Automatizacion`** (`1BVs3XHGmA-coXXVgfL5Vwf5se8wMPaBK`, dentro de `FSSC_22000_Automatizacion`), con 3 subcarpetas principales:
* **`Datos Producción 2027`** (`1k8jvnGyLOoNdj2guJ_KKWE6ckf87-Qc7`)
* **`Datos Calidad 2027`** (`1c-SqYuB8P9UVLi_u2FWJV2AMDo6OlND0`)
* **`Prerrequisitos 2027`** (`134wg0wzaEKDVisHw3sOkoJKKIMeUiTCd`)

Vinculada en `public.catalogo_registros` (migración [20261207000000_seed_calidad_y_ppr_catalogo.sql](file:///c:/ANTIGRAVITY/INGAMA/supabase/migrations/20261207000000_seed_calidad_y_ppr_catalogo.sql)):

### A. Carpeta `Datos Calidad 2027` (`1c-SqYuB8P9UVLi_u2FWJV2AMDo6OlND0`)
| Código | Clasificación | Nombre Oficial | Google Sheet ID (2027) |
| :--- | :---: | :--- | :--- |
| **`RC.CC.1.1`** | **PPRO-01** | Control % Corte (Chías) — Recepción Almendra | `1Z-DgejXI5w9i_tgGCCdYuLgD5UnjdIhG6ka5wh7DVtI` |
| **`RC.CC.14`** | **PPRO-02** | Control % Humedad MPH Almacenada (≤ 25%) | `1a7PhFGAEd4eVlr8GhBCRXhQ6U3Ibt4q05SO52eHaP-0` |
| **`RC.CC.01`** | **PPRO-04** | Control % Podrida / Ombligo — Seleccionado MPS | `11ObPBPEQs2nIoOSK1xyI2WUhTr9_4TtbbHdn5E5YWz4` |
| **`RC.CC.17`** | **CALIDAD** | Control Sancochado de Almendra en Cáscara (Autoclave) | `1c5lq72y6R7k2LAXEi2uahjJ9Ep_hVAYG_vIrihW_rhg` |
| **`RC.CC.02`** | **PPRO-05** | Control % Chías — Seleccionado Almendra Pelada Cruda | `1y7efGN3o74Rx4Be42EmbWdJ8a6lQ06DQbEI1pnXuPsE` |
| **`RC.CC.04`** | **CALIDAD** | Control de Calidad Almendra Deshidratada por Zarandas | `1IZBYhHimBoEqB2VjPdX_wIm5oa-A7rLY4JgBLIWSkho` |
| **`RC.CC.05`** | **PPRO-06** | Control Calidad Producto Terminado | `1oyfsbAkw9UE86gUVF8pq_WVlVyqR6DJKzE5cvvjVzMA` |
| **`RC.CC.06`** | **CALIDAD** | Control de Integridad de Vacío y Cajas Pinchadas en PT | `1NRiEwktvOeQxfPb0eDVV7mm4LyjmG0gRfR5njvjOlm4` |
| **`RC.CC.07`** | **PCC-02** | Control Detector de Metales | `1vJNrF9UJ7Rv-kUFG4pJRCjP0U0fwvXMkx5HKyHs-avo` |
| **`RC.CC.08`** | **CALIDAD** | Control de Trampas Magnéticas e Inspección de Mallas | `1fz5MWqsXw3uYVETKVsIDDUWv5rlZTgY4aJ2SHoRPIUg` |
| **`RC.CC.09`** | **CALIDAD** | Certificado de Análisis Microbiológico e Inocuidad | `1Q8biUAP5UtwtXe-KbALMA97Ef2yiDGk0s3-nm_N4HtQ` |
| **`RC.CC.10`** | **CALIDAD** | Control Inspección del Contenedor Previo Aceptación | `13pXeHRYUpVSTBAwBFhyTkeUFAdv15-yLaGDFw1YsNhU` |
| **`RC.CC.11`** | **PPRO-07** | Control Embalado de Broken | `1cSIkxHXl7wPy3QE9vdTsSFtQU100V8JFH0uk1r3GXU0` |
| **`RC.CC.13`** | **CALIDAD** | Control Gravimétrico y Balanza de Peso PT | `1DJEAMNxjV_CktC1z3RFAxefCBP2_f9d3VDH35oEAgA4` |

### B. Carpeta `Prerrequisitos 2027` (`134wg0wzaEKDVisHw3sOkoJKKIMeUiTCd`)
| Código / Cláusula | Carpeta / Archivo en Drive 2027 | ID |
| :--- | :--- | :--- |
| **`RC.PP.01`** | Verificación de PPRs — Área Gris (Sheet) | `1C8iCnQGnGauZ1GXKEZ_mnplps2iSk8l4eRDxfebIVbY` |
| **`RC.PP.02`** | Verificación de PPRs — Área Blanca (Sheet) | `1ksuNbjbmqtgKqW7k3PM-L0NQXcCszHCCrMk_M2a74Ac` |
| **`8.2.4 a),b)`** | Infraestructuras | `1aWlaWJZ5i-dJ1ZGe6a-yhrupRKWdUlSL` |
| **`8.2.4 c)`** | Servicios (Aire, Agua, Energía y otros Servicios) | `1cTthpQHv059H41wyOgGiakFbAUL7zfVP` |
| **`8.2.4 d)`** | Servicios Plagas, Eliminación de Residuos | `18uLs_fEBguB4QCuc4vfZ5njYqVT3H-_r` |
| **`8.2.4 e)`** | Idoneidad, Limpieza y Mantenimiento de los Equipos | `1ry5ryIPZnU1bL0pqnkLnSlhOs2xblyVr` |
| **`8.2.4 f)`** | Gestión de Proveedores | `1JNF9ciwtpPGzyeZ6h76ncJKEcFptm0Kx` |
| **`8.2.4 g)`** | Gestión de Materiales Comprados | `1i8n2MxYET0FoHkdHOT_3NwLpTyF8xKNT` |
| **`8.2.4 h)`** | Prevención para la Contaminación Cruzada | `1nSNSyaHFQSvgea-J24MScV6Lg58xHwY4` |
| **`8.2.4 i)`** | Sanitización (Limpieza y Desinfección) | `1TdvUCuTD6eYMTwkHjg2Ya3iWEkGemXDb` |
| **`8.2.4 j)`** | Higiene del Personal | `1PPoHLunwGrH-EAlV7-j6DLr_eTi-M-2h` |
| **`8.2.4 k)`** | Información del Producto - Concientización del Consumidor | `1OZbMMSXc6YDT-4gW8y0juOgwCoB-1A2d` |
| **`8.2.4 Otros`** | Otros Aspectos | `1wVHuuGzGnjS5rw4vcrRKW5EsXtQ3N1eS` |

### C. Inventario Real de Registros Detectados dentro de cada Cláusula PPR (`8.2.4`)
Relevados de las carpetas actuales para ir digitalizándolos en `Prerrequisitos 2027` e `INGAMA Planta`:
* **8.2.4 a),b) Infraestructuras**: `RC.IN.01` (Inspección de Infraestructura por Área).
* **8.2.4 c) Servicios**: `RC.SE.01` (Verificación de Servicios: Aire, Agua, Energía).
* **8.2.4 d) Plagas y Residuos**: `Control de Plagas`, `Eliminación de Desperdicios`, `Eliminación de Residuos`, `RC.VPL.01` (Verificación Plagas y Residuos por Área).
* **8.2.4 e) Equipos**: `RC.EQ.01` (Verificación de Equipos) + Calibraciones.
* **8.2.4 f) Proveedores**: `RC.VPR.01` (Verificación de Proveedores).
* **8.2.4 g) Materiales Comprados**: `RC.IS.01` (Materiales e Insumos), `RC.IS.02` (Material de Embalaje), `RC.VMC.01` (Verificación Materiales Comprados).
* **8.2.4 h) Contaminación Cruzada**: `Materiales Quebradizos` (Madera, Metales, Vidrios/Plásticos por área).
* **8.2.4 i) Sanitización (L+D)**: `RC.LD.01` (Limpieza y Desinfección — 32 áreas operativas) + `RC.VLD.01` (Verificación L+D).
* **8.2.4 j) Higiene del Personal**: `RC.HP.02` (Entrega/Devolución EPP), `RC.HP.03` (Higiene Personal — Elmo), `RC.HP.04` (Control de Enfermedades), `RC.HP.05` (Lavado de Ropa), `RC.VHP.01` (Verificación Higiene Personal).
* **8.2.4 k) Información del Producto**: `RC.VIC.01` (Verificación Información del Producto / Consumidor).
* **8.2.4 Otros Aspectos**: Almacenamiento, Transporte, Food Defense / Fraude.
