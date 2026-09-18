import codecs

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'r', encoding='utf-8') as f:
    content = f.read()

# PATCH PD.10
old_pd10 = """        tabla_rows.append({
            "fecha": f,
            "plla": p,
            "cajas": c,
            "kg": 20,
            "total_kg": _fmt_num(c * 20),
            "_total_kg_raw": c * 20
        })"""

new_pd10 = """        medium_cajas = _pn(row, 7) or 0
        midget_cajas = _pn(row, 10) or 0
        tabla_rows.append({
            "fecha": f,
            "plla": p,
            "cajas": c,
            "kg": 20,
            "total_kg": _fmt_num(c * 20) if c else None,
            "_total_kg_raw": c * 20 if c else None,
            "medium_cajas": medium_cajas,
            "medium_kg": medium_cajas * 20 if medium_cajas else 0,
            "midget_cajas": midget_cajas,
            "midget_kg": midget_cajas * 20 if midget_cajas else 0
        })"""

content = content.replace(old_pd10, new_pd10)

# PATCH PD.12
old_pd12 = """        tabla_rows.append({
            "fecha": fecha,
            "plla": plla,
            "cajas": cajas,
            "kg": 20,
            "total_kg": _fmt_num(cajas * 20),
            "_total_kg_raw": cajas * 20
        })"""

new_pd12 = """        medium_cajas = _pn(row, 3) or 0
        midget_cajas = _pn(row, 6) or 0
        tabla_rows.append({
            "fecha": fecha,
            "plla": plla,
            "cajas": cajas,
            "kg": 20,
            "total_kg": _fmt_num(cajas * 20) if cajas else None,
            "_total_kg_raw": cajas * 20 if cajas else None,
            "medium_cajas": medium_cajas,
            "medium_kg": medium_cajas * 20 if medium_cajas else 0,
            "midget_cajas": midget_cajas,
            "midget_kg": midget_cajas * 20 if midget_cajas else 0
        })"""

content = content.replace(old_pd12, new_pd12)

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Patch applied.")
