import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 2. Inject the Export button in the Trazabilidad UI
button_code = """
        <div style="text-align: right; margin-bottom: 10px;">
            <button onclick="exportTrazabilidadToWord()" style="background-color: #10b981; color: white; padding: 8px 16px; border: none; border-radius: 4px; font-weight: bold; cursor: pointer;">
                📄 Descargar a Word
            </button>
        </div>
"""

if '📄 Descargar a Word' not in content:
    content = content.replace('<div id="trazContentPanel" class="glass-card"', button_code + '\n<div id="trazContentPanel" class="glass-card"')

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Injected successfully.")
