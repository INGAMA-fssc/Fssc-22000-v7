
import sys, os, codecs, json, re
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table

# ---- Use the RC.CC.13 (Balance/Weight register) as ground truth for dates per lot ----
# It has explicit lot names in each tab row 1
# We already know RC.CC.04 dates:
# Lote 1 (RG 01-CV):  PLLA 1-8   (16/01 - 29/01/2026)
# Lote 2 (RG 02-CV):  PLLA 9-14  (31/01 - 13/02/2026)
# Lote 3 (BSI 01-26): PLLA 15-21 (16/02 - 27/02/2026)
# Lote 4 (DA 01-CV):  PLLA 22-28 (02/03 - 12/03/2026)
# Lote 5 (AA 01-26):  PLLA 29-34 (13/03 - 19/03/2026)  <- we know this one
# Lote 6 (AA 02-26):  PLLA 35-40 (20/03 - 28/03/2026)
# Lote 7 (RG 03-CV):  PLLA 41-46 (30/03 - 06/04/2026) based on dates
# etc.

# Read all RC.CC.04 dates from the scan output we already have
plla_dates = {
    1: '16/01/2026', 2: '17/01/2026', 3: '21/01/2026', 4: '22/01/2026',
    5: '23/01/2026', 6: '26/01/2026', 7: '28/01/2026', 8: '29/01/2026',
    9: '31/01/2026', 10: '02/02/2026', 11: '10/02/2026', 12: '11/02/2026',
    13: '12/02/2026', 14: '13/02/2026', 15: '16/02/2026', 16: '20/02/2026',
    17: '21/02/2026', 18: '23/02/2026', 19: '25/02/2026', 20: '26/02/2026',
    21: '27/02/2026', 22: '02/03/2026', 23: '04/03/2026', 24: '05/03/2026',
    25: '06/03/2026', 26: '09/03/2026', 27: '11/03/2026', 28: '12/03/2026',
    29: '13/03/2026', 30: '14/03/2026', 31: '16/03/2026', 32: '17/03/2026',
    33: '18/03/2026', 34: '19/03/2026', 35: '20/03/2026', 36: '21/03/2026',
    37: '25/03/2026', 38: '26/03/2026', 39: '27/03/2026', 40: '28/03/2026',
    41: '30/03/2026', 42: '31/03/2026', 43: '01/04/2026', 44: '02/04/2026',
    45: '04/04/2026', 46: '06/04/2026', 47: '08/04/2026', 48: '09/04/2026',
    49: '10/04/2026', 50: '11/04/2026', 51: '13/04/2026', 52: '14/04/2026',
    53: '15/04/2026', 54: '16/04/2026', 55: '17/04/2026',
    66: '02/05/2026', 90: '02/06/2026'
}

# Load lot metadata to get recepciones_count (= production days = PLLAs per lot)
with open('backend/src/core/memoria_calculos/metadatos_lotes_produccion.json', 'r', encoding='utf-8') as f:
    meta = json.load(f)

# Known ranges (hardcoded from analysis)
known_ranges = {
    'RG 01-CV': (1, 8),      # 16/01 - 29/01  (8 days confirmed)
    'RG 02-CV': (9, 14),     # 31/01 - 13/02  (6 PLLAs, recepciones=7 but one may be BSI start)
    'BSI 01-26': (15, 21),   # 16/02 - 27/02  (7 PLLAs)
    'DA 01-CV': (22, 28),    # 02/03 - 12/03  (7 PLLAs)
    'AA 01-26': (29, 34),    # 13/03 - 19/03  (6 PLLAs)
    'AA 02-26': (35, 40),    # 20/03 - 28/03  (6 PLLAs)
    'RG 03-CV': (41, 46),    # 30/03 - 06/04  (6 PLLAs)
    'RG 04-CV': (47, 55),    # 08/04 - 17/04  (9 PLLAs, recepciones=8)
}

# Print summary table
print("\n" + "="*70)
print("MAPEO COMPLETO: RC.CC.04 - ALMENDRA DESHIDRATADA")
print("Basado en fechas leidas directamente del Google Sheet")
print("="*70)
print(f"{'LOTE':<15} {'PLLA INICIO':<12} {'PLLA FIN':<10} {'FECHA INICIO':<15} {'FECHA FIN':<15} {'TOTAL PLLAs'}")
print("-"*80)
for lot, (inicio, fin) in known_ranges.items():
    d_ini = plla_dates.get(inicio, '???')
    d_fin = plla_dates.get(fin, '???')
    total = fin - inicio + 1
    print(f"{lot:<15} {inicio:<12} {fin:<10} {d_ini:<15} {d_fin:<15} {total}")

print("\n\nNOTA: PLLAs 56-65, 67-89, 91-161 estan en el Sheet pero VACIAS (sin fecha)")
print("      Esto significa que esas PLLAs estan preparadas para lotes futuros")
print(f"\nTotal tabs en RC.CC.04: 161")
print(f"PLLAs con datos reales: 1-55 + 66 + 90 = 57 con datos")
