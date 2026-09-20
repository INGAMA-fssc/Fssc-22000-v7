import json

with open('backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.json', 'r', encoding='utf-8') as f:
    d = json.load(f)
    
ccData = d['RG 01-CV']['RC.CC.05']

currentTrazTipo = 'MEDIUM'

def getCcVal(varName, idx):
    targetVarName = varName
    if currentTrazTipo != 'TODOS':
        precalc = f"{varName}_{currentTrazTipo}"
        if precalc in ccData['controles']:
            targetVarName = precalc
            
    v = ccData['controles'].get(targetVarName)
    if not v: return '-'
    
    if 'hist' in v and idx < len(v['hist']):
        return v['hist'][idx]
    elif 'hist' not in v:
        return v.get('valor', '-')
    return '-'

targetVar = '% Danadas'
precalc = f"{targetVar}_{currentTrazTipo}"
if precalc in ccData['controles']:
    targetVar = precalc
    
labels = ccData['controles'][targetVar]['labels']
print("Labels:", labels)
for i, L in enumerate(labels):
    danadas = getCcVal('% Danadas', i)
    sev = getCcVal('% Sev. Danadas', i)
    print(f"[{L}] Danadas: {danadas}, Sev: {sev}")
