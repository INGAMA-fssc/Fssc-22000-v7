import sys
sys.path.append('backend/src/integrations')
from extractor_registros_produccion_rc_pd import build_lote_info_pd02

res = build_lote_info_pd02()
for prov_lote, info in res.items():
    if isinstance(info, dict) and 'comercializacion' in info:
        print(f"{prov_lote}: {info['comercializacion']}")
