import sys, os
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import group_name

for code in ['RC.CC.04', 'RC.CC.05']:
    print(f'\n--- {code} ---')
    last_lot = None
    start_plla = None
    
    for i in range(56, 162):
        tab_name = f'PLLA {i}'
        lot = group_name(code, tab_name)
        
        if lot != last_lot:
            if last_lot is not None:
                print(f'{last_lot}: PLLA {start_plla} a PLLA {i-1} ({i - start_plla} planillas)')
            last_lot = lot
            start_plla = i
            
    if last_lot is not None:
        print(f'{last_lot}: PLLA {start_plla} a PLLA 161 ({161 - start_plla + 1} planillas)')
