import codecs
import re

with codecs.open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'r', encoding='utf-8') as f:
    content = f.read()

# I need to find the `parse_rc_cc_05` function and patch the collection arrays to also group by type.
S1 = """    danadas = []
    severas = []
    chipped = []
    pedazos = []
    chias = []
    podrida = []
    cascarilla = []
    c_prod = []
    c_muest = []
    ausente = True
    muestras_detalle = []
    
    labels = []"""

R1 = """    danadas = []
    severas = []
    chipped = []
    pedazos = []
    chias = []
    podrida = []
    cascarilla = []
    c_prod = []
    c_muest = []
    ausente = True
    muestras_detalle = []
    
    labels = []
    
    by_tipo = {}"""

if S1 in content:
    content = content.replace(S1, R1, 1)
    print("Step 1 OK")
else:
    print("Step 1 FAIL")

S2 = """        if pct_cascarilla is not None:
            cascarilla.append(pct_cascarilla)
        if cajas_prod is not None:
            c_prod.append(cajas_prod)
        if cajas_muest is not None:
            c_muest.append(cajas_muest)
            
        mat_ext = c[20].strip().upper()
        if mat_ext != 'AUSENTE':
            ausente = False
            
        estado = "RECH" if c[23].strip().upper() == 'X' else "APROB"
        observaciones = c[24].strip()
        labels.append(f"{fecha} {hora}".strip() or f"M{len(labels)+1}")"""

R2 = """        if pct_cascarilla is not None:
            cascarilla.append(pct_cascarilla)
        if cajas_prod is not None:
            c_prod.append(cajas_prod)
        if cajas_muest is not None:
            c_muest.append(cajas_muest)
            
        mat_ext = c[20].strip().upper()
        if mat_ext != 'AUSENTE':
            ausente = False
            
        estado = "RECH" if c[23].strip().upper() == 'X' else "APROB"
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
            by_tipo[t_key]['labels'].append(lbl)"""

if S2 in content:
    content = content.replace(S2, R2, 1)
    print("Step 2 OK")
else:
    print("Step 2 FAIL")


S3 = """    return {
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
    }"""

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
    
    # Agregar promedios separados por tipo (ej. % Danadas_MEDIUM)
    for t_key, metrics in by_tipo.items():
        res[f'% Danadas_{t_key}'] = make_series_payload(metrics['danadas'], metrics['labels'][:len(metrics['danadas'])], 'mean')
        res[f'% Sev. Danadas_{t_key}'] = make_series_payload(metrics['severas'], metrics['labels'][:len(metrics['severas'])], 'mean')
        res[f'% Chipped_{t_key}'] = make_series_payload(metrics['chipped'], metrics['labels'][:len(metrics['chipped'])], 'mean')
        res[f'% Pedazos_{t_key}'] = make_series_payload(metrics['pedazos'], metrics['labels'][:len(metrics['pedazos'])], 'mean')
        res[f'% Chias PT_{t_key}'] = make_series_payload(metrics['chias'], metrics['labels'][:len(metrics['chias'])], 'mean')
        res[f'% Podrida PT_{t_key}'] = make_series_payload(metrics['podrida'], metrics['labels'][:len(metrics['podrida'])], 'mean')
        res[f'% Cascarilla PT_{t_key}'] = make_series_payload(metrics['cascarilla'], metrics['labels'][:len(metrics['cascarilla'])], 'mean')
        
    return res"""

if S3 in content:
    content = content.replace(S3, R3, 1)
    print("Step 3 OK")
else:
    print("Step 3 FAIL")

with codecs.open('backend/src/integrations/extractor_registros_calidad_rc_cc.py', 'w', encoding='utf-8') as f:
    f.write(content)
