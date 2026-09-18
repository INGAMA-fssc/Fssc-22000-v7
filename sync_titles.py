import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

metadata_block_end = html.find('};\r\n\r\nlet currentRCCC')
if metadata_block_end == -1:
    metadata_block_end = html.find('};\n\nlet currentRCCC')
if metadata_block_end == -1:
    metadata_block_end = html.find('let currentRCCC')

if metadata_block_end != -1:
    injection = """
// --- SYNC TITLES CON NOMBRES REALES DE SHEETS ---
Object.keys(RCCC_METADATA).forEach(code => {
    const s = (window.SHEETS || []).find(x => x.codigo === code);
    if (s && s.nombre) {
        RCCC_METADATA[code].titulo = code + " - " + s.nombre.toUpperCase();
    }
});

"""
    html = html[:metadata_block_end] + injection + html[metadata_block_end:]
    
    with codecs.open('index.html', 'w', 'utf-8') as f:
        f.write(html)
    print('Sync code injected into index.html')
else:
    print('Could not find injection point')
