/**
 * renderResiduos.js - Módulo de visualización de Gestión de Residuos
 * INGAMA Dashboard - FSSC 22000 v6
 */

async function renderResiduos(){
  try {
    // Obtener datos del backend o archivo local
    let data;
    try {
      const resp = await fetch('/api/data/residuos');
      if (resp.ok) {
        data = await resp.json();
      } else {
        // Fallback a archivo local
        throw new Error('Intentando fallback a JSON local');
      }
    } catch(e) {
      // Fallback: cargar desde archivo local
      console.log('[RESIDUOS] Cargando desde JSON local...');
      const localResp = await fetch('./residuos_aggregates_generated.json');
      if (!localResp.ok) throw new Error('No se puede cargar JSON local');
      data = await localResp.json();
    }
    
    if (!data || !data.generacion) {
      throw new Error('Estructura de datos inválida');
    }
    
    const el = document.getElementById('residuosContent');
    if (!el) return;
    
    renderResiduosHero(data);
    renderResiduosKPIs(data);
    renderResiduosCharts(data);
    
    // Actualizar título y subtitle del topbar
    document.getElementById('tbTitle').textContent = 'Gestión Integrada de Residuos';
    document.getElementById('tbSub').textContent = 'PPR 8.2.7 (Eliminación de Residuos) · FSSC 22000 v6 · ISO/TS 22002-1';
    
  } catch(e) {
    console.error('[RESIDUOS] Error:', e.message);
    const el = document.getElementById('residuosContent');
    if (el) {
      el.innerHTML = `
        <div class="alert-banner" style="background: rgba(220, 38, 38, 0.1); border-left: 4px solid var(--fail);">
          <div class="alert-title">⚠ Datos de Residuos No Disponibles</div>
          <div style="font-size: 12px; color: var(--ink2);">
            ${e.message}<br/>
            <a href="/api/sync/residuos" style="color: var(--accent); cursor: pointer; text-decoration: underline;">
              Sincronizar datos manuales
            </a>
          </div>
        </div>
      `;
    }
  }
}

function renderResiduosHero(data) {
  const generacion = data.generacion || {};
  const totalKg = (generacion.total_kg_periodo || 0).toFixed(1);
  const areasActivas = (generacion.areas_activas || []).length;
  const alertas = (data.alertas || []).length;
  
  const hero = document.createElement('div');
  hero.className = 'hero';
  hero.innerHTML = `
    <div class="hero-cell primary">
      <div class="hl">Período de Captura</div>
      <div class="hv" style="font-family: var(--mono); font-size: 14px;">${new Date(data.metadata.timestamp).toLocaleDateString('es')}</div>
      <div class="hs">Actualizado a las ${new Date(data.metadata.timestamp).toLocaleTimeString('es')}</div>
    </div>
    <div class="hero-cell">
      <div class="hl">Generación Total</div>
      <div class="hv" style="color: var(--accent2);">${totalKg}</div>
      <div class="hs">kg de residuos</div>
    </div>
    <div class="hero-cell">
      <div class="hl">Áreas de Producción</div>
      <div class="hv">${areasActivas}</div>
      <div class="hs">activas en captura</div>
    </div>
    <div class="hero-cell">
      <div class="hl">Alertas Activas</div>
      <div class="hv" style="color: ${alertas > 0 ? 'var(--warn)' : 'var(--ok)'};">${alertas}</div>
      <div class="hs">${alertas > 0 ? 'requieren atención' : 'sistema conforme'}</div>
    </div>
  `;
  
  const container = document.getElementById('residuosContent');
  if (container) {
    container.innerHTML = '';
    container.appendChild(hero);
  }
}

function renderResiduosKPIs(data) {
  const generacion = data.generacion || {};
  const kpis = data.kpis || {};
  const alertas = data.alertas || [];
  
  const kpiRow = document.createElement('div');
  kpiRow.className = 'kpi-row';
  
  // KPI 1: Generación Total
  const totalKg = (generacion.total_kg_periodo || 0);
  const display1 = totalKg >= 1000 
    ? (totalKg / 1000).toFixed(2) + ' toneladas'
    : totalKg.toFixed(2) + ' kg';
  
  // KPI 2: Área Mayor
  const areaMayor = kpis.area_mayor_generacion || {};
  const display2 = areaMayor.area || 'N/A';
  
  // KPI 3: Tipo Mayor
  const tipoMayor = kpis.tipo_mayor_generacion || {};
  const display3 = (tipoMayor.tipo || 'N/A') + ' (' + (tipoMayor.pct || 0) + '%)';
  
  // KPI 4: Promedio por Área
  const promedio = kpis.promedio_kg_por_area || 0;
  
  kpiRow.innerHTML = `
    <div class="kpi">
      <div class="kpi-lbl">Generación Total</div>
      <div class="kpi-val" style="font-size: 24px; color: var(--accent2);">${display1}</div>
      <div class="kpi-sub">período de captura</div>
    </div>
    <div class="kpi">
      <div class="kpi-lbl">Área Mayor Generadora</div>
      <div class="kpi-val" style="font-size: 18px;">${display2}</div>
      <div class="kpi-sub">${((areaMayor.kg || 0) / totalKg * 100).toFixed(1)}% del total</div>
    </div>
    <div class="kpi">
      <div class="kpi-lbl">Tipo de Residuo Mayor</div>
      <div class="kpi-val" style="font-size: 18px;">${display3}</div>
      <div class="kpi-sub">del total generado</div>
    </div>
    <div class="kpi">
      <div class="kpi-lbl">Promedio por Área</div>
      <div class="kpi-val" style="font-size: 18px;">${promedio.toFixed(1)} kg</div>
      <div class="kpi-sub">${generacion.areas_activas ? (generacion.areas_activas.length + ' áreas') : '0 áreas'}</div>
    </div>
  `;
  
  const container = document.getElementById('residuosContent');
  if (container) {
    container.appendChild(kpiRow);
  }
  
  // Mostrar alertas si existen
  if (alertas.length > 0) {
    const alertHTML = document.createElement('div');
    alertHTML.className = 'alert-banner';
    alertHTML.innerHTML = `
      <div class="alert-title">⚠ ${alertas.length} Alertas Activas</div>
      <div class="alert-grid">
        ${alertas.map(a => `
          <div class="alert-card">
            <div class="alert-card-code">${a.area}</div>
            <div style="font-size: 12px; color: var(--ink2);">${a.mensaje}</div>
          </div>
        `).join('')}
      </div>
    `;
    container.appendChild(alertHTML);
  }
}

function renderResiduosCharts(data) {
  if (!window.Chart) {
    console.warn('[RESIDUOS] Chart.js no disponible');
    return;
  }
  
  const generacion = data.generacion || {};
  const container = document.getElementById('residuosContent');
  if (!container) return;
  
  // Crear grid de gráficos
  const chartsGrid = document.createElement('div');
  chartsGrid.style.cssText = 'display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 20px; margin-top: 20px;';
  
  // Gráfico 1: Distribución por Área (Pie)
  const cardPie = document.createElement('div');
  cardPie.className = 'card-dark';
  cardPie.innerHTML = `
    <h3 style="margin: 0 0 12px 0; font-size: 14px; color: var(--ink);">Generación por Área</h3>
    <div style="height: 280px;">
      <canvas id="chartResidualAreas"></canvas>
    </div>
  `;
  chartsGrid.appendChild(cardPie);
  
  // Gráfico 2: Distribución por Tipo (Pie)
  const cardPie2 = document.createElement('div');
  cardPie2.className = 'card-dark';
  cardPie2.innerHTML = `
    <h3 style="margin: 0 0 12px 0; font-size: 14px; color: var(--ink);">Generación por Tipo</h3>
    <div style="height: 280px;">
      <canvas id="chartResidualTipos"></canvas>
    </div>
  `;
  chartsGrid.appendChild(cardPie2);
  
  // Gráfico 3: Top Áreas (Bar)
  const cardBar = document.createElement('div');
  cardBar.className = 'card-dark';
  cardBar.innerHTML = `
    <h3 style="margin: 0 0 12px 0; font-size: 14px; color: var(--ink);">Top 5 Áreas por Generación</h3>
    <div style="height: 280px;">
      <canvas id="chartResidualTopAreas"></canvas>
    </div>
  `;
  chartsGrid.appendChild(cardBar);
  
  // Gráfico 4: Registro Detallado (Tabla)
  const cardTable = document.createElement('div');
  cardTable.className = 'card-dark';
  cardTable.style.gridColumn = 'span 1';
  cardTable.innerHTML = `
    <h3 style="margin: 0 0 12px 0; font-size: 14px; color: var(--ink);">Registro de Generación por Área</h3>
    <div style="overflow-x: auto;">
      <table id="tableResiduosDetalle" style="width: 100%; border-collapse: collapse; font-size: 11px;">
        <thead>
          <tr style="border-bottom: 1px solid var(--border); background: rgba(255,255,255,0.02);">
            <th style="text-align: left; padding: 8px; color: var(--ink3);">Área</th>
            <th style="text-align: right; padding: 8px; color: var(--ink3);">Cantidad</th>
            <th style="text-align: right; padding: 8px; color: var(--ink3);">% Total</th>
          </tr>
        </thead>
        <tbody id="tBodyResiduosDetalle"></tbody>
      </table>
    </div>
  `;
  chartsGrid.appendChild(cardTable);
  
  container.appendChild(chartsGrid);
  
  // Renderizar gráficos
  setTimeout(() => {
    renderChartAreas(generacion);
    renderChartTipos(generacion);
    renderChartTopAreas(generacion);
    renderTableDetalle(generacion);
  }, 100);
}

function renderChartAreas(generacion) {
  const areas = generacion.por_area || {};
  const labels = Object.keys(areas);
  const data = Object.values(areas).map(a => a.total_kg || 0);
  
  if (labels.length === 0) return;
  
  const cv = document.getElementById('chartResidualAreas');
  if (!cv) return;
  
  if (window.chartsResiduos && window.chartsResiduos.areas) {
    window.chartsResiduos.areas.destroy();
  }
  
  const colors = generateColors(labels.length);
  
  if (!window.chartsResiduos) window.chartsResiduos = {};
  window.chartsResiduos.areas = new Chart(cv, {
    type: 'pie',
    data: {
      labels: labels,
      datasets: [{
        data: data,
        backgroundColor: colors,
        borderColor: 'var(--panel)',
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'right',
          labels: {
            color: getColors().ink2,
            font: { size: 9 },
            padding: 8
          }
        },
        tooltip: {
          callbacks: {
            label: ctx => {
              const label = ctx.label || '';
              const value = ctx.raw || 0;
              const total = data.reduce((a, b) => a + b, 0);
              const pct = ((value / total) * 100).toFixed(1);
              return `${label}: ${value.toFixed(0)} kg (${pct}%)`;
            }
          }
        }
      }
    }
  });
}

function renderChartTipos(generacion) {
  const tipos = generacion.por_tipo || {};
  const labels = Object.keys(tipos);
  const data = Object.values(tipos).map(t => t.total_kg || 0);
  
  if (labels.length === 0) return;
  
  const cv = document.getElementById('chartResidualTipos');
  if (!cv) return;
  
  if (window.chartsResiduos && window.chartsResiduos.tipos) {
    window.chartsResiduos.tipos.destroy();
  }
  
  const colors = generateColors(labels.length);
  
  if (!window.chartsResiduos) window.chartsResiduos = {};
  window.chartsResiduos.tipos = new Chart(cv, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [{
        data: data,
        backgroundColor: colors,
        borderColor: 'var(--panel)',
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '50%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            color: getColors().ink2,
            font: { size: 9 },
            padding: 8
          }
        },
        tooltip: {
          callbacks: {
            label: ctx => {
              const label = ctx.label || '';
              const value = ctx.raw || 0;
              const total = data.reduce((a, b) => a + b, 0);
              const pct = ((value / total) * 100).toFixed(1);
              return `${label}: ${value.toFixed(0)} kg (${pct}%)`;
            }
          }
        }
      }
    }
  });
}

function renderChartTopAreas(generacion) {
  const areas = generacion.por_area || {};
  
  // Top 5
  const sorted = Object.entries(areas)
    .sort((a, b) => (b[1].total_kg || 0) - (a[1].total_kg || 0))
    .slice(0, 5);
  
  if (sorted.length === 0) return;
  
  const labels = sorted.map(e => e[0]);
  const data = sorted.map(e => e[1].total_kg || 0);
  
  const cv = document.getElementById('chartResidualTopAreas');
  if (!cv) return;
  
  if (window.chartsResiduos && window.chartsResiduos.topAreas) {
    window.chartsResiduos.topAreas.destroy();
  }
  
  const colors = sorted.map((_, i) => generateColors(5)[i]);
  
  if (!window.chartsResiduos) window.chartsResiduos = {};
  window.chartsResiduos.topAreas = new Chart(cv, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'kg de residuos',
        data: data,
        backgroundColor: colors,
        borderColor: 'rgba(255,255,255,0.05)',
        borderWidth: 1,
        borderRadius: 4
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        x: {
          grid: { color: getColors().grid },
          ticks: { color: getColors().ink3, font: { size: 9 } }
        },
        y: {
          grid: { display: false },
          ticks: { color: getColors().ink3, font: { size: 9 } }
        }
      }
    }
  });
}

function renderTableDetalle(generacion) {
  const areas = generacion.por_area || {};
  const tbody = document.getElementById('tBodyResiduosDetalle');
  if (!tbody) return;
  
  const totalKg = generacion.total_kg_periodo || 1;
  
  const rows = Object.entries(areas)
    .sort((a, b) => (b[1].total_kg || 0) - (a[1].total_kg || 0))
    .map(([area, data]) => {
      const kg = data.total_kg || 0;
      const pct = ((kg / totalKg) * 100).toFixed(1);
      return `
        <tr style="border-bottom: 1px solid var(--border); hover: background rgba(255,255,255,0.02)">
          <td style="padding: 8px; color: var(--ink2);">${area}</td>
          <td style="padding: 8px; text-align: right; font-weight: 600; color: var(--ink);">${kg.toFixed(1)} kg</td>
          <td style="padding: 8px; text-align: right; color: var(--ink3);">${pct}%</td>
        </tr>
      `;
    });
  
  tbody.innerHTML = rows.join('');
}

function generateColors(n) {
  const hues = [
    '#059669', '#2563eb', '#dc2626', '#ea580c', '#8b5cf6',
    '#ec4899', '#06b6d4', '#eab308', '#d97706', '#10b981'
  ];
  const colors = [];
  for (let i = 0; i < n; i++) {
    colors.push(hues[i % hues.length]);
  }
  return colors;
}

// Integración con el sistema principal
if (typeof setView === 'function') {
  // Interceptar cambios de vista
  const originalSetView = window.setView;
  window.setView = function(v) {
    if (v === 'residuos') {
      originalSetView(v);
      setTimeout(renderResiduos, 50);
    } else {
      originalSetView(v);
    }
  };
}
