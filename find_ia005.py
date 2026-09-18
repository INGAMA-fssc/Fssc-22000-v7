import json
import glob
for file in glob.glob('backend/src/core/memoria_calculos/*.json'):
    with open(file, 'r', encoding='utf-8') as f:
        try:
            d = json.load(f)
            # just search string representation
            d_str = json.dumps(d)
            if 'IA-005' in d_str:
                print(f'Found IA-005 in {file}')
        except:
            pass
