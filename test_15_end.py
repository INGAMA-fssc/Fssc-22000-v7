
import sys; sys.path.append('c:/ANTIGRAVITY/INGAMA/backend/src/integrations')
from extractor_registros_produccion_rc_pd import build_lote_info_pd02
data = build_lote_info_pd02()
print(data.get('_almacen_pt_el_alto', 'No found'))

