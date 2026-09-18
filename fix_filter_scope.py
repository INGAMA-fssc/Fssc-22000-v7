import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# The logic starts at "// -- L\xf3gica de Filtrado por Tipo (MEDIUM/MIDGET) --"
# and ends at "return defaultKg;\n  }\n"

start_str = r"// -- L.gica de Filtrado por Tipo \(MEDIUM/MIDGET\) --"
end_str = r"return defaultKg;\n  }\n"

# 1. Extract and remove from current location
pattern = re.compile(rf"\s*{start_str}.*?{end_str}", re.DOTALL)
match = pattern.search(content)

if match:
    logic_block = match.group(0)
    # Remove it from wherever it is
    content = content.replace(logic_block, "")
    
    # 2. Inject it at the beginning of renderTrazTabContent()
    # Let's find: function renderTrazTabContent() {
    target_func = "function renderTrazTabContent() {\n"
    if target_func in content:
        content = content.replace(target_func, target_func + logic_block + "\n")
        
    # Wait! If it's inside renderTrazTabContent, we need currentTrazLote.
    # The variable currentTrazLote is global, so it's accessible!
    
    with codecs.open('index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Patch applied successfully.")
else:
    print("Could not find the logic block.")
