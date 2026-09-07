"""
Script para reemplazar la función renderSBTendencias con los nombres reales de los documentos
"""
import re

path = r"c:\ANTIGRAVITY\INGAMA\index.html"

with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# Función nueva con nombres reales de los documentos físicos
new_func = r'''function renderSBTendencias() {

  const el = document.getElementById('sbTendenciasAccordion');

  if (!el) return;

  // Nombres REALES de los registros físicos (encabezado de cada Google Sheet — fuente de verdad)
  const registers = [
    {
      code: "RC.CC.14",
      icon: "🌾",
      name: "Control % Humedad MPH Almacenada",
      fullTitle: "CONTROL DE % DE HUMEDAD DE LA MPH ALMACENADA"
    },
    {
      code: "RC.CC.01",
      icon: "🍂",
      name: "Control Calidad % Chía - Ombligos Seleccionado MPS",
      fullTitle: "CONTROL DE CALIDAD % DE CHIA - OMBLIGOS Y TIPO DE ALMENDRA EN EL SELECCIONADO DE MPS"
    },
    {
      code: "RC.CC.1.1",
      icon: "✂️",
      name: "Control Calidad % Corte (Chías)",
      fullTitle: "CONTROL DE CALIDAD % CORTE (Chías)"
    },
    {
      code: "RC.CC.17",
      icon: "💨",
      name: "Control Sancochado de Almendra en Cáscara",
      fullTitle: "CONTROL DEL SANCOCHADO DE ALMENDRA EN CASCARA"
    },
    {
      code: "RC.PD.05",
      icon: "☀️",
      name: "Control Ingreso de Almendra a Cilindros",
      fullTitle: "CONTROL DE INGRESO DE ALMENDRA A CILINDROS"
    },
    {
      code: "RC.CC.02",
      icon: "🔍",
      name: "Seleccionado de Almendra Pelada Cruda",
      fullTitle: "SELECCIONADO DE ALMENDRA PELADA CRUDA"
    },
    {
      code: "RC.CC.08",
      icon: "🧲",
      name: "Control Metales Imanes - Vaciado APD",
      fullTitle: "CONTROL DE METALES MEDIANTE IMANES EN EL VACIADO DE ALMENDRA PELADA DESHIDRATADA"
    },
    {
      code: "RC.CC.04",
      icon: "🔥",
      name: "Control Calidad Almendra Deshidratada Dañadas",
      fullTitle: "CONTROL DE CALIDAD DE ALMENDRA DESHIDRATADA DAÑADAS Y SEVERAMENTE DAÑADAS"
    },
    {
      code: "RC.PD.09",
      icon: "🧪",
      name: "Control Almendra Pelada Deshidratada (PCC-01)",
      fullTitle: "CONTROL DE ALMENDRA PELADA DESHIDRATADA"
    },
    {
      code: "RC.CC.05",
      icon: "🛡️",
      name: "Producto Terminado (Selección PT - PPROP-06)",
      fullTitle: "PRODUCTO TERMINADO"
    },
    {
      code: "RC.CC.11",
      icon: "📦",
      name: "Embalado de Broken (PPROP-07)",
      fullTitle: "EMBALADO DE BROKEN"
    },
    {
      code: "RC.CC.13",
      icon: "⚖️",
      name: "Control de Peso - Producto Terminado",
      fullTitle: "CONTROL DE PESO - PRODUCTO TERMINADO"
    },
    {
      code: "RC.CC.06",
      icon: "🔄",
      name: "Control de Cajas Pinchadas",
      fullTitle: "CONTROL DE CAJAS PINCHADAS"
    },
    {
      code: "RC.CC.07",
      icon: "🔩",
      name: "Control Calidad del Detector de Metales (PCC-02)",
      fullTitle: "CONTROL CALIDAD DEL DETECTOR DE METALES"
    },
    {
      code: "RC.CC.09",
      icon: "🔬",
      name: "Certificado de Análisis COA-INGAMA",
      fullTitle: "REGISTRO (CERTIFICADO DE ANALISIS COA-INGAMA)"
    },
    {
      code: "RC.CC.10",
      icon: "🚢",
      name: "Inspección del Contenedor Previo Aceptación",
      fullTitle: "INSPECCION DEL CONTENEDOR PREVIO ACEPTACION"
    },
  ];



  let html = '<div style="display:flex; flex-direction:column; gap:4px; padding:8px 0;">';

  registers.forEach(reg => {

    const isActive = (reg.code === currentRCCC);

    const activeClass = isActive ? 'active' : '';

    const btnStyle = isActive

      ? 'background:rgba(56, 189, 248, 0.08); border-color:rgba(56, 189, 248, 0.15); color:var(--sb-cyan); font-weight:600;'

      : 'background:transparent; border-color:transparent; color:rgba(255,255,255,0.65);';



    html += `

      <button class="sb-reg-btn ${activeClass}" onclick="switchRCCC('${reg.code}')" style="width:100%; text-align:left; border:1px solid; border-radius:4px; padding:7px 10px; cursor:pointer; font-family:var(--sans); font-size:10.5px; display:flex; align-items:center; gap:8px; transition:all 0.15s; ${btnStyle}" title="${reg.fullTitle} | ${reg.code}">

        <span style="font-size:12px;">${reg.icon}</span>

        <span style="flex-grow:1; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${reg.name}</span>

        <span style="font-size:8px; font-family:var(--mono); opacity:0.5; padding:1px 3px; border-radius:2px; background:rgba(255,255,255,0.05);">${reg.code}</span>

      </button>

    `;

  });

  html += '</div>';

  el.innerHTML = html;

}'''

# Buscar la función exacta en el HTML y reemplazarla
# Usamos un patrón para encontrar desde "function renderSBTendencias() {" hasta el "}" de cierre
pattern = re.compile(
    r'function renderSBTendencias\(\) \{.*?\n\}',
    re.DOTALL
)

matches = pattern.findall(content)
print(f"Matches encontrados: {len(matches)}")
if matches:
    print(f"Longitud del match: {len(matches[0])} chars")
    print("Primeras 100 chars del match:")
    print(matches[0][:100])

new_content = pattern.sub(new_func, content, count=1)

if new_content == content:
    print("ERROR: No se realizó ningún cambio!")
else:
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_content)
    print("OK: Archivo actualizado correctamente")
    
    # Verificar que queda una sola instancia
    matches_after = pattern.findall(new_content)
    print(f"Instancias después del reemplazo: {len(matches_after)}")
