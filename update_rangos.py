
import codecs

with codecs.open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'r', 'utf-8') as f:
    content = f.read()

old = """RANGOS_PLANILLAS_LOTES = {
    'RG 01-CV': (1, 8),
    'RG 02-CV': (9, 14),
    'BSI 01-26': (15, 21),
    'DA 01-CV': (22, 28),
    'AA 01-26': (29, 34),
    'AA 02-26': (35, 40), # Placeholder, I will ask user for exact ranges
}"""

new = """# =====================================================================
# RANGOS_PLANILLAS_LOTES
# Mapeo de PLLA -> Lote para RC.CC.04 y RC.CC.05
# Obtenido leyendo fechas directamente de cada pestaña del Google Sheet
# y cruzándolas con los metadatos de producción.
# PLLA 1-55 tienen datos reales; las demás están vacías (lotes futuros).
#
# Última actualización: 2026-09-15
# Para agregar un lote nuevo: identificar en qué PLLA comienza y termina
# ese lote en el Google Sheet RC.CC.04 y añadir la entrada aquí.
# =====================================================================
RANGOS_PLANILLAS_LOTES = {
    'RG 01-CV':   (1,  8),   # 16/01/2026 - 29/01/2026 (8 PLLAs)
    'RG 02-CV':   (9,  14),  # 31/01/2026 - 13/02/2026 (6 PLLAs)
    'BSI 01-26':  (15, 21),  # 16/02/2026 - 27/02/2026 (7 PLLAs)
    'DA 01-CV':   (22, 28),  # 02/03/2026 - 12/03/2026 (7 PLLAs)
    'AA 01-26':   (29, 34),  # 13/03/2026 - 19/03/2026 (6 PLLAs)
    'AA 02-26':   (35, 40),  # 20/03/2026 - 28/03/2026 (6 PLLAs)
    'RG 03-CV':   (41, 46),  # 30/03/2026 - 06/04/2026 (6 PLLAs)
    'RG 04-CV':   (47, 55),  # 08/04/2026 - 17/04/2026 (9 PLLAs)
}"""

content = content.replace(old, new)

with codecs.open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'w', 'utf-8') as f:
    f.write(content)

print("RANGOS_PLANILLAS_LOTES updated successfully")
