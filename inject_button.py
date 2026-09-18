import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# We want to add the button at the top of `#tendenciasRcccContent`
# Inside `renderTendenciasRCCC()` there is:
# h += `<div class="tendencias-layout">`;
# We can inject our button right after that.

injection = r'''h += `<div class="tendencias-layout">`;
  h += `<div style="display:flex; justify-content:flex-end; margin-bottom:-10px;">
          <button onclick="descargarInformeWord()" style="background:#0e9f6e; color:white; border:none; padding:8px 16px; border-radius:6px; font-weight:bold; cursor:pointer; display:flex; align-items:center; gap:8px;">
            <svg width="16" height="16" fill="currentColor" viewBox="0 0 16 16"><path d="M.5 9.9a.5.5 0 0 1 .5.5v2.5a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-2.5a.5.5 0 0 1 1 0v2.5a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2v-2.5a.5.5 0 0 1 .5-.5z"/><path d="M7.646 11.854a.5.5 0 0 0 .708 0l3-3a.5.5 0 0 0-.708-.708L8.5 10.293V1.5a.5.5 0 0 0-1 0v8.793L5.354 8.146a.5.5 0 1 0-.708.708l3 3z"/></svg>
            Descargar Informe (Word)
          </button>
        </div>`;
'''

html = html.replace('h += `<div class="tendencias-layout">`;', injection)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
print('Button injected')
