import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Inject the UI dropdown for trazTipoSelect
select_html = r'''<select id="trazLoteSelect" onchange="onTrazLoteChange(this.value)" style="padding:8px 16px; border-radius:6px; background:rgba(15,23,42,0.8); color:var(--ink-900); border:1px solid var(--accent); font-weight:700; font-size:13px; cursor:pointer;">
</select>

<span style="font-size:12px; font-weight:700; color:var(--ink-600); margin-left:15px;">FILTRO POR TIPO:</span>
<select id="trazTipoSelect" onchange="onTrazTipoChange(this.value)" style="padding:8px 16px; border-radius:6px; background:rgba(15,23,42,0.8); color:var(--ink-900); border:1px solid var(--accent); font-weight:700; font-size:13px; cursor:pointer;">
    <option value="TODOS">TODOS (GLOBAL)</option>
    <option value="MEDIUM">SOLO MEDIUM</option>
    <option value="MIDGET">SOLO MIDGET</option>
</select>'''
content = re.sub(r'<select id="trazLoteSelect" onchange="onTrazLoteChange\(this\.value\)"[^>]*>\s*</select>', select_html, content, count=1)

# 2. Add the JS variable and onTrazTipoChange function
js_logic = r'''let currentTrazLote = null;
let currentTrazTipo = 'TODOS';

function onTrazTipoChange(tipo) {
    currentTrazTipo = tipo;
    renderTrazTabContent();
}
'''
content = content.replace('let currentTrazLote = null;', js_logic)

# 3. Add filtering to getUniquePd03Dates()
new_pd03 = r'''    const getUniquePd03Dates = () => {
        let pd03Data = getTabData('RC.PD.03', currentTrazLote);
        let labels = [];
        if (pd03Data && pd03Data.tabla_rows && pd03Data.tabla_rows.length > 0) {
            let filteredRows = pd03Data.tabla_rows;
            if (currentTrazTipo === 'MEDIUM') {
                filteredRows = filteredRows.filter(r => r.medium_kg > 0);
            } else if (currentTrazTipo === 'MIDGET') {
                filteredRows = filteredRows.filter(r => r.midget_kg > 0);
            }
            labels = filteredRows.map(r => r.fecha);
        }
        let unq = [...new Set(labels)];
        return unq.filter(d => d && !d.startsWith('M'));
    };'''
content = re.sub(r'const getUniquePd03Dates = \(\) => \{.*?\};', new_pd03, content, flags=re.DOTALL)

# 4. Modify the header to reflect the Tipo
content = content.replace('${loteTipoGlobal}', "${currentTrazTipo === 'TODOS' ? loteTipoGlobal : currentTrazTipo}")

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done injecting frontend filter logic into index.html!')
