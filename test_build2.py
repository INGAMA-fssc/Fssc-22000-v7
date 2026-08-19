import sys
sys.path.append('backend/src/integrations')
import extractor_registros_produccion_rc_pd as ext

# Monkey-patch get_tabs and get_sheet_rows_csv to not fail if we just want to test RC.PD.15 logic
old_parse = ext.parse_rc_pd_15_oferta

def mocked_parse(rows):
    res = old_parse(rows)
    print("MOCKED PARSE RETURNED:", res)
    return res

ext.parse_rc_pd_15_oferta = mocked_parse

res = ext.build_lote_info_pd02()
for prov_lote, info in res.items():
    if isinstance(info, dict) and 'comercializacion' in info:
        print(f"FOUND IN {prov_lote}: {info['comercializacion']}")
