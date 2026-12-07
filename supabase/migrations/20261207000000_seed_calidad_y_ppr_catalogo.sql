-- =====================================================================
-- MIGRACIÓN: CATÁLOGO 2027 DE CALIDAD (RC.CC) Y PRERREQUISITOS (PPR 8.2.4)
-- Conecta todos los IDs reales de Datos Calidad 2027 y Prerrequisitos 2027
-- =====================================================================

INSERT INTO public.catalogo_registros (
    codigo_registro, nombre, modulo, clasificacion, etapa_proceso, orden_flujo,
    drive_spreadsheet_id, metodo_busqueda, limites_criticos, activo
) VALUES
-- ── 14 REGISTROS DE CONTROL DE CALIDAD (RC.CC) — Datos Calidad 2027 ──
('RC.CC.1.1', 'Control % Corte (Chías) — Recepción Almendra', 'CALIDAD', 'PPRO', 'CC_01_RECEPCION', 101,
 '1Z-DgejXI5w9i_tgGCCdYuLgD5UnjdIhG6ka5wh7DVtI', 'PESTANA_LOTE',
 '{"ppro":"PPRO-01","descripcion":"Chías de corte < 20 unid. / Control % Corte Chías en recepción"}'::jsonb, true),

('RC.CC.14', 'Control % Humedad MPH Almacenada', 'CALIDAD', 'PPRO', 'CC_02_ALMACEN_MPH', 102,
 '1a7PhFGAEd4eVlr8GhBCRXhQ6U3Ibt4q05SO52eHaP-0', 'PESTANA_LOTE',
 '{"ppro":"PPRO-02","descripcion":"Humedad MPH <= 25.0% (prevención de aflatoxinas)"}'::jsonb, true),

('RC.CC.01', 'Control % Podrida / Ombligo — Seleccionado MPS', 'CALIDAD', 'PPRO', 'CC_03_SELECCION_MPS', 103,
 '11ObPBPEQs2nIoOSK1xyI2WUhTr9_4TtbbHdn5E5YWz4', 'PESTANA_LOTE',
 '{"ppro":"PPRO-04","descripcion":"% Podrida < 3.0% en Lona"}'::jsonb, true),

('RC.CC.17', 'Control Sancochado de Almendra en Cáscara (Autoclave)', 'CALIDAD', 'CALIDAD', 'CC_04_SANCOCHADO', 104,
 '1c5lq72y6R7k2LAXEi2uahjJ9Ep_hVAYG_vIrihW_rhg', 'PESTANA_LOTE',
 '{"descripcion":"Control de presión manómetro distribuidor y autoclave en sancochado"}'::jsonb, true),

('RC.CC.02', 'Control % Chías — Seleccionado Almendra Pelada Cruda', 'CALIDAD', 'PPRO', 'CC_05_SELECCION_CRUDA', 105,
 '1y7efGN3o74Rx4Be42EmbWdJ8a6lQ06DQbEI1pnXuPsE', 'PESTANA_LOTE',
 '{"ppro":"PPRO-05","descripcion":"Pedazos < 4.0%, Chía < 3.0%"}'::jsonb, true),

('RC.CC.04', 'Control de Calidad Almendra Deshidratada por Zarandas', 'CALIDAD', 'CALIDAD', 'CC_06_DESHIDRATADO', 106,
 '1IZBYhHimBoEqB2VjPdX_wIm5oa-A7rLY4JgBLIWSkho', 'PESTANA_LOTE',
 '{"descripcion":"Control de humedad y defectos de almendra deshidratada por zarandas"}'::jsonb, true),

('RC.CC.05', 'Control Calidad Producto Terminado', 'CALIDAD', 'PPRO', 'CC_07_PRODUCTO_TERMINADO', 107,
 '1oyfsbAkw9UE86gUVF8pq_WVlVyqR6DJKzE5cvvjVzMA', 'PESTANA_LOTE',
 '{"ppro":"PPRO-06","descripcion":"Dañadas < 5.0%, Severas < 4.0%, Materia Extraña = Ausente"}'::jsonb, true),

('RC.CC.06', 'Control de Integridad de Vacío y Cajas Pinchadas en PT', 'CALIDAD', 'CALIDAD', 'CC_08_VACIO_PT', 108,
 '1NRiEwktvOeQxfPb0eDVV7mm4LyjmG0gRfR5njvjOlm4', 'PESTANA_LOTE',
 '{"descripcion":"Verificación de sellado al vacío y cajas pinchadas en producto terminado"}'::jsonb, true),

('RC.CC.07', 'Control Detector de Metales (PCC-02)', 'CALIDAD', 'PCC', 'CC_09_DETECTOR_METALES', 109,
 '1vJNrF9UJ7Rv-kUFG4pJRCjP0U0fwvXMkx5HKyHs-avo', 'PESTANA_LOTE',
 '{"pcc":"PCC-02","descripcion":"Patrones Fe 3.0mm, No-Fe 3.5mm, SS (Inox) 4.0mm — 100% rechazo obligatorio"}'::jsonb, true),

('RC.CC.08', 'Control de Trampas Magnéticas e Inspección de Mallas', 'CALIDAD', 'CALIDAD', 'CC_10_IMANES_MALLAS', 110,
 '1fz5MWqsXw3uYVETKVsIDDUWv5rlZTgY4aJ2SHoRPIUg', 'PESTANA_LOTE',
 '{"descripcion":"Inspección de integridad de mallas y partículas metálicas en trampas magnéticas"}'::jsonb, true),

('RC.CC.09', 'Certificado de Análisis Microbiológico e Inocuidad (Aflatoxinas)', 'CALIDAD', 'CALIDAD', 'CC_11_LABORATORIO', 111,
 '1Q8biUAP5UtwtXe-KbALMA97Ef2yiDGk0s3-nm_N4HtQ', 'PESTANA_LOTE',
 '{"descripcion":"Resultados de laboratorio microbiológico y límites de aflatoxinas para liberación"}'::jsonb, true),

('RC.CC.10', 'Control Inspección del Contenedor Previo Aceptación', 'CALIDAD', 'CALIDAD', 'CC_12_CONTENEDOR', 112,
 '13pXeHRYUpVSTBAwBFhyTkeUFAdv15-yLaGDFw1YsNhU', 'PESTANA_LOTE',
 '{"descripcion":"Inspección higiénica, estructural y libre de plagas del contenedor antes de carga"}'::jsonb, true),

('RC.CC.11', 'Control Embalado de Broken', 'CALIDAD', 'PPRO', 'CC_13_BROKEN', 113,
 '1cSIkxHXl7wPy3QE9vdTsSFtQU100V8JFH0uk1r3GXU0', 'PESTANA_LOTE',
 '{"ppro":"PPRO-07","descripcion":"Chías Broken < 2.0%"}'::jsonb, true),

('RC.CC.13', 'Control Gravimétrico y Balanza de Peso PT', 'CALIDAD', 'CALIDAD', 'CC_14_PESO_PT', 114,
 '1DJEAMNxjV_CktC1z3RFAxefCBP2_f9d3VDH35oEAgA4', 'PESTANA_LOTE',
 '{"descripcion":"Balanza AE-11 — Peso Neto >= 19.80 kg por caja"}'::jsonb, true),

-- ── 13 REGISTROS / CLÁUSULAS DE PRERREQUISITOS (PPR — FSSC 22000 § 8.2.4) ──
('RC.PP.01', 'Verificación de PPRs — Área Gris', 'PPR', 'PPR', 'PPR_VERIF_GRIS', 201,
 '1C8iCnQGnGauZ1GXKEZ_mnplps2iSk8l4eRDxfebIVbY', 'CONSOLIDADO',
 '{"descripcion":"Checklist periódico de verificación de Prerrequisitos en Área Gris"}'::jsonb, true),

('RC.PP.02', 'Verificación de PPRs — Área Blanca', 'PPR', 'PPR', 'PPR_VERIF_BLANCA', 202,
 '1ksuNbjbmqtgKqW7k3PM-L0NQXcCszHCCrMk_M2a74Ac', 'CONSOLIDADO',
 '{"descripcion":"Checklist periódico de verificación de Prerrequisitos en Área Blanca"}'::jsonb, true),

('PPR.8.2.4.AB', '8.2.4 a),b) Infraestructuras', 'PPR', 'PPR', 'PPR_824_AB', 203,
 '1aWlaWJZ5i-dJ1ZGe6a-yhrupRKWdUlSL', 'CONSOLIDADO',
 '{"clausula":"8.2.4 a),b)","descripcion":"Infraestructura, layout, pisos, paredes y separación de áreas"}'::jsonb, true),

('PPR.8.2.4.C', '8.2.4 c) Servicios (Aire, Agua, Energía y otros)', 'PPR', 'PPR', 'PPR_824_C', 204,
 '1cTthpQHv059H41wyOgGiakFbAUL7zfVP', 'CONSOLIDADO',
 '{"clausula":"8.2.4 c)","descripcion":"Control de potabilidad de agua, aire comprimido y energía"}'::jsonb, true),

('PPR.8.2.4.D', '8.2.4 d) Servicios Plagas y Eliminación de Residuos', 'PPR', 'PPR', 'PPR_824_D', 205,
 '18uLs_fEBguB4QCuc4vfZ5njYqVT3H-_r', 'CONSOLIDADO',
 '{"clausula":"8.2.4 d)","descripcion":"Control de plagas (45 roedores, 13 insectos, 2 aves) y residuos"}'::jsonb, true),

('PPR.8.2.4.E', '8.2.4 e) Idoneidad, Limpieza y Mantenimiento de Equipos', 'PPR', 'PPR', 'PPR_824_E', 206,
 '1ry5ryIPZnU1bL0pqnkLnSlhOs2xblyVr', 'CONSOLIDADO',
 '{"clausula":"8.2.4 e)","descripcion":"Mantenimiento preventivo/correctivo y calibración de equipos"}'::jsonb, true),

('PPR.8.2.4.F', '8.2.4 f) Gestión de Proveedores', 'PPR', 'PPR', 'PPR_824_F', 207,
 '1JNF9ciwtpPGzyeZ6h76ncJKEcFptm0Kx', 'CONSOLIDADO',
 '{"clausula":"8.2.4 f)","descripcion":"Evaluación y seguimiento de proveedores aprobados"}'::jsonb, true),

('PPR.8.2.4.G', '8.2.4 g) Gestión de Materiales Comprados', 'PPR', 'PPR', 'PPR_824_G', 208,
 '1i8n2MxYET0FoHkdHOT_3NwLpTyF8xKNT', 'CONSOLIDADO',
 '{"clausula":"8.2.4 g)","descripcion":"Recepción e inspección de insumos y materiales de empaque"}'::jsonb, true),

('PPR.8.2.4.H', '8.2.4 h) Prevención para la Contaminación Cruzada', 'PPR', 'PPR', 'PPR_824_H', 209,
 '1nSNSyaHFQSvgea-J24MScV6Lg58xHwY4', 'CONSOLIDADO',
 '{"clausula":"8.2.4 h)","descripcion":"Segregación de alérgenos, vidrios/plásticos quebradizos y flujos"}'::jsonb, true),

('PPR.8.2.4.I', '8.2.4 i) Sanitización (Limpieza y Desinfección)', 'PPR', 'PPR', 'PPR_824_I', 210,
 '1TdvUCuTD6eYMTwkHjg2Ya3iWEkGemXDb', 'CONSOLIDADO',
 '{"clausula":"8.2.4 i)","descripcion":"POES de limpieza y desinfección, concentraciones ppm y verificación"}'::jsonb, true),

('PPR.8.2.4.J', '8.2.4 j) Higiene del Personal', 'PPR', 'PPR', 'PPR_824_J', 211,
 '1PPoHLunwGrH-EAlV7-j6DLr_eTi-M-2h', 'CONSOLIDADO',
 '{"clausula":"8.2.4 j)","descripcion":"Control diario de indumentaria, lavado de manos y estado de salud"}'::jsonb, true),

('PPR.8.2.4.K', '8.2.4 k) Información del Producto / Concientización del Consumidor', 'PPR', 'PPR', 'PPR_824_K', 212,
 '1OZbMMSXc6YDT-4gW8y0juOgwCoB-1A2d', 'CONSOLIDADO',
 '{"clausula":"8.2.4 k)","descripcion":"Rotulado, alérgenos y trazabilidad de etiquetas"}'::jsonb, true),

('PPR.8.2.4.OTROS', '8.2.4 Otros Aspectos (Almacenamiento / Defensa Alimentaria)', 'PPR', 'PPR', 'PPR_824_OTROS', 213,
 '1wVHuuGzGnjS5rw4vcrRKW5EsXtQ3N1eS', 'CONSOLIDADO',
 '{"clausula":"8.2.4 Otros","descripcion":"Almacenamiento, transporte, Food Defense y fraude alimentario"}'::jsonb, true)

ON CONFLICT (codigo_registro) DO UPDATE SET
    nombre = EXCLUDED.nombre,
    modulo = EXCLUDED.modulo,
    clasificacion = EXCLUDED.clasificacion,
    etapa_proceso = EXCLUDED.etapa_proceso,
    orden_flujo = EXCLUDED.orden_flujo,
    drive_spreadsheet_id = EXCLUDED.drive_spreadsheet_id,
    limites_criticos = EXCLUDED.limites_criticos,
    activo = true,
    updated_at = now();
