# PRE-REQUISITOS INGAMA DASHBOARD 2026
## 11 Cláusulas FSSC 22000 v6 § 8.2.4 (ISO/TS 22002-1)

### Instalación Rápida
```bash
git clone https://github.com/moronever21-dot/INGAMA.git
cd INGAMA
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python quickstart.py
```

---

## 1. Infraestructuras (8.2.4_a)
**Localización, diseño, construcción y mantenimiento de instalaciones**

- Layout de planta según flujo operacional
- Separación de áreas según riesgo
- Accesos y flujo de personal controlado
- Validación de construcción y reparaciones
- ID Sheet: `1CqMlL6QoA9wGanTfxMO4tuZ5Nm7o_aDC`

---

## 2. Servicios - Aire, Agua, Energía (8.2.4_b)
**Disponibilidad y control de servicios esenciales**

- Aire comprimido sin contaminantes
- Agua potable y no potable segregadas
- Tratamiento de efluentes
- Energía eléctrica con protección
- Monitoreo continuo de disponibilidad
- ID Sheet: `1Lw-ijZ_-tX3ev-T1iDFbsrpP5mzjbmAv`

---

## 3. Control de Plagas y Residuos (8.2.4_c)
**Plan de control integrado de plagas y gestión de residuos**

- Roedores: 45 trampas, 26 áreas
- Insectos: 13 trampas, 7 áreas  
- Aves: 2 trampas, 2 áreas
- Gestión de residuos cumplimiento: § 8.2.7
- Monitoreo y registros
- ID Sheet: `1KC_7lW_0bVC50n_SO1tp2ja65GGhEJl8`

---

## 4. Idoneidad de Mantenimiento y Equipos (8.2.4_d)
**Validación de equipos y procedimientos de mantenimiento**

- Calibración periódica
- Idoneidad de equipos para productos
- Mantenimiento preventivo y correctivo
- Registros de validación
- Personal calificado
- ID Sheet: `1n9ylyLGgUFhYKalgMgv_b6RESMAw8DMX`

---

## 5. Gestión de Proveedores (8.2.4_e)
**Selección, evaluación y control de proveedores**

- Especificación de requerimientos
- Auditoría de proveedores
- Certificados y conformidades
- Reclamos y seguimiento
- Reevaluación periódica
- ID Sheet: `1u-4TuZshjuxdYpCzeEpQLOI68bN_HvnM`

---

## 6. Gestión de Materiales Comprados (8.2.4_f)
**Control de especificación de materiales e ingredientes**

- Especificación técnica clara
- Certificados de análisis
- Inspección de recepción
- Almacenamiento seguro
- Trazabilidad completa
- ID Sheet: `1UaVEp4FGgVTCDPAVJCjK8s7yMHOG_NzS`

---

## 7. Prevención Contaminación Cruzada (8.2.4_g)
**Diseño y procedimientos para evitar contaminación**

- Segregación de productos
- Flujos de trabajo separados
- Materiales de contacto adecuados
- Cambios de ropa y equipos
- Cleaning validation
- ID Sheet: `1T6PNKk6TBl3cmxpguVMTzeEW7_xM_rfN`

---

## 8. Sanitización (8.2.4_h)
**Limpieza y desinfección efectiva de áreas y equipos**

- Programa de sanitización
- Productos y concentraciones validadas
- Frecuencia según riesgo
- Cumplimiento general: 21.0%
- Auditoría de limpieza
- ID Sheet: `1mtlAM2ScbzRYjNUA3so7ltkkQSUAWfZJ`

---

## 9. Higiene del Personal (8.2.4_i)
**Capacitación, equipo y salud de personal**

- Cumplimiento general: 55.9%
- Entrenamiento en HACCP y buenas prácticas
- Equipos de protección personal
- Salud e higiene
- Capacitación de nuevas prácticas
- ID Sheet: `1RVvVPejRZSonvtkfLkFueuZq-diFXKYp`

---

## 10. Información del Producto (8.2.4_j)
**Trazabilidad y etiquetado del producto**

- Identificación clara del producto
- Etiquetado correcto y legible
- Declaraciones nutricionales
- Alertas de alérgenos
- Trazabilidad lote a lote
- ID Sheet: `1s9RTgG0474_ig4K0VBWu_wFtih9kKBCw`

---

## 11. Otros Aspectos (8.2.4_k)
**Transporte, almacenamiento y aspectos complementarios**

- Vehículos y condiciones de transporte
- Almacenamiento en condiciones controladas
- Protección contra adulteración
- Gestión de devoluciones
- Procedimientos de crisis
- ID Sheet: `1SGCMllVypdEb7EUtY3-BlG6BKA8VQAVs`

---

## Requisitos Mínimos

| Componente | Requisito |
|-----------|-----------|
| Python | 3.12+ |
| RAM | 8 GB |
| Almacenamiento | 2 GB libres |
| SO | Windows 10+, macOS 10.14+, Linux |
| Internet | Conexión para Google Sheets |

## Ejecución

```bash
# Opción 1: Menú interactivo
python quickstart.py

# Opción 2: Directo
python -m uvicorn backend.main:app --reload --port 8000
```

**Dashboard**: http://localhost:8000

## Verificación

```bash
python verify_prerequisites.py
```

**Contacto**: INGAMA | FSSC 22000 v6 | https://github.com/moronever21-dot/INGAMA
