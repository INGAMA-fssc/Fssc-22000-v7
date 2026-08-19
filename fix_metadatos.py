import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Add the script tag
script_tag = '<script src="backend/src/core/memoria_calculos/metadatos_lotes_produccion.js?v=6"></script>'
if script_tag not in content:
    content = content.replace(
        '<script src="backend/src/core/memoria_calculos/datos_generados_trazabilidad_lotes.js?v=4"></script>',
        '<script src="backend/src/core/memoria_calculos/datos_generados_trazabilidad_lotes.js?v=4"></script>\n' + script_tag
    )

pattern = re.compile(r'window\.METADATOS_LOTES_PRODUCCION\s*=\s*window\.METADATOS_LOTES_PRODUCCION\s*\|\|\s*\{.*?\}\s*;\s*(const keys = Object\.keys\(window\.METADATOS_LOTES_PRODUCCION\);)', re.DOTALL)
content = pattern.sub(r'\1', content)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
