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
| **`RC.PD.03`** | `RC.PD.03` | `1MHFf_S64MDX3ESzyv1UFwDOWK1SfIHxHKXrAQvaTZ9Q` | 1 pestaña por Lote (`RG 01-CV`, ...) con fórmulas `=Bol*60` y saldos |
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
