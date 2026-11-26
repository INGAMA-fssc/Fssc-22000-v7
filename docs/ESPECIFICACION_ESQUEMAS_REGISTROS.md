# 🧬 ESPECIFICACIÓN TÉCNICA: MOTOR DE ESQUEMAS JSON PARA REGISTROS INGAMA
## Sistema de Digitalización de Planta y Cumplimiento FSSC 22000 v6

---

## 1. Visión y Propósito

El sistema de registros de INGAMA requiere digitalizar más de 200 formatos normativos que abarcan:
* **Control de Calidad (RC.CC)**: Humedad, defectos, pesos, liberación de lotes.
* **Control de Producción (RC.PD)**: Rendimientos, mermas, paradas de línea, tolva.
* **Trazabilidad 360° (RC.TR)**: Vínculo materia prima -> proceso -> despacho.
* **Prerrequisitos FSSC 22000 § 8.2.4 (PPRs)**:
  * Control de Plagas (45 trampas de roedores, 13 de insectos, 2 de aves).
  * Inspección de Vidrios y Plásticos Quebradizos.
  * Sanitización y Limpieza POES (concentraciones ppm, hisopados).
  * Gestión de Residuos, Desperdicios y Efluentes.
  * Mantenimiento e Idoneidad de Equipos.

Para no programar 200 pantallas individuales en la app (lo cual sería inmanejable e insostenible), implementamos una arquitectura **Data-Driven (Schema-Driven UI)**.
Un **único motor de interfaz** en la App Web/Android lee el archivo JSON correspondiente y genera dinámicamente la interfaz, las validaciones, la captura offline y la exportación ordenada hacia Google Sheets y Google Drive.

---

## 2. Clasificación Oficial FSSC 22000: Matriz de PPRO, PCC y Calidad

El sistema clasifica estrictamente los registros bajo el Plan HACCP y Control Operacional en 3 niveles:

### A. Los 7 Prerrequisitos Operativos (PPRO)
| Código | Clasificación | Nombre Oficial del Registro | Punto de Control / Límite Crítico | Google Sheet ID |
| :---: | :---: | :--- | :--- | :--- |
| **`RC.CC.1.1`** | **PPRO-1** | Control % Corte (Chías) - Recepción Almendra | Chías de corte < 20 unid. / % Corte Chías | `1YhGfSrQ3YtOL535wnerlmCYNxPni8ThzX41WDfy-Fs4` |
| **`RC.CC.14`** | **PPRO-02** | Control % Humedad MPH Almacenada | Humedad MPH ≤ 25.0% (anti-aflatoxina) | `16mBCHcPztf_YGDI_zqmU5idmzllhw40-rIpyleZgLI0` |
| **`RC.PD.05`** | **PPRO-03** | Control de Ingreso de Almendra a Cilindros | Rango humedad: 12.0% - 18.0% | `1l_WaU1PekIp_Cyk79jGhEGhtZkWJ0X6pOnupCnAhSQQ` |
| **`RC.CC.01`** | **PPRO-04** | Control % Podrida / Ombligo - Seleccionado MPS | % Podrida < 3.0% en Lona | `1d0prT3LWszhEhg4zvmgBxQf4bxrLz_e7kF8AAhNijcE` |
| **`RC.CC.02`** | **PPRO-05** | Control % Chías - Seleccionado Almendra Pelada Cruda | Pedazos < 4.0%, Chía < 3.0% | `180CSHCjVKgng9xKAYFTthUfNr_qhNKeGuEXjIPF7tLU` |
| **`RC.CC.05`** | **PPRO-06** | Control Calidad Producto Terminado | Dañadas < 5.0%, Sev < 4.0%, Mat. Ext = Ausente | `19tAPT8hR8gUziLQNxVL5V0eo866C4IUr9ljzXWI5mnA` |
| **`RC.CC.11`** | **PPRO-07** | Control Embalado de Broken | Chías Broken < 2.0% | `1apbRKPoVq8OXEYfGviZXBRkMvGc-W9Rdy--9RwDXVwI` |

### B. Los 2 Puntos Críticos de Control (PCC)
| Código | Clasificación | Nombre Oficial del Registro | Límite Crítico FSSC Innegociable | Google Sheet ID |
| :---: | :---: | :--- | :--- | :--- |
| **`RC.PD.09`** | **PCC-01** | Control de Almendra Pelada Deshidratada (Horno) | T° = 75 - 80 ºC, t = 8-24 h, % Humedad Final ≤ 4.5% | `1Ruel5WGlQtLjHIdXsX3LhV6bI3VaxiI4rk_C5qCNvlU` |
| **`RC.CC.07`** | **PCC-02** | Control Detector de Metales | Patrones Fe 3.0mm, No-Fe 3.5mm, SS (Inox) 4.0mm (100% atrapa) | `1o9WflLxWc2CzcMb_kbXVAq7aGCvfWDx-aVqKAkDsRR0` |

### C. Controles de Calidad Operacional Complementarios
Todos los demás registros corresponden a **Control de Calidad** comercial, físico y metrológico:
* **`RC.CC.04`**: Control de Calidad Almendra Deshidratada por Zarandas.
* **`RC.CC.06`**: Control de Integridad de Vacío y Cajas Pinchadas en PT.
* **`RC.CC.08`**: Control de Trampas Magnéticas e Inspección de Mallas.
* **`RC.CC.09`**: Certificado de Análisis Microbiológico e Inocuidad (Aflatoxinas de laboratorio).
* **`RC.CC.13`**: Control Gravimétrico y Balanza de Peso PT (Balanza AE-11, Peso Neto ≥ 19.80 kg).

---

## 3. Anatomía de un Esquema JSON Universal

Todo esquema de registro en INGAMA cuenta con 4 bloques estándar:

```json
{
  "$schema": "https://ingama.pe/schemas/v1/registro.json",
  "metadata": { ... },
  "encabezado": [ ... ],
  "cuerpo": { ... },
  "cierre_auditoria": [ ... ],
  "destino_google_drive": { ... }
}
```

### Bloque A: `metadata` (Identificación y Gobierno de Datos)
Define la identidad del registro, su versión normativa y los permisos de acceso.

| Atributo | Tipo | Descripción | Ejemplo |
| :--- | :--- | :--- | :--- |
| `codigo` | `string` | Código unívoco del registro | `"RC.CC.05"` o `"PPR.PLAGAS.01"` |
| `modulo` | `enum` | Categoría operativa | `"CALIDAD"`, `"PRODUCCION"`, `"PPR"`, `"TRAZABILIDAD"` |
| `titulo` | `string` | Título oficial en manual de calidad | `"Monitoreo en Línea de Humedad y Defectos"` |
| `version_fssc` | `string` | Versión del documento aprobada | `"Rev. 04 / 2026"` |
| `frecuencia` | `string` | Periodicidad del llenado | `"Cada 2 horas"`, `"Por turno"`, `"Semanal"` |
| `roles_permitidos`| `array` | Perfiles autorizados a llenar | `["inspector_calidad", "supervisor"]` |

### Bloque B: `encabezado` (Contexto Operacional)
Campos fijos comunes a la mayoría de los formatos de planta:
* Selección del **Lote Activo** (obtenido dinámicamente de la API de Lotes en Planta).
* **Fecha y Hora** (auto-generada pero auditable).
* **Línea de producción** o **Área / Galpón**.
* **Turno** (Mañana, Tarde, Noche).

### Bloque C: `cuerpo` (El Formato Específico)
Soporta dos modalidades de interfaz:
1. **Campos Directos (`tipo: "formulario_lineal"`)**: Ideal para análisis puntuales de calidad (muestreos, mediciones continuas).
2. **Tabla Matricial / Repetitiva (`tipo: "matriz_checklist"`)**: Vital para inspección de múltiples elementos en serie (ej. 45 trampas de plagas, 30 luminarias/vidrios, 12 puntos de limpieza).

### Bloque D: `cierre_auditoria` (Validez Legal FSSC 22000)
* Firma digital en pantalla táctil del responsable.
* Foto de evidencia obligatoria si hubo desvíos o incidencias.
* Visto Bueno (VoBo) del Supervisor de Calidad / Jefe de Planta.

### Bloque E: `destino_google_drive` (Mapeo de Almacenamiento)
Indica al backend exactamente en qué archivo y carpeta de tu Google Drive debe guardarse el dato y su PDF:
* `spreadsheet_id`: ID del Google Sheet.
* `sheet_name`: Nombre de la pestaña.
* `drive_folder_id`: Carpeta de almacenamiento para fotos y PDFs firmados.
* `mapping_columns`: Correspondencia exacta entre el campo del JSON y la columna de la hoja (`A`, `B`, `C`...).

---

## 3. Catálogo de Tipos de Campos Soportados

El motor de la app interpreta los siguientes tipos de entrada (`type`):

1. **`number`**: Captura numérica con validación de rango crítico (`min`, `max`, `alerta_amarilla`, `alerta_roja`).
2. **`text` / `textarea`**: Observaciones y justificaciones.
3. **`select` / `radio`**: Opciones predefinidas (ej. `["Conforme", "No Conforme", "En Reparación"]`).
4. **`dynamic_catalog`**: Opciones traídas desde el backend (lotes activos, proveedores, operarios en turno).
5. **`checklist_toggle`**: Switch binario rápido (`OK` / `FALLO`), optimizado para uso con guantes.
6. **`camera`**: Abre la cámara del dispositivo móvil; comprime la imagen a WebP para no saturar memoria.
7. **`signature`**: Lienzo táctil para firma del operario o auditor.
8. **`barcode_scan`**: Lector de código de barras / QR para validar etiquetas de insumos y lotes.

---

## 4. Ejemplos Reales de Esquemas para INGAMA

### Ejemplo 1: Calidad en Proceso — `RC.CC.05` (Humedad y Defectos)
```json
{
  "metadata": {
    "codigo": "RC.CC.05",
    "modulo": "CALIDAD",
    "titulo": "Control de Humedad y Calidad en Línea",
    "version": "v4.0",
    "frecuencia": "Cada 2 horas"
  },
  "encabezado": [
    { "id": "lote_codigo", "label": "Lote en Proceso", "type": "dynamic_catalog", "source": "/api/v1/lotes/activos", "required": true },
    { "id": "linea", "label": "Línea de Proceso", "type": "select", "options": ["Línea A - Beneficiado", "Línea B - Selección", "Línea C - Envasado"], "required": true },
    { "id": "inspector", "label": "Inspector", "type": "text", "auto": "current_user", "read_only": true }
  ],
  "cuerpo": {
    "tipo": "formulario_lineal",
    "campos": [
      {
        "id": "humedad_pct",
        "label": "Porcentaje de Humedad (%)",
        "type": "number",
        "step": 0.01,
        "required": true,
        "limites_control": {
          "min_critico": 10.0,
          "max_critico": 14.5,
          "optimo_min": 11.5,
          "optimo_max": 13.5
        },
        "alerta_fuera_rango": "¡PELIGRO! Humedad fuera de estándar FSSC 22000. Re-muestrear y avisar a Jefe de Turno."
      },
      {
        "id": "defectos_grano_partido_pct",
        "label": "Granos Partidos (%)",
        "type": "number",
        "step": 0.1,
        "max": 5.0,
        "required": true
      },
      {
        "id": "materia_extrana_detectada",
        "label": "¿Presencia de Materia Extraña?",
        "type": "select",
        "options": ["NO", "SÍ"],
        "default": "NO",
        "condicional": {
          "si_es": "SÍ",
          "mostrar_campos": ["tipo_materia_extrana", "foto_hallazgo", "accion_correctiva"]
        }
      },
      { "id": "tipo_materia_extrana", "label": "Detalle de Materia Extraña", "type": "text", "visible": false },
      { "id": "foto_hallazgo", "label": "Foto de Evidencia", "type": "camera", "visible": false },
      { "id": "accion_correctiva", "label": "Acción Inmediata Adoptada", "type": "textarea", "visible": false }
    ]
  },
  "cierre_auditoria": [
    { "id": "observaciones_turno", "label": "Observaciones Generales", "type": "textarea" },
    { "id": "firma_inspector", "label": "Firma del Inspector", "type": "signature", "required": true }
  ],
  "destino_google_drive": {
    "spreadsheet_id": "1CqMlL6QoA9wGanTfxMO4tuZ5Nm7o_aDC",
    "sheet_name": "RC.CC.05_Humedad",
    "columnas_orden": [
      "timestamp", "lote_codigo", "linea", "inspector", 
      "humedad_pct", "defectos_grano_partido_pct", "materia_extrana_detectada", 
      "tipo_materia_extrana", "foto_hallazgo_url", "accion_correctiva", "observaciones_turno", "firma_url"
    ]
  }
}
```

---

### Ejemplo 2: Prerrequisito FSSC § 8.2.4_c — Control de Plagas (`PPR.PLAGAS.01`)
Formato matricial de alta velocidad para revisar 45 trampas en minutos:

```json
{
  "metadata": {
    "codigo": "PPR.PLAGAS.01",
    "modulo": "PRERREQUISITOS",
    "titulo": "Inspección de Estaciones de Control de Plagas",
    "version": "v2.1",
    "frecuencia": "Semanal"
  },
  "encabezado": [
    { "id": "fecha_inspeccion", "label": "Fecha", "type": "date", "default": "today" },
    { "id": "tecnico_responsable", "label": "Técnico / Inspector", "type": "text", "required": true }
  ],
  "cuerpo": {
    "tipo": "matriz_checklist",
    "identificador_fila": "numero_trampa",
    "filas": [
      { "id": "T-01", "ubicacion": "Perímetro Exterior Norte - Silos", "tipo": "Cebadero Roedores" },
      { "id": "T-02", "ubicacion": "Perímetro Exterior Norte - Almacén", "tipo": "Cebadero Roedores" },
      { "id": "T-03", "ubicacion": "Zona de Recepción Materia Prima", "tipo": "Trampa de Golpe" },
      { "id": "UV-01", "ubicacion": "Ingreso Sala Envasado", "tipo": "Luz UV Insectos" }
    ],
    "columnas_evaluacion": [
      {
        "id": "estado_estacion",
        "label": "Estado Físico",
        "type": "select",
        "options": ["Correcto", "Dañada", "Obstruida", "Extraviada"],
        "default": "Correcto"
      },
      {
        "id": "consumo_cebo",
        "label": "Consumo de Cebo",
        "type": "select",
        "options": ["Sin Consumo (0%)", "Parcial (50%)", "Total (100%)"],
        "default": "Sin Consumo (0%)"
      },
      {
        "id": "captura_detectada",
        "label": "¿Captura?",
        "type": "checklist_toggle",
        "default": false,
        "accion_si_true": { "requerir_foto": true, "requerir_cantidad": true }
      },
      {
        "id": "cantidad_capturada",
        "label": "Cantidad Indiv.",
        "type": "number",
        "default": 0
      },
      {
        "id": "foto_incidencia",
        "label": "Foto",
        "type": "camera"
      }
    ]
  },
  "cierre_auditoria": [
    { "id": "conclusiones", "label": "Diagnóstico de Actividad de Plagas", "type": "textarea" },
    { "id": "firma_inspector", "label": "Firma del Técnico", "type": "signature", "required": true },
    { "id": "firma_jefe_calidad", "label": "VoBo Jefe de Calidad", "type": "signature", "required": true }
  ],
  "destino_google_drive": {
    "spreadsheet_id": "1KC_7lW_0bVC50n_SO1tp2ja65GGhEJl8",
    "sheet_name": "Monitoreo_Trampas",
    "modo_guardado": "un_registro_por_fila_de_matriz"
  }
}
```

---

### Ejemplo 3: Prerrequisito FSSC § 8.2.4_g — Inspección de Vidrios y Materiales Quebradizos (`PPR.VIDRIOS.01`)
```json
{
  "metadata": {
    "codigo": "PPR.VIDRIOS.01",
    "modulo": "PRERREQUISITOS",
    "titulo": "Monitoreo de Vidrios, Plásticos Duros y Materiales Quebradizos",
    "version": "v1.5",
    "frecuencia": "Mensual / Pre-operacional"
  },
  "cuerpo": {
    "tipo": "matriz_checklist",
    "identificador_fila": "id_elemento",
    "filas": [
      { "id": "V-L1-01", "area": "Línea 1 - Tolva", "descripcion": "Visor de acrílico de inspección" },
      { "id": "LUM-L1-02", "area": "Línea 1 - Mesa Selección", "descripcion": "Luminaria LED con protección anti-astillable" },
      { "id": "MAN-Z-03", "area": "Zaranda de Limpieza", "descripcion": "Manómetro con cristal templado" }
    ],
    "columnas_evaluacion": [
      {
        "id": "condicion",
        "label": "Condición",
        "type": "select",
        "options": ["Íntegro (OK)", "Fisurado / Astillado", "Roto / Faltante"],
        "default": "Íntegro (OK)"
      },
      {
        "id": "accion_inmediata",
        "label": "Acción Inmediata",
        "type": "text",
        "condicion_alerta": "Si es distinto de 'Íntegro (OK)', detonar protocolo de paro y retención de lote"
      },
      { "id": "foto_rotura", "label": "Foto de Rotura", "type": "camera" }
    ]
  },
  "destino_google_drive": {
    "spreadsheet_id": "1T6PNKk6TBl3cmxpguVMTzeEW7_xM_rfN",
    "sheet_name": "Registro_Vidrios_Mensual"
  }
}
```

---

## 5. Ventajas Estratégicas de esta Arquitectura para INGAMA

1. **Escalabilidad Inmediata**: Para dar de alta los 200 registros (Sanitización POES, Control de Residuos, Paradas de Producción, Mantenimiento preventivo), únicamente se crea un nuevo archivo `.json`.
2. **Cero Retoque de Código**: No hay que recompilar la aplicación móvil ni reprogramar pantallas en React o Flutter.
3. **Validación Preventiva en Origen**: La app no permite al operario guardar datos si falta un campo crítico o si un valor viola la norma FSSC 22000 sin su debida justificación y foto.
4. **Mapeo Automático a Google Drive**: El backend procesa el JSON recibido y usa la API de Google Sheets y Drive para insertar las filas y guardar los archivos PDF correspondientes sin intervención manual.
