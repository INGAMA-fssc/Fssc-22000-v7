import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

S = """        if (typeof currentCalidadTipo !== 'undefined' && currentCalidadTipo !== 'TODOS') {
          samples = samples.filter(s => {
            const t = String(s.tipo || '').toUpperCase();
            if (currentTrazTipo === 'MEDIUM') return t.includes('MEDIUM');
            if (currentTrazTipo === 'MIDGET') return t.includes('MIDGET');
            return true;
          });
        }"""
R = """        if (typeof currentCalidadTipo !== 'undefined' && currentCalidadTipo !== 'TODOS') {
          samples = samples.filter(s => {
            const t = String(s.tipo || '').toUpperCase();
            if (currentCalidadTipo === 'MEDIUM') return t.includes('MEDIUM');
            if (currentCalidadTipo === 'MIDGET') return t.includes('MIDGET');
            return true;
          });
        }"""
if S in content:
    content = content.replace(S, R, 1)
    print("Fixed missed currentTrazTipo in renderRC_CC_05_Panel")
else:
    print("FAIL to find missed string")

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
