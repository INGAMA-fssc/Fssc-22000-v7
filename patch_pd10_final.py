import codecs

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'r', encoding='utf-8') as f:
    content = f.read()

old_pd10 = """        tabla_rows.append({
            "fecha": fecha,
            "plla": plla or "—",
            "cajas": _fmt_num(cajas),
            "kilos": str(kilos_fijo),
            "total_kg": _fmt_num(total_kg),
            "_cajas_raw": cajas,
            "_totalkg_raw": total_kg
        })"""

new_pd10 = """        medium_cajas = _pn(row, 7) or 0
        midget_cajas = _pn(row, 10) or 0
        tabla_rows.append({
            "fecha": fecha,
            "plla": plla or "—",
            "cajas": _fmt_num(cajas),
            "kilos": str(kilos_fijo),
            "total_kg": _fmt_num(total_kg),
            "_cajas_raw": cajas,
            "_totalkg_raw": total_kg,
            "medium_cajas": medium_cajas,
            "medium_kg": medium_cajas * 20 if medium_cajas else 0,
            "midget_cajas": midget_cajas,
            "midget_kg": midget_cajas * 20 if midget_cajas else 0
        })"""

content = content.replace(old_pd10, new_pd10)

with codecs.open('backend/src/integrations/extractor_registros_produccion_rc_pd.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Patch applied for PD.10 with em-dash.")
