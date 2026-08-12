import sys, pathlib, json
sys.path.append('backend/src/integrations')
import extractor_registros_produccion_rc_pd as ext
sheet_id = ext.PRODUCTION_SHEETS['RC.PD.12']
tabs = ext.get_tabs(sheet_id)

for tab in tabs:
    rows = ext.get_sheet_rows_csv(sheet_id, tab['gid'])
    prov = tab['name'].strip().upper()
    
    medium = 0
    midget = 0
    tinny = 0
    chipp = 0
    bab = 0
    bn = 0
    be = 0
    
    found = False
    for r in reversed(rows):
        if len(r) > 23:
            v_med = ext.parse_number(r[3])
            v_mid = ext.parse_number(r[6])
            
            # If both Medium and Midget have numbers in the Ing. column
            if v_med is not None and v_mid is not None and (v_med > 0 or v_mid > 0):
                medium = v_med or 0
                midget = v_mid or 0
                tinny = ext.parse_number(r[9]) or 0
                chipp = ext.parse_number(r[12]) or 0
                bab = ext.parse_number(r[15]) or 0
                bn = ext.parse_number(r[18]) or 0
                be = ext.parse_number(r[21]) or 0
                found = True
                break
                
    if found:
        print(f"{prov}: MED={medium}, MID={midget}, TINNY={tinny}, CHIPP={chipp}, BAB={bab}, BN={bn}, BE={be}")
    else:
        print(f"{prov}: NOT FOUND")

