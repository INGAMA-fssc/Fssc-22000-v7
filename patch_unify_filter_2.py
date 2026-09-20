import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

results = []

# fix left-over currentCalidadTipo
S1 = """            if (currentCalidadTipo === 'MEDIUM') return t.includes('MEDIUM');
            if (currentCalidadTipo === 'MIDGET') return t.includes('MIDGET');"""
R1 = """            if (currentTrazTipo === 'MEDIUM') return t.includes('MEDIUM');
            if (currentTrazTipo === 'MIDGET') return t.includes('MIDGET');"""
if S1 in content:
    content = content.replace(S1, R1, 1)
    results.append("OK: fixed leftover currentCalidadTipo")
else:
    results.append("FAIL: could not find leftover currentCalidadTipo")


# fix RC.PD.05 timeline filter
S2 = """                    if (currentTrazTipo === 'MEDIUM') {
                        filteredRows = filteredRows.filter(r => (r.medium_kg || 0) > 0);
                    } else if (currentTrazTipo === 'MIDGET') {
                        filteredRows = filteredRows.filter(r => (r.midget_kg || 0) > 0);
                    }"""
if S2 in content:
    content = content.replace(S2, "")
    results.append("OK: fixed RC.PD.05 timeline filter")
else:
    results.append("FAIL: could not find RC.PD.05 timeline filter")

# also fix filterLabelsByTipo implementation to just return labels (cleaner)
S3 = """            const filterLabelsByTipo = (labels) => {
                if (currentTrazTipo === 'TODOS' || !labels || labels.length === 0) return labels;
                const valid = getDatesByTipo();
                if (!valid || valid.size === 0) return labels;
                return labels.filter(L => {
                    const cleanL = L.trim();
                    return valid.has(cleanL);
                });
            };"""
if S3 in content:
    content = content.replace(S3, "            const filterLabelsByTipo = (labels) => labels;")
    results.append("OK: fixed filterLabelsByTipo")
else:
    results.append("FAIL: could not find filterLabelsByTipo")

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

for r in results:
    print(r)
