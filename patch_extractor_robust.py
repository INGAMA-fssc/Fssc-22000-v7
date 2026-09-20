import codecs
import re

with codecs.open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace variables init
S1 = r"""    labels = \[\]
    for row in data_rows:"""
R1 = """    labels = []
    by_tipo = {}
    for row in data_rows:"""
content = re.sub(S1, R1, content, count=1)


# Replace inner loop
S2 = r"""        estado = "RECH" if c\[23\]\.strip\(\)\.upper\(\) == 'X' else "APROB"
        observaciones = c\[24\]\.strip\(\)
        labels\.append\(f"\{fecha\} \{hora\}"\.strip\(\) or f"M\{len\(labels\)\+1\}"\)
        
        muestras_detalle\.append\(\{"""
R2 = """        estado = "RECH" if c[23].strip().upper() == 'X' else "APROB"
        observaciones = c[24].strip()
        
        lbl = f"{fecha} {hora}".strip() or f"M{len(labels)+1}"
        labels.append(lbl)
        
        # Group by type
        t_key = tipo.strip().upper()
        if t_key:
            if t_key not in by_tipo:
                by_tipo[t_key] = {'danadas':[], 'severas':[], 'chipped':[], 'pedazos':[], 'chias':[], 'podrida':[], 'cascarilla':[], 'labels':[]}
            if pct_dan is not None: by_tipo[t_key]['danadas'].append(pct_dan)
            if pct_sev is not None: by_tipo[t_key]['severas'].append(pct_sev)
            if pct_chipped is not None: by_tipo[t_key]['chipped'].append(pct_chipped)
            if pct_pedazos is not None: by_tipo[t_key]['pedazos'].append(pct_pedazos)
            if pct_chias is not None: by_tipo[t_key]['chias'].append(pct_chias)
            if pct_podrida is not None: by_tipo[t_key]['podrida'].append(pct_podrida)
            if pct_cascarilla is not None: by_tipo[t_key]['cascarilla'].append(pct_cascarilla)
            by_tipo[t_key]['labels'].append(lbl)

        muestras_detalle.append({"""
content = re.sub(S2, R2, content, count=1)


# Replace return
S3 = r"""    return \{
        '__fecha__': fecha if 'fecha' in locals\(\) else '',
        '% Danadas': make_series_payload\(danadas, labels\[:len\(danadas\)\], 'mean'\),
        '% Sev. Danadas': make_series_payload\(severas, labels\[:len\(severas\)\], 'mean'\),
        '% Chipped': make_series_payload\(chipped, labels\[:len\(chipped\)\], 'mean'\),
        '% Pedazos': make_series_payload\(pedazos, labels\[:len\(pedazos\)\], 'mean'\),
        '% Chias PT': make_series_payload\(chias, labels\[:len\(chias\)\], 'mean'\),
        '% Podrida PT': make_series_payload\(podrida, labels\[:len\(podrida\)\], 'mean'\),
        '% Cascarilla PT': make_series_payload\(cascarilla, labels\[:len\(cascarilla\)\], 'mean'\),
        'Cajas Producidas': sum\(c_prod\) if c_prod else 0,
        'Cajas Muestreadas': sum\(c_muest\) if c_muest else 0,
        'Mat. Extranos': 'AUSENTE' if ausente else 'OBSERVAR',
        'muestras_detalle': muestras_detalle
    \}"""
R3 = """    res = {
        '__fecha__': fecha if 'fecha' in locals() else '',
        '% Danadas': make_series_payload(danadas, labels[:len(danadas)], 'mean'),
        '% Sev. Danadas': make_series_payload(severas, labels[:len(severas)], 'mean'),
        '% Chipped': make_series_payload(chipped, labels[:len(chipped)], 'mean'),
        '% Pedazos': make_series_payload(pedazos, labels[:len(pedazos)], 'mean'),
        '% Chias PT': make_series_payload(chias, labels[:len(chias)], 'mean'),
        '% Podrida PT': make_series_payload(podrida, labels[:len(podrida)], 'mean'),
        '% Cascarilla PT': make_series_payload(cascarilla, labels[:len(cascarilla)], 'mean'),
        'Cajas Producidas': sum(c_prod) if c_prod else 0,
        'Cajas Muestreadas': sum(c_muest) if c_muest else 0,
        'Mat. Extranos': 'AUSENTE' if ausente else 'OBSERVAR',
        'muestras_detalle': muestras_detalle
    }
    
    for t_key, metrics in by_tipo.items():
        res[f'% Danadas_{t_key}'] = make_series_payload(metrics['danadas'], metrics['labels'][:len(metrics['danadas'])], 'mean')
        res[f'% Sev. Danadas_{t_key}'] = make_series_payload(metrics['severas'], metrics['labels'][:len(metrics['severas'])], 'mean')
        res[f'% Chipped_{t_key}'] = make_series_payload(metrics['chipped'], metrics['labels'][:len(metrics['chipped'])], 'mean')
        res[f'% Pedazos_{t_key}'] = make_series_payload(metrics['pedazos'], metrics['labels'][:len(metrics['pedazos'])], 'mean')
        res[f'% Chias PT_{t_key}'] = make_series_payload(metrics['chias'], metrics['labels'][:len(metrics['chias'])], 'mean')
        res[f'% Podrida PT_{t_key}'] = make_series_payload(metrics['podrida'], metrics['labels'][:len(metrics['podrida'])], 'mean')
        res[f'% Cascarilla PT_{t_key}'] = make_series_payload(metrics['cascarilla'], metrics['labels'][:len(metrics['cascarilla'])], 'mean')
        
    return res"""

content = re.sub(S3, R3, content, count=1)

with codecs.open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Replaced!")
