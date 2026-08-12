import sys, pathlib
sys.path.append(str(pathlib.Path('backend/src/integrations').absolute()))
import extractor_registros_produccion_rc_pd as ext
sheet_id = ext.PRODUCTION_SHEETS['RC.PD.12']
tabs = ext.get_tabs(sheet_id)
tab0 = tabs[0]
rows = ext.get_sheet_rows_csv(sheet_id, tab0['gid'])

medium_saldos = 0
midget_saldos = 0
tinny_saldos = 0
chipp_saldos = 0
bab_saldos = 0
bn_saldos = 0
be_saldos = 0

for r in reversed(rows):
    if len(r) > 21 and r[1].strip() and "TOTAL" not in r[1].upper():
        medium_saldos = ext.parse_number(r[5]) or 0
        midget_saldos = ext.parse_number(r[8]) or 0
        tinny_saldos = ext.parse_number(r[11]) or 0
        chipp_saldos = ext.parse_number(r[14]) or 0
        bab_saldos = ext.parse_number(r[17]) or 0
        bn_saldos = ext.parse_number(r[20]) or 0
        be_saldos = ext.parse_number(r[23]) or 0
        break

print(f"MEDIUM: {medium_saldos}")
print(f"MIDGET: {midget_saldos}")
print(f"TINNY: {tinny_saldos}")
print(f"CHIPP: {chipp_saldos}")
print(f"BROKEN A&B: {bab_saldos}")
print(f"BROKEN N: {bn_saldos}")
print(f"BROKEN E: {be_saldos}")
print(f"TOTAL: {medium_saldos + midget_saldos + tinny_saldos + chipp_saldos + bab_saldos + bn_saldos + be_saldos}")
