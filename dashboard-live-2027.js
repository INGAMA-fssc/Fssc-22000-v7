/**
 * =========================================================================
 * INGAMA — CENTRO EJECUTIVO EN VIVO 2027 (FSSC 22000 v6 → v7 · ISO 22002:2025)
 * 100% Supabase en Tiempo Real · 6 Perfiles Ejecutivos · Chart.js · Firma 2
 * =========================================================================
 */
(function () {
  const SB_URL = 'https://wqyxlhiqicsfvbhecgwe.supabase.co';
  const SB_KEY = 'sb_publishable_4lzI3NeyroWviQhOd0LHLQ_p766xPH1';
  const SHEET_IDS_2027 = {
    'RC.PD.01': '1Te0Y_BDVk7TeBhW84HIocVK7potDeAD65TAiOiyPykU',
    'RC.PD.02': '1_BuyFsNwZBmGhBY9XzIkfOFTKc2ZsQKaY0kiNkJ4feA',
    'RC.PD.03': '1MHFf_S64MDX3ESzyv1UFwDOWK1SfIHxHKXrAQvaTZ9Q',
    'RC.PD.04': '1IaWUVrat-NDpfNCa1KNiebrxeRdOPHoD6bKqsKg7-vg',
    'RC.PD.05': '1lVguGljb-e1ighSVayAx77yfjol6vy1qP1vkizpGLIc',
    'RC.PD.07': '1z-tkPzDyZ5HG0N3dKcpTmXOj3wPQdxO2ZGzDuPYSX0E',
  };

  const SIG_STORAGE_KEY = 'ingama_dash_firma2_v1';
  const SIGNER_NAME_KEY = 'ingama_dash_signer2_name_v1';

  const LIVE_STATE = {
    rows: [],
    catalogo: [],
    personal: [],
    lastSyncAt: null,
    loading: false,
    loadedOnce: false,
    subtab: 'ejecutivo', // 'ejecutivo' | 'operacional' | 'trazabilidad' | 'mapa' | 'rrhh'
    opSubtab: 'aprobaciones', // 'aprobaciones' | 'recepcion' | 'registros'
    selectedLot: '',
    filterStatus: 'PENDIENTE',
    searchQuery: '',
    previewRole: 'ADMIN',
    activeApproveRow: null,
    firmaHasStroke: false,
    savedFirma2: null,
    charts: {},
  };
  function getDashSheetId(codigo) {
    const cat = (LIVE_STATE.catalogo || []).find(c => c.codigo_registro === codigo);
    if (cat && cat.drive_spreadsheet_id) return String(cat.drive_spreadsheet_id).trim();
    return SHEET_IDS_2027[codigo] || null;
  }

  // Mapeo dual ISO/TS 22002-1 (v6) -> ISO 22002-100:2025 + ISO 22002-1:2025 (FSSC 22000 v7)
  const PPR_CLAUSES_V7 = [
    { key: '8.2.4_a', v6: '8.2.4 a,b', v7: 'ISO 22002-100 §5–6', icon: '🏭', title: 'Infraestructuras, Edificios y Layout', filter: 'ppr01', btn: 'sb-ppr01', owner: 'Producción / Mant.' },
    { key: '8.2.4_b', v6: '8.2.4 c', v7: 'ISO 22002-100 §7', icon: '💧', title: 'Suministros: Agua, Aire y Energía', filter: 'ppr02', btn: 'sb-ppr02', owner: 'Mantenimiento' },
    { key: '8.2.4_c', v6: '8.2.4 d', v7: 'ISO 22002-100 §8 & §13', icon: '🛡️', title: 'Manejo de Residuos y Control Vectorial', filter: 'ppr03', btn: 'sb-ppr03', owner: 'Calidad' },
    { key: '8.2.4_d', v6: '8.2.4 e', v7: 'ISO 22002-100 §9', icon: '🔧', title: 'Idoneidad, Calibración y Mantenimiento', filter: 'ppr04', btn: 'sb-ppr04', owner: 'Mantenimiento' },
    { key: '8.2.4_e', v6: '8.2.4 f', v7: 'ISO 22002-100 §10.1', icon: '🤝', title: 'Evaluación y Aprobación de Proveedores', filter: 'ppr05', btn: 'sb-ppr05', owner: 'Gerencia Adm.' },
    { key: '8.2.4_f', v6: '8.2.4 g', v7: 'ISO 22002-100 §10.2', icon: '📦', title: 'Recepción de Materiales e Insumos', filter: 'ppr06', btn: 'sb-ppr06', owner: 'Almacén / Adm.' },
    { key: '8.2.4_g', v6: '8.2.4 h', v7: 'ISO 22002-1:2025 §11', icon: '🔄', title: 'Prevención de Contaminación Cruzada', filter: 'ppr07', btn: 'sb-ppr07', owner: 'Calidad' },
    { key: '8.2.4_h', v6: '8.2.4 i', v7: 'ISO 22002-100 §12', icon: '🧹', title: 'Limpieza, Saneamiento y Validación POES', filter: 'ppr08', btn: 'sb-ppr08', owner: 'Calidad / Planta' },
    { key: '8.2.4_i', v6: '8.2.4 j', v7: 'ISO 22002-100 §14', icon: '👥', title: 'Higiene del Personal, Salud e Indumentaria', filter: 'ppr09', btn: 'sb-ppr09', owner: 'RRHH / Calidad' },
    { key: '8.2.4_j', v6: '8.2.4 k', v7: 'ISO 22002-1:2025 §16', icon: '🏷️', title: 'Información del Producto y Trazabilidad', filter: 'ppr10', btn: 'sb-ppr10', owner: 'Calidad / Empaque' },
    { key: '8.2.4_k', v6: '8.2.4 +', v7: 'ISO 22002-100 §15', icon: '🚚', title: 'Almacenamiento, Despacho y Materiales Frágiles', filter: 'ppr11', btn: 'sb-ppr11', owner: 'Producción / Calidad' },
  ];

  const ROLE_CONFIG = {
    ADMIN: {
      label: '👑 Administrador',
      eyebrow: 'GOBERNANZA DIGITAL SGIA · ACCESO MAESTRO',
      headline: 'Centro de Mando Integral FSSC 22000 v7',
      normRef: 'ISO 22000:2018 + ISO 22002:2025 + FSSC v7 Gobernanza Digital',
      desc: 'Supervisión total en tiempo real de Control Operacional, Prerrequisitos ISO 22002:2025, Trazabilidad RC.TR.01–05, RRHH y doble firma sincronizada con Google Drive.',
      canApprove: true,
      defaultSubtab: 'ejecutivo',
      tabs: ['ejecutivo', 'operacional', 'trazabilidad', 'mapa', 'rrhh'],
      pillars: ['produccion', 'calidad', 'ppr', 'rrhh', 'fssc'],
      sidebarIds: ['sb-live2027', 'sb-sgia', 'sb-parent-control', 'sb-ppr', 'sb-parent-reqs', 'sb-parent-mejora'],
    },
    GERENTE_GENERAL: {
      label: '🏢 Gerente General',
      eyebrow: 'DIRECCIÓN GENERAL · ENFOQUE 100% PRODUCTIVO',
      headline: 'Panel Ejecutivo de Producción y Rendimiento de Zafra',
      normRef: 'Flujo Productivo Completo RC.PD.01 ➔ RC.PD.13 · Rendimientos, Mermas y Despacho',
      desc: 'Vista exclusiva de producción: kilos recepcionados, avance por etapa (RC.PD.01 a RC.PD.13), rendimiento real cáscara→almendra, cajas embaladas y despachos de exportación.',
      canApprove: false,
      defaultSubtab: 'ejecutivo',
      tabs: ['ejecutivo', 'operacional', 'trazabilidad'],
      pillars: ['produccion'],
      sidebarIds: ['sb-live2027', 'sb-parent-control'],
    },
    GERENTE_ADM: {
      label: '📊 Gerente Adm.',
      eyebrow: 'GERENCIA ADMINISTRATIVA · VISIÓN INTEGRAL + SEGUIMIENTO PRODUCCIÓN',
      headline: 'Control Integral SGIA, Trazabilidad y Firma 2 Producción',
      normRef: 'Esquema SGIA 2026→2027 (Control Operacional · Prerrequisitos · Trazabilidad RC.TR) · Firma 2',
      desc: 'Visión completa de toda la planta (igual que 2026 por áreas FSSC v7) más Trazabilidad completa por lote (RC.TR.01–05) y bandeja de Autorización (Firma 2) de Producción.',
      canApprove: true,
      defaultSubtab: 'ejecutivo',
      tabs: ['ejecutivo', 'operacional', 'trazabilidad', 'mapa', 'rrhh'],
      pillars: ['produccion', 'calidad', 'ppr', 'rrhh', 'fssc'],
      sidebarIds: ['sb-live2027', 'sb-sgia', 'sb-parent-control', 'sb-ppr', 'sb-parent-reqs', 'sb-parent-mejora'],
    },
    JEFE_PRODUCCION: {
      label: '👷 Jefe de Producción',
      eyebrow: 'JEFATURA DE PRODUCCIÓN · CONTROL OPERACIONAL & ARMADO DE LOTES',
      headline: 'Control Operacional de Planta y Trazabilidad de Lotes (RC.TR)',
      normRef: 'Flujo RC.PD.01 ➔ RC.PD.15 · Armado de Lotes · Trazabilidad RC.TR.01–05 · PPRs Planta',
      desc: 'Seguimiento operativo de cada lote desde Recepción (RC.PD.01) hasta Despacho (RC.PD.13/15), control de mermas por etapa, armado documental de trazabilidad y Firma 2 operativa.',
      canApprove: true,
      defaultSubtab: 'trazabilidad',
      tabs: ['ejecutivo', 'operacional', 'trazabilidad', 'mapa'],
      pillars: ['produccion', 'ppr'],
      sidebarIds: ['sb-live2027', 'sb-parent-control', 'sb-ppr'],
    },
    JEFE_CALIDAD: {
      label: '🔬 Jefe de Calidad',
      eyebrow: 'JEFATURA DE CALIDAD · SEGUIMIENTO DE INOCUIDAD Y TENDENCIAS',
      headline: 'Seguimiento de Calidad, Tendencias RC.CC y Control PCC/PPRO',
      normRef: 'ISO 22000 §8.5 · ISO 22002-1:2025 · Tendencias RC.CC.01–17 · HACCP & PPRs',
      desc: 'Seguimiento integral de Calidad: tendencias de inocuidad (RC.CC), inspección sanitaria en recepción, Plan HACCP/PCCs, PPRs ISO 22002:2025, Salidas No Conformes y Trazabilidad.',
      canApprove: false,
      defaultSubtab: 'ejecutivo',
      tabs: ['ejecutivo', 'operacional', 'trazabilidad', 'mapa'],
      pillars: ['calidad', 'ppr', 'fssc'],
      sidebarIds: ['sb-live2027', 'sb-sgia', 'sb-parent-control', 'sb-ppr', 'sb-parent-reqs', 'sb-parent-mejora'],
    },
    RRHH: {
      label: '👥 RRHH',
      eyebrow: 'COMPETENCIA Y CULTURA · §7.2 & FSSC v7 2.5.8',
      headline: 'Gestión de Competencias, Higiene y Cultura de Inocuidad',
      normRef: 'ISO 22000 §7.2 Competencia · ISO 22002-100 §14 Higiene · FSSC v7 2.5.8 Cultura Conductual',
      desc: 'Matriz real de personal habilitado en planta, cumplimiento de higiene e indumentaria, programa anual de capacitación BPM/HACCP, carnets sanitarios y evidencia conductual.',
      canApprove: false,
      defaultSubtab: 'ejecutivo',
      tabs: ['ejecutivo', 'rrhh', 'mapa'],
      pillars: ['rrhh', 'ppr', 'fssc'],
      sidebarIds: ['sb-live2027', 'sb-sgia', 'sb-ppr', 'sb-parent-reqs'],
    },
    ASESOR: {
      label: '📋 Asesor FSSC',
      eyebrow: 'AUDITORÍA Y TRANSICIÓN · FSSC 22000 v6 → v7',
      headline: 'Evaluación de Conformidad, Evidencia Digital y Brechas v7',
      normRef: 'Esquema FSSC 22000 v7 (Mayo 2026) · GFSI v2024 · Ventana Mayo 2027 – Abril 2028',
      desc: 'Revisión independiente (solo lectura) de trazabilidad digital inalterable (RC.TR.01–05), doble firma electrónica, balance de masa por lote y transición a ISO 22002:2025.',
      canApprove: false,
      defaultSubtab: 'ejecutivo',
      tabs: ['ejecutivo', 'operacional', 'trazabilidad', 'mapa', 'rrhh'],
      pillars: ['produccion', 'calidad', 'ppr', 'rrhh', 'fssc'],
      sidebarIds: ['sb-live2027', 'sb-sgia', 'sb-parent-control', 'sb-ppr', 'sb-parent-reqs', 'sb-parent-mejora'],
    },
  };

  async function sbFetch(path, options = {}) {
    const headers = {
      apikey: SB_KEY,
      Authorization: `Bearer ${SB_KEY}`,
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    };
    const res = await fetch(`${SB_URL}/rest/v1/${path}`, { ...options, headers });
    const text = await res.text();
    if (!res.ok) throw new Error(text || `HTTP ${res.status}`);
    if (!text || res.status === 204) return null;
    try { return JSON.parse(text); } catch { return null; }
  }

  function fmtDateLatam(val) {
    if (!val) return '—';
    const m = String(val).match(/^(\d{4})-(\d{2})-(\d{2})/);
    return m ? `${m[3]}/${m[2]}/${m[1]}` : String(val);
  }

  function fmtTimeNow(d) {
    if (!d) return '—';
    return d.toLocaleTimeString('es-BO', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  }

  function fmtNum(n, dec = 1) {
    const v = Number(n);
    if (!Number.isFinite(v)) return '0';
    return v.toLocaleString('es-BO', { minimumFractionDigits: dec, maximumFractionDigits: dec });
  }

  function esc(s) {
    return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function isRow2027(r) {
    if (r.codigo_registro === 'RC.PD.01') return true;
    if (r.origen === 'APP_WEB' || r.origen === 'API') return true;
    if (r.fecha_registro && r.fecha_registro >= '2026-12-01') return true;
    return false;
  }

  function isApproved(r) {
    const dp = r.datos_payload || {};
    return dp.estado_aprobacion === 'APROBADO' && Boolean(dp.firma_seguimiento);
  }

  function destroyCharts() {
    Object.keys(LIVE_STATE.charts).forEach(k => {
      try { if (LIVE_STATE.charts[k]) LIVE_STATE.charts[k].destroy(); } catch (_) {}
    });
    LIVE_STATE.charts = {};
  }

  function injectStyles() {
    if (document.getElementById('live2027Styles')) return;
    const st = document.createElement('style');
    st.id = 'live2027Styles';
    st.textContent = `
      .lv-wrap { max-width: 1420px; margin: 0 auto; padding: 2px 2px 48px; }

      /* Encabezado Editorial Ejecutivo (armonizado con SGIA) */
      .lv-top-bar {
        display:flex; justify-content:space-between; align-items:flex-end; gap:16px; flex-wrap:wrap;
        padding-bottom:14px; margin-bottom:16px; border-bottom:1px solid var(--border, #E5E7EB);
      }
      .lv-eyebrow {
        font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:0.14em;
        color:var(--accent, #059669); display:flex; align-items:center; gap:8px; margin-bottom:4px;
      }
      .lv-pulse { width:8px; height:8px; border-radius:50%; background:#10B981; box-shadow:0 0 0 3px rgba(16,185,129,0.22); display:inline-block; }
      .lv-h1 {
        font-family:var(--serif, "Fraunces", Georgia, serif); font-size:26px; font-weight:700;
        color:var(--ink, #111827); margin:0; line-height:1.2; letter-spacing:-0.01em;
      }
      .lv-norm-sub {
        font-size:12.5px; color:var(--ink3, #6B7280); margin-top:4px; display:flex; align-items:center; gap:8px; flex-wrap:wrap;
      }

      /* Selector de Perfiles Estilo Enterprise */
      .lv-role-shell {
        background:var(--bg-elevated, #FFFFFF); border:1px solid var(--border, #E5E7EB);
        border-radius:14px; padding:12px 16px; margin-bottom:16px; box-shadow:var(--shadow-sm);
      }
      .lv-role-tabs { display:flex; gap:6px; flex-wrap:wrap; align-items:center; }
      .lv-role-tab {
        border:1px solid var(--border, #E5E7EB); background:var(--bg, #F9FAFB); color:var(--ink2, #374151);
        border-radius:9px; padding:7px 13px; font-size:12.5px; font-weight:700; cursor:pointer; transition:all .15s;
      }
      .lv-role-tab:hover { border-color:var(--accent, #059669); color:var(--ink, #111827); }
      .lv-role-tab.active {
        background:linear-gradient(135deg, #064E3B 0%, #0A2463 100%); color:#FFFFFF; border-color:transparent;
        box-shadow:0 4px 12px rgba(6,78,59,0.22);
      }
      .lv-role-context {
        margin-top:10px; padding-top:10px; border-top:1px solid var(--border-soft, #F3F4F6);
        display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap;
        font-size:12.5px; color:var(--ink2, #374151);
      }

      /* Tarjetas KPI Estilo .stat Nativo */
      .lv-stat-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:14px; margin-bottom:16px; }
      .lv-stat {
        background:var(--bg-elevated, #FFFFFF); border:1px solid var(--border, #E5E7EB);
        border-radius:12px; padding:16px 18px; box-shadow:var(--shadow-sm); position:relative; overflow:hidden;
      }
      .lv-stat::before { content:""; position:absolute; top:0; left:0; width:4px; height:100%; background:var(--stat-accent, #059669); }
      .lv-stat-lbl { font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; color:var(--ink3, #6B7280); }
      .lv-stat-val { font-family:var(--serif, "Fraunces", Georgia, serif); font-size:28px; font-weight:700; color:var(--ink, #111827); margin:4px 0 3px; line-height:1.15; }
      .lv-stat-foot { font-size:12px; color:var(--ink3, #6B7280); display:flex; align-items:center; gap:6px; flex-wrap:wrap; }

      /* Barra de Sub-vistas */
      .lv-nav {
        display:flex; gap:6px; flex-wrap:wrap; margin-bottom:16px; padding:5px;
        background:var(--bg-muted, #F3F4F6); border:1px solid var(--border, #E5E7EB); border-radius:11px;
      }
      .lv-nav-btn {
        border:none; background:transparent; color:var(--ink2, #374151); border-radius:8px;
        padding:8px 14px; font-size:12.5px; font-weight:700; cursor:pointer; transition:all .15s;
      }
      .lv-nav-btn:hover { color:var(--ink, #111827); }
      .lv-nav-btn.active { background:var(--bg-elevated, #FFFFFF); color:var(--ink, #111827); box-shadow:var(--shadow-sm); }

      /* Paneles Ejecutivos de 2 Columnas */
      .lv-split { display:grid; grid-template-columns:1.35fr 1fr; gap:16px; margin-bottom:16px; }
      @media (max-width: 980px) { .lv-split { grid-template-columns:1fr; } }
      .lv-panel {
        background:var(--bg-elevated, #FFFFFF); border:1px solid var(--border, #E5E7EB);
        border-radius:14px; padding:18px 20px; margin-bottom:16px; box-shadow:var(--shadow-sm);
      }
      .lv-panel-hdr { display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:14px; }
      .lv-panel-title { font-family:var(--serif, "Fraunces", Georgia, serif); font-size:17px; font-weight:700; color:var(--ink, #111827); display:flex; align-items:center; gap:8px; }
      .lv-panel-sub { font-size:12px; color:var(--ink3, #6B7280); }
      .lv-chart-box { position:relative; height:235px; width:100%; }

      /* Botones */
      .lv-btn { border:1px solid transparent; border-radius:9px; padding:8px 14px; font-size:12.5px; font-weight:700; cursor:pointer; display:inline-flex; align-items:center; gap:6px; transition:all .15s; font-family:inherit; }
      .lv-btn-primary { background:#059669; color:#FFFFFF; }
      .lv-btn-primary:hover { background:#047857; }
      .lv-btn-navy { background:#0A2463; color:#FFFFFF; }
      .lv-btn-navy:hover { background:#1E3A8A; }
      .lv-btn-ghost { background:rgba(255,255,255,0.14); color:#fff; border-color:rgba(255,255,255,0.28); }
      .lv-btn-outline { background:var(--bg-elevated, #FFFFFF); color:var(--ink, #111827); border-color:var(--border, #D1D5DB); }
      .lv-btn-outline:hover { border-color:#059669; color:#059669; }

      /* Chips y Estados */
      .lv-chip { display:inline-flex; align-items:center; gap:4px; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700; background:var(--bg-muted, #F3F4F6); color:var(--ink2, #374151); border:1px solid var(--border, #E5E7EB); }
      .lv-chip.ok { background:#ECFDF5; color:#065F46; border-color:#A7F3D0; }
      .lv-chip.warn { background:#FFFBEB; color:#92400E; border-color:#FDE68A; }
      .lv-chip.blue { background:#EFF6FF; color:#1E40AF; border-color:#BFDBFE; }
      .lv-chip.gold { background:#FEFCE8; color:#854D0E; border-color:#FEF08A; }
      :root[data-theme="dark"] .lv-chip.ok { background:rgba(16,185,129,0.15); color:#6EE7B7; border-color:rgba(16,185,129,0.3); }
      :root[data-theme="dark"] .lv-chip.warn { background:rgba(245,158,11,0.15); color:#FCD34D; border-color:rgba(245,158,11,0.3); }
      :root[data-theme="dark"] .lv-chip.blue { background:rgba(59,130,246,0.15); color:#93C5FD; border-color:rgba(59,130,246,0.3); }
      :root[data-theme="dark"] .lv-chip.gold { background:rgba(212,175,55,0.16); color:#FDE047; border-color:rgba(212,175,55,0.35); }

      /* Grids de Arquitectura FSSC v7 */
      .lv-grid-3 { display:grid; grid-template-columns:repeat(auto-fit, minmax(290px, 1fr)); gap:14px; }
      .lv-grid-4 { display:grid; grid-template-columns:repeat(auto-fill, minmax(235px, 1fr)); gap:10px; }
      .lv-box {
        border:1px solid var(--border, #E5E7EB); border-radius:12px; padding:14px 16px;
        background:var(--bg, #F9FAFB); display:flex; flex-direction:column; gap:7px; transition:all .15s;
      }
      :root[data-theme="dark"] .lv-box { background:rgba(17,24,39,0.65); }
      .lv-box.clickable { cursor:pointer; }
      .lv-box.clickable:hover { border-color:var(--accent, #10B981); transform:translateY(-1px); box-shadow:var(--shadow-md); }
      .lv-box-code { font-family:var(--mono, monospace); font-size:11px; font-weight:700; color:var(--accent, #059669); }
      .lv-box-title { font-size:13.5px; font-weight:800; color:var(--ink, #111827); }
      .lv-box-desc { font-size:12px; color:var(--ink3, #6B7280); line-height:1.45; }

      /* Lista de Aprobaciones y Bitácora */
      .lv-cp-item {
        display:flex; justify-content:space-between; align-items:center; gap:14px; flex-wrap:wrap;
        padding:14px 16px; border:1px solid var(--border, #E5E7EB); border-radius:12px; margin-bottom:10px;
        background:var(--bg, #F9FAFB);
      }
      :root[data-theme="dark"] .lv-cp-item { background:rgba(17,24,39,0.65); }
      .lv-audit-row {
        display:flex; justify-content:space-between; align-items:center; gap:10px; padding:9px 11px;
        border-bottom:1px solid var(--border-soft, #F3F4F6); font-size:12.5px;
      }
      .lv-audit-row:last-child { border-bottom:none; }

      /* Tablas Oficiales (contraste garantizado) */
      .lv-table-wrap { overflow-x:auto; border:1px solid var(--border, #D1D5DB); border-radius:11px; background:#FFFFFF; }
      .lv-table { width:100%; border-collapse:collapse; font-size:12.5px; color:#0F172A; }
      .lv-table th { background:#091911; color:#FFFFFF; padding:9px 11px; text-align:left; font-size:11px; text-transform:uppercase; letter-spacing:0.04em; white-space:nowrap; }
      .lv-table td { padding:8px 11px; border-bottom:1px solid #E5E7EB; color:#0F172A; white-space:nowrap; }
      .lv-table tr:nth-child(even) td { background:#F9FAFB; }
      .lv-table tr.lv-tot td { background:#ECFDF5; font-weight:800; color:#064E3B; border-top:2px solid #064E3B; }
      .lv-num { text-align:right; font-family:var(--mono, monospace); }

      /* Modales */
      .lv-modal-backdrop { position:fixed; inset:0; background:rgba(3,7,18,0.75); z-index:10050; display:none; align-items:center; justify-content:center; padding:16px; backdrop-filter:blur(4px); }
      .lv-modal-backdrop.open { display:flex; }
      .lv-modal { background:#FFFFFF; color:#0F172A; border-radius:16px; width:min(960px, 100%); max-height:92vh; display:flex; flex-direction:column; overflow:hidden; box-shadow:0 25px 60px rgba(0,0,0,0.4); }
      .lv-modal-hdr { display:flex; justify-content:space-between; align-items:center; padding:14px 18px; background:#091911; color:#FFFFFF; }
      .lv-modal-body { padding:16px 18px; overflow-y:auto; flex:1; background:#FFFFFF; color:#0F172A; }
      .lv-modal-ftr { display:flex; justify-content:flex-end; gap:8px; padding:12px 18px; border-top:1px solid #E5E7EB; background:#F9FAFB; }
      .lv-sig-pad { width:100%; height:170px; border:2px dashed #94A3B8; border-radius:12px; background:#FFFFFF; touch-action:none; cursor:crosshair; display:block; }
      .lv-sheet-tbl { width:100%; border-collapse:collapse; font-size:12px; color:#0F172A; }
      .lv-sheet-tbl th, .lv-sheet-tbl td { border:1px solid #94A3B8; padding:5px 7px; color:#0F172A; }
      .lv-sheet-tbl th { background:#0A2463; color:#FFFFFF; }
      .lv-sheet-tbl .sub th { background:#E8F0FE; color:#0A2463; }
      .lv-toast { position:fixed; bottom:20px; right:20px; z-index:10100; background:#064E3B; color:#FFFFFF; padding:12px 16px; border-radius:11px; font-size:13px; font-weight:700; box-shadow:0 12px 30px rgba(0,0,0,0.3); display:none; max-width:390px; }
      .lv-toast.err { background:#B91C1C; }
      .lv-toast.show { display:block; }
    `;
    document.head.appendChild(st);
  }

  function showLiveToast(msg, isErr = false) {
    let el = document.getElementById('lvToast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'lvToast';
      el.className = 'lv-toast';
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.className = `lv-toast show${isErr ? ' err' : ''}`;
    clearTimeout(el._t);
    el._t = setTimeout(() => el.classList.remove('show'), 4000);
  }

  function ensureModals() {
    if (document.getElementById('lvPreviewModal')) return;
    const wrap = document.createElement('div');
    wrap.innerHTML = `
      <div class="lv-modal-backdrop" id="lvPreviewModal" onclick="if(event.target===this) window.INGAMA_LIVE.closePreview()">
        <div class="lv-modal">
          <div class="lv-modal-hdr">
            <strong id="lvPreviewTitle">Planilla Oficial</strong>
            <button type="button" class="lv-btn lv-btn-ghost" onclick="window.INGAMA_LIVE.closePreview()">✕ Cerrar</button>
          </div>
          <div class="lv-modal-body" id="lvPreviewBody"></div>
          <div class="lv-modal-ftr" id="lvPreviewFooter"></div>
        </div>
      </div>

      <div class="lv-modal-backdrop" id="lvSignModal" onclick="if(event.target===this) window.INGAMA_LIVE.closeSignModal()">
        <div class="lv-modal" style="width:min(540px, 100%);">
          <div class="lv-modal-hdr">
            <strong id="lvSignTitle">✍️ Autorizar Registro (Firma 2 — Seguimiento)</strong>
            <button type="button" class="lv-btn lv-btn-ghost" onclick="window.INGAMA_LIVE.closeSignModal()">✕</button>
          </div>
          <div class="lv-modal-body">
            <div id="lvSignSummary" style="background:#ECFDF5; border:1px solid #A7F3D0; border-radius:10px; padding:10px 12px; margin-bottom:12px; font-size:12.5px; color:#064E3B;"></div>
            <div style="margin-bottom:10px;">
              <label style="display:block; font-size:12px; font-weight:700; color:#334155; margin-bottom:4px;">Nombre del Responsable de Seguimiento (Firma 2)</label>
              <input type="text" id="lvSigner2Name" placeholder="ej. Jefe de Calidad / Gerente" style="width:100%; padding:9px 11px; border:1.5px solid #CBD5E1; border-radius:9px; font-size:13.5px; font-weight:600; color:#0F172A; background:#fff; box-sizing:border-box;">
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
              <span style="font-size:12px; font-weight:700; color:#334155;">Firma digital transparente (Supabase + Google Drive):</span>
              <button type="button" class="lv-btn lv-btn-outline" style="padding:4px 10px; font-size:11.5px;" onclick="window.INGAMA_LIVE.clearSignCanvas()">🧹 Limpiar</button>
            </div>
            <canvas id="lvSignCanvas" class="lv-sig-pad"></canvas>
            <div id="lvSavedSigHint" style="font-size:11.5px; color:#15803D; margin-top:6px; display:none;">✅ Firma guardada cargada. Puedes aprobar directo o limpiar para volver a firmar.</div>
          </div>
          <div class="lv-modal-ftr">
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.closeSignModal()">Cancelar</button>
            <button type="button" class="lv-btn lv-btn-primary" id="lvBtnConfirmSign" onclick="window.INGAMA_LIVE.confirmApproveFirma2()">✅ Autorizar y Sincronizar Drive</button>
          </div>
        </div>
      </div>
    `;
    document.body.appendChild(wrap);
    setupSignCanvas();
  }

  function setupSignCanvas() {
    const canvas = document.getElementById('lvSignCanvas');
    if (!canvas || canvas._ready) return;
    canvas._ready = true;
    const ctx = canvas.getContext('2d');
    let drawing = false, lastPt = null, lastMid = null;

    function resize() {
      const rect = canvas.getBoundingClientRect();
      if (!rect.width) return;
      canvas.width = Math.round(rect.width * 2);
      canvas.height = Math.round(rect.height * 2);
      ctx.setTransform(2, 0, 0, 2, 0, 0);
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      ctx.strokeStyle = '#0A2463';
      ctx.lineWidth = 2.4;
    }
    function getPt(e) {
      const r = canvas.getBoundingClientRect();
      const t = e.touches ? e.touches[0] : e;
      return { x: t.clientX - r.left, y: t.clientY - r.top };
    }
    function start(e) {
      e.preventDefault();
      if (canvas.width < 10) resize();
      drawing = true;
      LIVE_STATE.firmaHasStroke = true;
      const p = getPt(e);
      lastPt = p; lastMid = p;
      ctx.beginPath();
      ctx.arc(p.x, p.y, 1.2, 0, Math.PI * 2);
      ctx.fillStyle = '#0A2463';
      ctx.fill();
    }
    function move(e) {
      if (!drawing) return;
      e.preventDefault();
      const p = getPt(e);
      const mid = { x: (lastPt.x + p.x) / 2, y: (lastPt.y + p.y) / 2 };
      ctx.beginPath();
      ctx.moveTo(lastMid.x, lastMid.y);
      ctx.quadraticCurveTo(lastPt.x, lastPt.y, mid.x, mid.y);
      ctx.stroke();
      lastPt = p; lastMid = mid;
    }
    function end() { drawing = false; }

    canvas.addEventListener('pointerdown', start);
    canvas.addEventListener('pointermove', move);
    window.addEventListener('pointerup', end);
    canvas._resize = resize;
  }

  function exportTransparentFirma2(src) {
    const w = src.width, h = src.height;
    if (!w || !h) return null;
    const ctx = src.getContext('2d');
    const data = ctx.getImageData(0, 0, w, h).data;
    let minX = w, minY = h, maxX = 0, maxY = 0, found = false;
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const i = (y * w + x) * 4;
        const lum = (data[i] + data[i + 1] + data[i + 2]) / 3;
        if (data[i + 3] > 20 && lum < 225) {
          if (x < minX) minX = x;
          if (y < minY) minY = y;
          if (x > maxX) maxX = x;
          if (y > maxY) maxY = y;
          found = true;
        }
      }
    }
    if (!found) return null;
    const pad = 10;
    minX = Math.max(0, minX - pad); minY = Math.max(0, minY - pad);
    maxX = Math.min(w - 1, maxX + pad); maxY = Math.min(h - 1, maxY + pad);
    const cw = Math.max(1, maxX - minX + 1), ch = Math.max(1, maxY - minY + 1);
    const scale = Math.min(280 / cw, 88 / ch, 1);
    const outW = Math.max(60, Math.round(cw * scale)), outH = Math.max(24, Math.round(ch * scale));
    const out = document.createElement('canvas');
    out.width = outW; out.height = outH;
    const octx = out.getContext('2d');
    octx.clearRect(0, 0, outW, outH);
    octx.drawImage(src, minX, minY, cw, ch, 0, 0, outW, outH);
    const outImg = octx.getImageData(0, 0, outW, outH);
    const px = outImg.data;
    for (let i = 0; i < px.length; i += 4) {
      const lum = (px[i] + px[i + 1] + px[i + 2]) / 3;
      if (lum > 225) px[i + 3] = 0;
      else if (lum > 180 && px[i + 3] > 0) px[i + 3] = Math.round(px[i + 3] * ((225 - lum) / 45));
    }
    octx.putImageData(outImg, 0, 0);
    return out.toDataURL('image/png');
  }

  async function loadLive2027(silent = false) {
    if (LIVE_STATE.loading) return;
    LIVE_STATE.loading = true;
    const container = document.getElementById('view-live2027');
    if (container && !LIVE_STATE.loadedOnce) {
      injectStyles();
      container.innerHTML = '<div class="lv-wrap"><div class="lv-panel" style="text-align:center; padding:44px; font-weight:700;">⏳ Sincronizando datos reales desde Supabase 2027...</div></div>';
    }
    try {
      const [rows, cat, staff] = await Promise.all([
        sbFetch('registros_produccion?select=*&order=fecha_registro.desc,created_at.desc&limit=300'),
        sbFetch('catalogo_registros?select=*&activo=eq.true&order=modulo.asc,orden_flujo.asc'),
        sbFetch('rpc/listar_personal_sgia', { method: 'POST', body: '{}' }).catch(() => []),
      ]);
      LIVE_STATE.rows = (rows || []).filter(isRow2027);
      LIVE_STATE.catalogo = cat || [];
      LIVE_STATE.personal = Array.isArray(staff) ? staff : [];
      LIVE_STATE.lastSyncAt = new Date();
      LIVE_STATE.loadedOnce = true;
      updateSidebarBadge();
      renderLive2027();
      if (!silent) showLiveToast(`✅ Sincronización completada (${LIVE_STATE.rows.length} registros en vivo)`);
    } catch (err) {
      if (container) {
        container.innerHTML = `<div class="lv-wrap"><div class="lv-panel" style="color:#B91C1C;">❌ Error conectando con Supabase: ${esc(err.message)}</div></div>`;
      }
    } finally {
      LIVE_STATE.loading = false;
    }
  }

  function updateSidebarBadge() {
    const badge = document.getElementById('sbLivePendingBadge');
    if (!badge) return;
    const cps = LIVE_STATE.rows.filter(r => r.codigo_registro === 'RC.PD.01');
    const pend = cps.filter(r => !isApproved(r)).length;
    if (pend > 0) {
      badge.textContent = `${pend} pend.`;
      badge.style.display = 'inline-block';
      badge.style.background = '#F59E0B';
      badge.style.color = '#1E293B';
    } else {
      badge.textContent = 'EN VIVO';
      badge.style.display = 'inline-block';
      badge.style.background = '#10B981';
      badge.style.color = '#042F2E';
    }
  }

  function applyRolePreview(roleKey) {
    LIVE_STATE.previewRole = ROLE_CONFIG[roleKey] ? roleKey : 'ADMIN';
    const cfg = ROLE_CONFIG[LIVE_STATE.previewRole];
    const allSidebarIds = ['sb-live2027', 'sb-sgia', 'sb-parent-control', 'sb-ppr', 'sb-parent-reqs', 'sb-parent-mejora'];
    allSidebarIds.forEach(id => {
      const el = document.getElementById(id);
      if (el) el.style.display = cfg.sidebarIds.includes(id) ? '' : 'none';
    });
    if (!cfg.tabs.includes(LIVE_STATE.subtab)) {
      LIVE_STATE.subtab = cfg.defaultSubtab || 'ejecutivo';
    }
    renderLive2027();
  }

  function openExternalView(v) { if (typeof window.setView === 'function') window.setView(v); }
  function openExternalPpr(f, b) { if (typeof window.selectPPRFilter === 'function') window.selectPPRFilter(f, b); }
  function openExternalFssc(m, b) { if (typeof window.selectFSSCModule === 'function') window.selectFSSCModule(m, b); }

  function computeMetrics() {
    const cps = LIVE_STATE.rows.filter(r => r.codigo_registro === 'RC.PD.01');
    const pendCount = cps.filter(r => !isApproved(r)).length;
    const apprCount = cps.filter(r => isApproved(r)).length;
    const driveSynced = cps.filter(r => r.estado_drive === 'SINCRONIZADO').length;
    const signed1 = cps.filter(r => Boolean(r.datos_payload && r.datos_payload.firma_control)).length;
    const cumpleCount = cps.filter(r => r.cumple_norma !== false).length;

    let totSacos = 0, totBruto = 0, totDesc = 0, totNeto = 0, totCajas = 0, dep1 = 0, dep2 = 0;
    const provMap = new Map();
    cps.forEach(r => {
      const dp = r.datos_payload || {};
      const m = dp.resumen || {};
      const sc = Number(m.totalSacos) || 0;
      const br = Number(r.kilos_entrada ?? m.pesoBruto) || 0;
      const ds = Number(r.merma_kg ?? m.totalDesc) || 0;
      const nt = Number(r.kilos_salida ?? m.pesoNeto) || 0;
      const cj = Number(m.totalCajas ?? r.total_cajas) || 0;
      totSacos += sc; totBruto += br; totDesc += ds; totNeto += nt; totCajas += cj;
      if (String(dp.no_deposito) === '1') dep1 += nt;
      if (String(dp.no_deposito) === '2') dep2 += nt;

      const pName = (dp.proveedor || `CP ${dp.cp_numero || r.planilla}`).trim();
      if (!provMap.has(pName)) provMap.set(pName, { prov: pName, cps: 0, sacos: 0, bruto: 0, desc: 0, neto: 0, cajas: 0 });
      const pg = provMap.get(pName);
      pg.cps++; pg.sacos += sc; pg.bruto += br; pg.desc += ds; pg.neto += nt; pg.cajas += cj;
    });

    const mermaPct = totBruto > 0 ? (totDesc / totBruto) * 100 : 0;
    const approvalPct = cps.length > 0 ? Math.round((apprCount / cps.length) * 100) : 0;
    const drivePct = cps.length > 0 ? Math.round((driveSynced / cps.length) * 100) : 0;
    const cumplePct = cps.length > 0 ? Math.round((cumpleCount / cps.length) * 100) : 100;

    return {
      cps, pendCount, apprCount, driveSynced, signed1, cumpleCount,
      totSacos, totBruto, totDesc, totNeto, totCajas, dep1, dep2,
      mermaPct, approvalPct, drivePct, cumplePct,
      proveedores: Array.from(provMap.values()),
      catProd: LIVE_STATE.catalogo.filter(c => c.modulo === 'PRODUCCION'),
      catCal: LIVE_STATE.catalogo.filter(c => c.modulo === 'CALIDAD'),
      catPpr: LIVE_STATE.catalogo.filter(c => c.modulo === 'PPR'),
    };
  }

  function renderRoleKpis(roleKey, M) {
    if (roleKey === 'GERENTE_GENERAL') {
      const pd10Kg = LIVE_STATE.rows.filter(r => r.codigo_registro === 'RC.PD.10').reduce((a, r) => a + (Number(r.kilos_salida) || 0), 0);
      const pd10Cj = LIVE_STATE.rows.filter(r => r.codigo_registro === 'RC.PD.10').reduce((a, r) => a + (Number(r.total_cajas) || 0), 0);
      const pd13Cj = LIVE_STATE.rows.filter(r => r.codigo_registro === 'RC.PD.13').reduce((a, r) => a + (Number(r.total_cajas) || 0), 0);
      const rendPct = M.totNeto > 0 && pd10Kg > 0 ? (pd10Kg / M.totNeto) * 100 : 0;
      return `
        <div class="lv-stat-grid">
          <div class="lv-stat" style="--stat-accent:#059669;">
            <div class="lv-stat-lbl">Castaña Recibida (RC.PD.01)</div>
            <div class="lv-stat-val">${fmtNum(M.totNeto, 1)} kg</div>
            <div class="lv-stat-foot"><b>${M.totSacos}</b> sacos · ${M.cps.length} CPs · ${fmtNum(M.totCajas, 0)} cj cáscara</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#0A2463;">
            <div class="lv-stat-lbl">Producto Embalado (RC.PD.10)</div>
            <div class="lv-stat-val">${fmtNum(pd10Kg, 0)} kg</div>
            <div class="lv-stat-foot"><b>${fmtNum(pd10Cj, 0)} cajas</b> de 20 kg terminadas</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#b08a3e;">
            <div class="lv-stat-lbl">Rendimiento Cáscara ➔ Almendra</div>
            <div class="lv-stat-val">${rendPct > 0 ? fmtNum(rendPct, 2) + '%' : '—'}</div>
            <div class="lv-stat-foot">Relación real PD.10 / PD.01 en planta</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#1D4ED8;">
            <div class="lv-stat-lbl">Despachos Exportación (RC.PD.13)</div>
            <div class="lv-stat-val">${fmtNum(pd13Cj, 0)} cj</div>
            <div class="lv-stat-foot">${fmtNum(pd13Cj * 20, 0)} kg despachados</div>
          </div>
        </div>`;
    }
    if (roleKey === 'GERENTE_ADM') {
      return `
        <div class="lv-stat-grid">
          <div class="lv-stat" style="--stat-accent:${M.pendCount > 0 ? '#D97706' : '#059669'};">
            <div class="lv-stat-lbl">Seguimiento Producción (Firma 2)</div>
            <div class="lv-stat-val">${M.pendCount} pend.</div>
            <div class="lv-stat-foot">${M.apprCount} aprobados · Responsable de Seguimiento PD</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#059669;">
            <div class="lv-stat-lbl">Peso Neto Recibido (RC.PD.01/02)</div>
            <div class="lv-stat-val">${fmtNum(M.totNeto, 1)} kg</div>
            <div class="lv-stat-foot"><b>${M.totSacos} sacos</b> · ${fmtNum(M.totCajas, 1)} cajas</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#1D4ED8;">
            <div class="lv-stat-lbl">Cobertura Integral SGIA 2027</div>
            <div class="lv-stat-val">${LIVE_STATE.catalogo.length} reg.</div>
            <div class="lv-stat-foot">${M.catProd.length} Prod. · ${M.catCal.length} Calidad · ${M.catPpr.length} PPR</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#b08a3e;">
            <div class="lv-stat-lbl">Respaldo Espejo Google Drive</div>
            <div class="lv-stat-val">${M.drivePct}%</div>
            <div class="lv-stat-foot">${M.driveSynced}/${M.cps.length} planillas sincronizadas</div>
          </div>
        </div>`;
    }
    if (roleKey === 'JEFE_CALIDAD') {
      return `
        <div class="lv-stat-grid">
          <div class="lv-stat" style="--stat-accent:#059669;">
            <div class="lv-stat-lbl">Conformidad Sanitaria Recepción</div>
            <div class="lv-stat-val">${M.cumplePct}%</div>
            <div class="lv-stat-foot">${M.cumpleCount}/${M.cps.length} CPs cumplen inspección transporte</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#047857;">
            <div class="lv-stat-lbl">Registros Calidad RC.CC 2027</div>
            <div class="lv-stat-val">${M.catCal.length} reg.</div>
            <div class="lv-stat-foot">Seguimiento de tendencias e inocuidad</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#1D4ED8;">
            <div class="lv-stat-lbl">PPRs ISO 22002:2025</div>
            <div class="lv-stat-val">11 cláus.</div>
            <div class="lv-stat-foot">${M.catPpr.length} registros PPR catalogados en 2027</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#b08a3e;">
            <div class="lv-stat-lbl">Descuento Impurezas / Corte</div>
            <div class="lv-stat-val">${fmtNum(M.mermaPct, 2)}%</div>
            <div class="lv-stat-foot">${fmtNum(M.totDesc, 1)} kg sobre peso bruto</div>
          </div>
        </div>`;
    }
    if (roleKey === 'RRHH') {
      const activos = LIVE_STATE.personal.filter(p => p.activo).length;
      return `
        <div class="lv-stat-grid">
          <div class="lv-stat" style="--stat-accent:#7C3AED;">
            <div class="lv-stat-lbl">Personal Habilitado en SGIA Digital</div>
            <div class="lv-stat-val">${activos} activos</div>
            <div class="lv-stat-foot">Matriz de roles verificada en Supabase</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#059669;">
            <div class="lv-stat-lbl">Evidencia Conductual (Firma 1 Planta)</div>
            <div class="lv-stat-val">${M.signed1}/${M.cps.length}</div>
            <div class="lv-stat-foot">Registros firmados digitalmente en origen (FSSC v7 2.5.8)</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#0A2463;">
            <div class="lv-stat-lbl">Pilar Higiene & Salud (ISO 22002-100)</div>
            <div class="lv-stat-val">§14</div>
            <div class="lv-stat-foot">EPP, lavado de manos y carnets sanitarios</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#b08a3e;">
            <div class="lv-stat-lbl">Competencia Operativa (§7.2)</div>
            <div class="lv-stat-val">4 ejes</div>
            <div class="lv-stat-foot">Higiene · BPM/HACCP · Salud · Cultura v7</div>
          </div>
        </div>`;
    }
    if (roleKey === 'ASESOR') {
      return `
        <div class="lv-stat-grid">
          <div class="lv-stat" style="--stat-accent:#b08a3e;">
            <div class="lv-stat-lbl">Trazabilidad & Firma en Origen (v7)</div>
            <div class="lv-stat-val">${M.cps.length ? Math.round((M.signed1 / M.cps.length) * 100) : 100}%</div>
            <div class="lv-stat-foot">${M.signed1}/${M.cps.length} registros con Firma 1 verificable</div>
          </div>
          <div class="lv-stat" style="--stat-accent:${M.pendCount > 0 ? '#D97706' : '#059669'};">
            <div class="lv-stat-lbl">Cierre de Verificación (Firma 2)</div>
            <div class="lv-stat-val">${M.apprCount}/${M.cps.length}</div>
            <div class="lv-stat-foot">${M.pendCount} pendientes de firma de Seguimiento</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#1D4ED8;">
            <div class="lv-stat-lbl">Sincronización Espejo (Supabase ↔ Drive)</div>
            <div class="lv-stat-val">${M.drivePct}%</div>
            <div class="lv-stat-foot">Integridad documental para auditoría no anunciada</div>
          </div>
          <div class="lv-stat" style="--stat-accent:#059669;">
            <div class="lv-stat-lbl">Arquitectura ISO 22002:2025</div>
            <div class="lv-stat-val">11 PPRs</div>
            <div class="lv-stat-foot">Mapeados de ISO/TS 22002-1 a serie 2025</div>
          </div>
        </div>`;
    }
    // ADMIN (default)
    return `
      <div class="lv-stat-grid">
        <div class="lv-stat" style="--stat-accent:#0A2463;">
          <div class="lv-stat-lbl">Recepción en Vivo 2027 (RC.PD.01)</div>
          <div class="lv-stat-val">${M.cps.length} CPs</div>
          <div class="lv-stat-foot">${M.totSacos} sacos · <b>${fmtNum(M.totNeto, 1)} kg netos</b></div>
        </div>
        <div class="lv-stat" style="--stat-accent:#059669;">
          <div class="lv-stat-lbl">Cajas Equivalentes & Merma</div>
          <div class="lv-stat-val">${fmtNum(M.totCajas, 1)} cj</div>
          <div class="lv-stat-foot">Descuento real: ${fmtNum(M.totDesc, 1)} kg (${fmtNum(M.mermaPct, 2)}%)</div>
        </div>
        <div class="lv-stat" style="--stat-accent:${M.pendCount > 0 ? '#D97706' : '#059669'};">
          <div class="lv-stat-lbl">Gobernanza Digital FSSC v7</div>
          <div class="lv-stat-val">${M.apprCount}/${M.cps.length} ok</div>
          <div class="lv-stat-foot"><b>${M.pendCount} pend. Firma 2</b> · Drive ${M.drivePct}%</div>
        </div>
        <div class="lv-stat" style="--stat-accent:#b08a3e;">
          <div class="lv-stat-lbl">Catálogo Maestro 2027 (Supabase)</div>
          <div class="lv-stat-val">${LIVE_STATE.catalogo.length} reg.</div>
          <div class="lv-stat-foot">${M.catProd.length} Prod. · ${M.catCal.length} Calidad · ${M.catPpr.length} PPR</div>
        </div>
      </div>`;
  }

  function renderEjecutivoRoleTab(roleKey, roleCfg, M) {
    // Bloque superior común con gráficos reales Chart.js + bitácora / foco según rol
    const auditItems = M.cps.slice(0, 6).map(r => {
      const dp = r.datos_payload || {};
      const ok = isApproved(r);
      return `
        <div class="lv-audit-row">
          <div>
            <strong style="font-family:var(--mono); color:var(--ink);">CP ${esc(dp.cp_numero || r.planilla)}</strong>
            <span style="color:var(--ink3);"> · ${fmtDateLatam(dp.fecha_recepcion || r.fecha_registro)} · ${esc(dp.proveedor || 'Proveedor por definir')}</span>
            <div style="font-size:11.5px; color:var(--ink3);">
              Control: <b>${esc(dp.responsable_control || r.responsable_control || '—')}</b> ·
              Seguimiento: <b>${esc(dp.responsable_seguimiento || 'Pendiente')}</b>
            </div>
          </div>
          <div style="display:flex; align-items:center; gap:6px;">
            <span class="lv-chip ${ok ? 'ok' : 'warn'}">${ok ? '✅ Doble Firma' : '⏳ Firma 2'}</span>
            <button type="button" class="lv-btn lv-btn-outline" style="padding:5px 9px; font-size:11.5px;" onclick="window.INGAMA_LIVE.openPreview('${r.id}')">📊</button>
            ${roleCfg.canApprove && !ok ? `<button type="button" class="lv-btn lv-btn-primary" style="padding:5px 9px; font-size:11.5px;" onclick="window.INGAMA_LIVE.openSignModal('${r.id}')">✍️ Firmar</button>` : ''}
          </div>
        </div>`;
    }).join('') || '<div style="padding:18px; color:var(--ink3); text-align:center;">Sin registros 2027 aún.</div>';

    let roleSpecificBottom = '';

    if (roleKey === 'GERENTE_GENERAL') {
      roleSpecificBottom = renderTrazabilidadTab();
    } else if (roleKey === 'RRHH') {
      roleSpecificBottom = renderRrhhTab(M.catPpr);
    } else if (roleKey === 'GERENTE_ADM') {
      roleSpecificBottom = renderAprobacionesTab(M.cps, roleCfg) + renderTrazabilidadTab();
    } else if (roleKey === 'JEFE_CALIDAD') {
      const checksSummary = M.cps.map(r => {
        const dp = r.datos_payload || {};
        const c = dp.condiciones_transporte || {};
        return `
          <tr>
            <td class="lv-num"><b>${esc(dp.cp_numero || r.planilla)}</b></td>
            <td>${fmtDateLatam(dp.fecha_recepcion || r.fecha_registro)}</td>
            <td>${esc(dp.proveedor || '—')}</td>
            <td>${c.fisicos !== false ? '✅ Conforme' : '❌ Desvío'}</td>
            <td>${c.quimicos !== false ? '✅ Conforme' : '❌ Desvío'}</td>
            <td>${c.biologicos !== false ? '✅ Conforme' : '❌ Desvío'}</td>
            <td>${c.estado_transporte !== false ? '✅ Conforme' : '❌ Desvío'}</td>
            <td>${c.cumple_mp !== false ? '<span class="lv-chip ok">APROBADA</span>' : '<span class="lv-chip warn">OBSERVADA</span>'}</td>
          </tr>`;
      }).join('');
      roleSpecificBottom = `
        <div class="lv-panel">
          <div class="lv-panel-hdr">
            <div>
              <div class="lv-panel-title">🔬 Seguimiento de Calidad — Tendencias, HACCP e Inspección Sanitaria</div>
              <div class="lv-panel-sub">Acceso directo a Tendencias RC.CC, Plan HACCP y control sanitario en recepción</div>
            </div>
            <div style="display:flex; gap:8px; flex-wrap:wrap;">
              <button type="button" class="lv-btn lv-btn-primary" onclick="window.INGAMA_LIVE.goView('tendencias')">📈 Tendencias de Inocuidad</button>
              <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.goView('haccp')">🛡️ Plan HACCP</button>
              <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.goView('ncs')">⚠️ No Conformes</button>
            </div>
          </div>
          <div class="lv-table-wrap">
            <table class="lv-table">
              <thead>
                <tr><th>CP-</th><th>Fecha</th><th>Proveedor</th><th>Peligros Físicos</th><th>Peligros Químicos</th><th>Peligros Biológicos</th><th>Estado Transporte</th><th>Dictamen MP</th></tr>
              </thead>
              <tbody>${checksSummary || '<tr><td colspan="8" style="text-align:center; padding:16px;">Sin recepciones registradas</td></tr>'}</tbody>
            </table>
          </div>
        </div>`;
    } else {
      // ADMIN, GERENTE_GENERAL, ASESOR -> Matriz de Transición FSSC 22000 v7 (Mayo 2026)
      roleSpecificBottom = `
        <div class="lv-panel">
          <div class="lv-panel-hdr">
            <div>
              <div class="lv-panel-title">🏛️ Hoja de Ruta Normativa — Esquema FSSC 22000 Versión 7 (GFSI v2024)</div>
              <div class="lv-panel-sub">Publicado en Mayo 2026 · Ventana oficial de transición: 1 Mayo 2027 – 30 Abril 2028</div>
            </div>
            <span class="lv-chip gold">FSSC 22000 v7 READY</span>
          </div>
          <div class="lv-grid-4">
            <div class="lv-box clickable" onclick="window.INGAMA_LIVE.setSubtab('mapa')">
              <div class="lv-box-code">1 · SERIE ISO 22002:2025</div>
              <div class="lv-box-title">Nueva Arquitectura PPR</div>
              <div class="lv-box-desc">Migración de ISO/TS 22002-1 hacia la base transversal <b>ISO 22002-100:2025</b> + módulo sectorial <b>ISO 22002-1:2025</b> (${M.catPpr.length} registros catalogados).</div>
            </div>
            <div class="lv-box clickable" onclick="window.INGAMA_LIVE.setSubtab('aprobaciones')">
              <div class="lv-box-code">2 · GOBERNANZA DIGITAL v7</div>
              <div class="lv-box-title">Integridad de Datos & Doble Firma</div>
              <div class="lv-box-desc">Trazabilidad electrónica inalterable en Supabase + respaldo espejo en Google Drive con Firma 1 (Planta) y Firma 2 (Seguimiento).</div>
            </div>
            <div class="lv-box clickable" onclick="window.INGAMA_LIVE.setSubtab('rrhh')">
              <div class="lv-box-code">3 · REQUISITO 2.5.8 (v7)</div>
              <div class="lv-box-title">Cultura Basada en Evidencia</div>
              <div class="lv-box-desc">Compromiso diario verificable del personal operativo, matriz de competencias §7.2, higiene ISO 22002-100 §14 y formación continua.</div>
            </div>
            <div class="lv-box clickable" onclick="window.INGAMA_LIVE.setSubtab('trazabilidad')">
              <div class="lv-box-code">4 · REQUISITO 2.5.16 (ODS)</div>
              <div class="lv-box-title">Mermas (FLW) y Empaque</div>
              <div class="lv-box-desc">Medición real de descuentos y mermas en línea (${fmtNum(M.mermaPct, 2)}% actual en recepción) y control de integridad de empaque.</div>
            </div>
          </div>
        </div>`;
    }

    return `
      <div class="lv-split">
        <div class="lv-panel" style="margin-bottom:0;">
          <div class="lv-panel-hdr">
            <div>
              <div class="lv-panel-title">📊 Volumen Neto vs Descuento Técnico por CP / Proveedor (En Vivo)</div>
              <div class="lv-panel-sub">Datos reales extraídos directamente de Supabase (RC.PD.01 · Cero simulaciones)</div>
            </div>
            <span class="lv-chip ok">Chart.js Live</span>
          </div>
          <div class="lv-chart-box"><canvas id="lvChartVolumen"></canvas></div>
        </div>

        <div class="lv-panel" style="margin-bottom:0;">
          <div class="lv-panel-hdr">
            <div>
              <div class="lv-panel-title">🛡️ Bitácora de Gobernanza Digital & Firma 2</div>
              <div class="lv-panel-sub">Evidencia objetiva en tiempo real para auditoría FSSC 22000 v7</div>
            </div>
            ${roleCfg.tabs.includes('aprobaciones') ? `<button type="button" class="lv-btn lv-btn-outline" style="padding:5px 10px; font-size:11.5px;" onclick="window.INGAMA_LIVE.setSubtab('aprobaciones')">Ver todos</button>` : ''}
          </div>
          <div>${auditItems}</div>
        </div>
      </div>
      ${roleSpecificBottom}
    `;
  }

  function mountExecutiveCharts(M) {
    destroyCharts();
    if (typeof window.Chart !== 'function') return;
    const canvas = document.getElementById('lvChartVolumen');
    if (!canvas) return;

    const sorted = [...M.cps].reverse();
    const labels = sorted.map(r => {
      const dp = r.datos_payload || {};
      const cp = dp.cp_numero || r.planilla;
      const pr = dp.proveedor ? ` (${dp.proveedor.split(' ')[0]})` : '';
      return `CP ${cp}${pr}`;
    });
    const netos = sorted.map(r => Number(r.kilos_salida ?? (r.datos_payload && r.datos_payload.resumen && r.datos_payload.resumen.pesoNeto)) || 0);
    const mermas = sorted.map(r => Number(r.merma_kg ?? (r.datos_payload && r.datos_payload.resumen && r.datos_payload.resumen.totalDesc)) || 0);

    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const tickColor = isDark ? '#9CA3AF' : '#4B5563';
    const gridColor = isDark ? 'rgba(255,255,255,0.07)' : 'rgba(15,23,42,0.07)';

    LIVE_STATE.charts.volumen = new window.Chart(canvas.getContext('2d'), {
      type: 'bar',
      data: {
        labels: labels.length ? labels : ['Sin CPs'],
        datasets: [
          {
            label: 'Peso Neto Validado (kg)',
            data: labels.length ? netos : [0],
            backgroundColor: '#059669',
            borderRadius: 7,
            maxBarThickness: 48,
          },
          {
            label: 'Descuento Técnico / Merma (kg)',
            data: labels.length ? mermas : [0],
            backgroundColor: '#D97706',
            borderRadius: 7,
            maxBarThickness: 48,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top', labels: { color: tickColor, font: { weight: '600', size: 11 } } },
        },
        scales: {
          x: { ticks: { color: tickColor, font: { size: 11, weight: '600' } }, grid: { display: false } },
          y: { ticks: { color: tickColor, font: { size: 11 } }, grid: { color: gridColor }, beginAtZero: true },
        },
      },
    });
  }

  function renderLive2027() {
    const container = document.getElementById('view-live2027');
    if (!container) return;
    injectStyles();
    ensureModals();
    destroyCharts();

    const M = computeMetrics();
    const roleCfg = ROLE_CONFIG[LIVE_STATE.previewRole] || ROLE_CONFIG.ADMIN;

    const roleButtons = Object.keys(ROLE_CONFIG).map(k =>
      `<button type="button" class="lv-role-tab ${LIVE_STATE.previewRole === k ? 'active' : ''}" onclick="window.INGAMA_LIVE.setRole('${k}')">${ROLE_CONFIG[k].label}</button>`
    ).join('');

    const allTabsMeta = [
      { id: 'ejecutivo', label: `🎯 Panel ${roleCfg.label.replace(/^[^\s]+\s/, '')}` },
      { id: 'operacional', label: `⚙️ Control Operacional${M.pendCount > 0 && roleCfg.canApprove ? ` (${M.pendCount} Firma 2)` : ''}` },
      { id: 'trazabilidad', label: '🔎 Trazabilidad de Lote (RC.TR)' },
      { id: 'mapa', label: '🛡️ Prerrequisitos (PPRs v7)' },
      { id: 'rrhh', label: '👥 RRHH & Cultura v7' },
    ];
    const tabsHtml = allTabsMeta
      .filter(t => roleCfg.tabs.includes(t.id))
      .map(t => `<button type="button" class="lv-nav-btn ${LIVE_STATE.subtab === t.id ? 'active' : ''}" onclick="window.INGAMA_LIVE.setSubtab('${t.id}')">${t.label}</button>`)
      .join('');

    let bodyHtml = '';
    if (LIVE_STATE.subtab === 'ejecutivo') bodyHtml = renderEjecutivoRoleTab(LIVE_STATE.previewRole, roleCfg, M);
    else if (LIVE_STATE.subtab === 'operacional') bodyHtml = renderOperacionalTab(M, roleCfg);
    else if (LIVE_STATE.subtab === 'trazabilidad') bodyHtml = renderTrazabilidadTab(M);
    else if (LIVE_STATE.subtab === 'rrhh') bodyHtml = renderRrhhTab(M.catPpr);
    else if (LIVE_STATE.subtab === 'mapa') bodyHtml = renderMapaFsscTab(M, roleCfg);

    container.innerHTML = `
      <div class="lv-wrap">
        <div class="lv-top-bar">
          <div>
            <div class="lv-eyebrow"><span class="lv-pulse"></span> ${esc(roleCfg.eyebrow)}</div>
            <h1 class="lv-h1">${esc(roleCfg.headline)}</h1>
            <div class="lv-norm-sub">
              <span class="lv-chip gold">${esc(roleCfg.normRef)}</span>
              <span>· Conexión directa Supabase 2027 (cero scrapers) · Sync: ${fmtTimeNow(LIVE_STATE.lastSyncAt)}</span>
            </div>
          </div>
          <div style="display:flex; gap:8px; align-items:center;">
            <button type="button" class="lv-btn lv-btn-primary" onclick="window.INGAMA_LIVE.reload(false)">🔄 Sincronizar en Vivo</button>
          </div>
        </div>

        <div class="lv-role-shell">
          <div class="lv-role-tabs">
            <span style="font-size:11.5px; font-weight:800; color:var(--ink3); text-transform:uppercase; letter-spacing:.06em; margin-right:6px;">Perfil Activo:</span>
            ${roleButtons}
          </div>
          <div class="lv-role-context">
            <span>${esc(roleCfg.desc)}</span>
            <span class="lv-chip ${roleCfg.canApprove ? 'ok' : 'blue'}">${roleCfg.canApprove ? '✍️ Habilitado para Firma 2' : '👁️ Perfil de Consulta / Seguimiento'}</span>
          </div>
        </div>

        ${renderRoleKpis(LIVE_STATE.previewRole, M)}

        <div class="lv-nav">${tabsHtml}</div>

        ${bodyHtml}
      </div>
    `;

    if (LIVE_STATE.subtab === 'ejecutivo') {
      setTimeout(() => mountExecutiveCharts(M), 40);
    }
  }

  function renderMapaFsscTab(M, roleCfg) {
    const show = (p) => roleCfg.pillars.includes(p);

    const pprHtml = show('ppr') ? `
      <div class="lv-panel">
        <div class="lv-panel-hdr">
          <div>
            <div class="lv-panel-title">🏗️ Matriz de Equivalencia PPR — ISO/TS 22002-1 (v6) ➔ ISO 22002-100 & 22002-1:2025 (FSSC v7)</div>
            <div class="lv-panel-sub">Las 11 subcarpetas normativas 2027 ya están estructuradas en Google Drive y catalogadas en Supabase</div>
          </div>
          <span class="lv-chip blue">ISO 22002:2025</span>
        </div>
        <div class="lv-grid-4">
          ${PPR_CLAUSES_V7.map(p => {
            const linked = M.catPpr.filter(c => String(c.subcarpeta_drive || '').toLowerCase().includes(p.key.toLowerCase()));
            return `
              <div class="lv-box clickable" onclick="window.INGAMA_LIVE.goPpr('${p.filter}','${p.btn}')">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                  <span class="lv-box-code">${p.icon} ${esc(p.v7)}</span>
                  <span class="lv-chip ${linked.length ? 'ok' : ''}">${linked.length ? `${linked.length} reg.` : `v6 ${p.v6}`}</span>
                </div>
                <div class="lv-box-title">${esc(p.title)}</div>
                <div class="lv-box-desc">Responsable: <b>${esc(p.owner)}</b></div>
              </div>`;
          }).join('')}
        </div>
      </div>` : '';

    const calHtml = (show('calidad') && M.catCal.length) ? `
      <div class="lv-panel">
        <div class="lv-panel-hdr">
          <div>
            <div class="lv-panel-title">🔬 Registros Operativos de Calidad 2027 (${M.catCal.length} RC.CC en Supabase)</div>
            <div class="lv-panel-sub">Conectados a la carpeta Datos Calidad 2027 · Listos para captura digital sin papel</div>
          </div>
          <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.goView('tendencias')">📈 Ver Tendencias Históricas</button>
        </div>
        <div class="lv-grid-4">
          ${M.catCal.map(c => {
            const count = LIVE_STATE.rows.filter(r => r.codigo_registro === c.codigo_registro).length;
            return `
              <div class="lv-box clickable" onclick="window.INGAMA_LIVE.goView('tendencias')">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                  <span class="lv-box-code">${esc(c.codigo_registro)}</span>
                  <span class="lv-chip ${count > 0 ? 'ok' : ''}">${count > 0 ? `${count} en vivo` : 'Catalogado'}</span>
                </div>
                <div class="lv-box-title">${esc(c.nombre)}</div>
              </div>`;
          }).join('')}
        </div>
      </div>` : '';

    const reqsHtml = show('fssc') ? `
      <div class="lv-panel">
        <div class="lv-panel-hdr">
          <div>
            <div class="lv-panel-title">🛡️ Requisitos Adicionales FSSC 22000 v7 (2.5.1 – 2.5.18) y Mejora Continua</div>
            <div class="lv-panel-sub">Acceso directo a los módulos normativos complementarios del SGIA INGAMA</div>
          </div>
        </div>
        <div class="lv-grid-3">
          <div class="lv-box clickable" onclick="window.INGAMA_LIVE.goFssc('defensa_fraude','sb-reqs-defensa')">
            <div class="lv-box-code">FSSC 2.5.3 & 2.5.4</div>
            <div class="lv-box-title">🔒 Protección de Planta y Autenticidad</div>
            <div class="lv-box-desc">Evaluación de amenazas operativas, mitigación de vulnerabilidades en materias primas y cadena de custodia.</div>
          </div>
          <div class="lv-box clickable" onclick="window.INGAMA_LIVE.goFssc('auditorias','sb-mejora-auditorias')">
            <div class="lv-box-code">ISO 22000 §9.2 & §10.1</div>
            <div class="lv-box-title">📋 Auditorías Internas y Gestión CAPA</div>
            <div class="lv-box-desc">Programa anual de auditorías por proceso, seguimiento de hallazgos y verificación de eficacia de acciones correctivas.</div>
          </div>
          <div class="lv-box clickable" onclick="window.INGAMA_LIVE.goFssc('desempeno','sb-mejora-desempeno')">
            <div class="lv-box-code">ISO 22000 §9.3 · FSSC 2.5.16</div>
            <div class="lv-box-title">📊 Revisión por la Dirección y Sostenibilidad</div>
            <div class="lv-box-desc">Entradas y salidas ejecutivas de desempeño SGIA, metas de reducción de mermas (ODS) y asignación de recursos.</div>
          </div>
        </div>
      </div>` : '';

    return pprHtml + calHtml + reqsHtml;
  }

  function renderRrhhTab(catPpr) {
    const staffRows = LIVE_STATE.personal.map(p => {
      const regs = Array.isArray(p.registros_permitidos) ? p.registros_permitidos : [];
      const regBadge = regs.includes('*') ? 'Todos los registros (*)' : `${regs.length} registros (${regs.join(', ')})`;
      return `
        <tr>
          <td><b>${esc(p.nombre)}</b></td>
          <td>${esc(p.area || '—')}</td>
          <td><span class="lv-chip blue">${esc(p.rol)}</span></td>
          <td>${esc(regBadge)}</td>
          <td>${p.puede_ver_dashboard ? '✅ Dashboard + Planta' : '📱 App Planta'}</td>
          <td>${p.activo ? '<span class="lv-chip ok">ACTIVO</span>' : '<span class="lv-chip warn">INACTIVO</span>'}</td>
        </tr>`;
    }).join('');

    const rrhhModules = [
      {
        code: 'ISO 22002-100:2025 §14 (ex 8.2.4 j)',
        title: '🧤 Higiene Diaria, Salud e Indumentaria (EPP)',
        desc: 'Verificación de ingreso a salas de proceso: lavado y sanitización de manos, uso correcto de cofia, barbijo, botas, ausencia de objetos personales y aptitud médica.',
        btn: 'Abrir PPR Higiene Personal',
        js: "window.INGAMA_LIVE.goPpr('ppr09','sb-ppr09')",
      },
      {
        code: 'FSSC 22000 v7 · Requisito 2.5.8',
        title: '✨ Cultura de Inocuidad y Calidad (Evidencia Conductual)',
        desc: 'En v7 se exige evidencia conductual cotidiana en todos los niveles: reportes preventivos, comunicación abierta, liderazgo en piso y medición anual de cultura.',
        btn: 'Abrir Plan de Cultura SGIA',
        js: "window.INGAMA_LIVE.goView('cultura')",
      },
      {
        code: 'ISO 22000:2018 §7.2 · Competencia',
        title: '🎓 Matriz de Competencias y Capacitación BPM / HACCP',
        desc: 'Inducción obligatoria de personal de zafra, formación específica para operadores de PCC/PPRO (autoclave, secado, recepción) y evaluación objetiva de eficacia.',
        btn: 'Ver Cláusula §7.2 ISO 22000',
        js: "window.INGAMA_LIVE.goView('clausulas')",
      },
      {
        code: 'Requisitos Legales & ISO 22002-100 §14.2',
        title: '🩺 Control de Carnets Sanitarios y Exámenes Médicos',
        desc: 'Seguimiento digital de fechas de emisión y vencimiento de carnets sanitarios del personal de planta con alertas tempranas de renovación.',
        btn: 'Ver Requisitos Normativos',
        js: "window.INGAMA_LIVE.goView('reqs')",
      },
    ];

    return `
      <div class="lv-panel">
        <div class="lv-panel-hdr">
          <div>
            <div class="lv-panel-title">👥 Matriz en Vivo de Personal Habilitado y Competencia Digital (Supabase)</div>
            <div class="lv-panel-sub">Control de accesos y asignación formal de registros operativos bajo ISO 22000 §7.2 y Gobernanza Digital FSSC v7</div>
          </div>
          <span class="lv-chip ok">${LIVE_STATE.personal.length} usuarios registrados</span>
        </div>
        <div class="lv-table-wrap">
          <table class="lv-table">
            <thead>
              <tr><th>Nombre Completo</th><th>Área</th><th>Rol SGIA</th><th>Alcance / Registros Asignados</th><th>Canal Autorizado</th><th>Estado</th></tr>
            </thead>
            <tbody>
              ${staffRows || '<tr><td colspan="6" style="text-align:center; padding:16px;">Cargando personal autorizado...</td></tr>'}
            </tbody>
          </table>
        </div>
      </div>

      <div class="lv-panel">
        <div class="lv-panel-hdr">
          <div>
            <div class="lv-panel-title">🎓 Pilares Operativos de Recursos Humanos — FSSC 22000 v7</div>
            <div class="lv-panel-sub">Estructura lista para conectar registros digitales diarios de RRHH en Supabase 2027</div>
          </div>
        </div>
        <div class="lv-grid-4">
          ${rrhhModules.map(m => `
            <div class="lv-box">
              <div class="lv-box-code">${esc(m.code)}</div>
              <div class="lv-box-title">${esc(m.title)}</div>
              <div class="lv-box-desc">${esc(m.desc)}</div>
              <div style="margin-top:auto; padding-top:8px;">
                <button type="button" class="lv-btn lv-btn-outline" style="width:100%; justify-content:center;" onclick="${m.js}">${esc(m.btn)} ➔</button>
              </div>
            </div>`).join('')}
        </div>
      </div>
    `;
  }

  function renderAprobacionesTab(cps, roleCfg) {
    const filtered = cps.filter(r => {
      if (LIVE_STATE.filterStatus === 'PENDIENTE') return !isApproved(r);
      if (LIVE_STATE.filterStatus === 'APROBADO') return isApproved(r);
      return true;
    });

    const filterBar = `
      <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:14px; align-items:center; justify-content:space-between;">
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <button type="button" class="lv-role-tab ${LIVE_STATE.filterStatus === 'PENDIENTE' ? 'active' : ''}" onclick="window.INGAMA_LIVE.setFilter('PENDIENTE')">⏳ Pendientes (${cps.filter(r => !isApproved(r)).length})</button>
          <button type="button" class="lv-role-tab ${LIVE_STATE.filterStatus === 'APROBADO' ? 'active' : ''}" onclick="window.INGAMA_LIVE.setFilter('APROBADO')">✅ Aprobados (${cps.filter(r => isApproved(r)).length})</button>
          <button type="button" class="lv-role-tab ${LIVE_STATE.filterStatus === 'TODOS' ? 'active' : ''}" onclick="window.INGAMA_LIVE.setFilter('TODOS')">📋 Todos (${cps.length})</button>
        </div>
        ${!roleCfg.canApprove ? '<span class="lv-chip warn">🔒 Vista de solo lectura para este perfil</span>' : ''}
      </div>`;

    if (!filtered.length) {
      return `<div class="lv-panel">${filterBar}<div style="padding:26px; text-align:center; color:var(--ink3);">No hay registros en este estado.</div></div>`;
    }

    const items = filtered.map(r => {
      const dp = r.datos_payload || {};
      const m = dp.resumen || {};
      const approved = isApproved(r);
      const sig1Html = dp.firma_control
        ? `<img src="${dp.firma_control}" alt="Firma 1" style="height:26px; max-width:92px; object-fit:contain; vertical-align:middle; background:#fff; border:1px solid #CBD5E1; border-radius:4px; padding:1px 4px;">`
        : '<span class="lv-chip">Sin firma 1</span>';
      const sig2Html = dp.firma_seguimiento
        ? `<img src="${dp.firma_seguimiento}" alt="Firma 2" style="height:26px; max-width:92px; object-fit:contain; vertical-align:middle; background:#fff; border:1px solid #86EFAC; border-radius:4px; padding:1px 4px;">`
        : '<span class="lv-chip warn">⏳ Pendiente Firma 2</span>';

      return `
        <div class="lv-cp-item">
          <div style="min-width:260px; flex:1;">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
              <strong style="font-size:15px; color:var(--ink); font-family:var(--mono);">CP ${esc(dp.cp_numero || r.planilla)}</strong>
              <span class="lv-chip blue">${fmtDateLatam(dp.fecha_recepcion || r.fecha_registro)}</span>
              <span class="lv-chip ${approved ? 'ok' : 'warn'}">${approved ? '✅ Aprobado (Doble Firma)' : '⏳ Pendiente Seguimiento'}</span>
              <span class="lv-chip ${r.estado_drive === 'SINCRONIZADO' ? 'ok' : 'warn'}">${r.estado_drive === 'SINCRONIZADO' ? '☁️ Drive OK' : '⏳ Drive'}</span>
            </div>
            <div style="font-size:13px; margin-top:6px; color:var(--ink);">
              <b>Proveedor:</b> ${esc(dp.proveedor || '—')} · <b>Lote Prov.:</b> ${esc(dp.lote_proveedor || 'Sin asignar')} · <b>Traz.:</b> ${esc(dp.lote_trazabilidad || '—')}
            </div>
            <div style="font-size:12.5px; margin-top:4px; color:var(--ink3); font-family:var(--mono);">
              Sacos: <b>${m.totalSacos ?? 0}</b> · Bruto: <b>${fmtNum(r.kilos_entrada ?? m.pesoBruto, 1)} kg</b> · Neto: <b>${fmtNum(r.kilos_salida ?? m.pesoNeto, 1)} kg</b> · Cajas: <b>${fmtNum(m.totalCajas ?? r.total_cajas, 1)}</b>
            </div>
            <div style="display:flex; align-items:center; gap:14px; flex-wrap:wrap; margin-top:8px; font-size:12px;">
              <span><b>Control:</b> ${esc(dp.responsable_control || r.responsable_control || '—')} ${sig1Html}</span>
              <span><b>Seguimiento:</b> ${esc(dp.responsable_seguimiento || r.responsable_seguimiento || 'Pendiente')} ${sig2Html}</span>
            </div>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.openPreview('${r.id}')">📊 Ver Planilla</button>
            ${roleCfg.canApprove ? `<button type="button" class="lv-btn ${approved ? 'lv-btn-outline' : 'lv-btn-primary'}" onclick="window.INGAMA_LIVE.openSignModal('${r.id}')">${approved ? '🔄 Re-firmar' : '✍️ Autorizar (Firma 2)'}</button>` : ''}
          </div>
        </div>`;
    }).join('');

    return `<div class="lv-panel">${filterBar}${items}</div>`;
  }

  function renderRecepcionTab(cps) {
    const q = (LIVE_STATE.searchQuery || '').trim().toLowerCase();
    const list = cps.filter(r => {
      if (!q) return true;
      const dp = r.datos_payload || {};
      return `${dp.cp_numero || r.planilla} ${dp.proveedor || ''} ${dp.lote_proveedor || ''} ${dp.lote_trazabilidad || ''} ${dp.municipio || ''} ${dp.cfo || ''}`.toLowerCase().includes(q);
    });

    const byProv = new Map();
    list.forEach(r => {
      const dp = r.datos_payload || {};
      const m = dp.resumen || {};
      const prov = (dp.proveedor || 'Sin proveedor asignado').trim() || 'Sin proveedor asignado';
      if (!byProv.has(prov)) byProv.set(prov, { prov, cps: 0, sacos: 0, neto: 0, cajas: 0 });
      const g = byProv.get(prov);
      g.cps++;
      g.sacos += Number(m.totalSacos) || 0;
      g.neto += Number(r.kilos_salida ?? m.pesoNeto) || 0;
      g.cajas += Number(m.totalCajas ?? r.total_cajas) || 0;
    });

    const provStrip = Array.from(byProv.values()).map(g => `
      <div class="lv-box clickable" onclick="window.INGAMA_LIVE.setSearch('${esc(g.prov === 'Sin proveedor asignado' ? '' : g.prov)}')">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span class="lv-box-title">🤝 ${esc(g.prov)}</span>
          <span class="lv-chip blue">${g.cps} CP${g.cps === 1 ? '' : 's'}</span>
        </div>
        <div class="lv-box-desc" style="font-family:var(--mono);">
          ${g.sacos} sacos · <b>${fmtNum(g.neto, 1)} kg</b> · ${fmtNum(g.cajas, 1)} cajas
        </div>
      </div>`).join('');

    let sSc = 0, sNt = 0, sCj = 0;
    const rowsHtml = list.map(r => {
      const dp = r.datos_payload || {};
      const m = dp.resumen || {};
      const sc = Number(m.totalSacos) || 0;
      const nt = Number(r.kilos_salida ?? m.pesoNeto) || 0;
      const pc = Number(m.pesoCaja) || 22.6;
      const cj = Number(m.totalCajas ?? r.total_cajas) || 0;
      sSc += sc; sNt += nt; sCj += cj;
      const cpClean = String(dp.cp_numero || r.planilla || '').trim().replace(/^P-/i, '');
      const guiaRaw = String(dp.guia_transporte || '').trim();
      const guiaClean = /^\d+$/.test(guiaRaw) ? String(parseInt(guiaRaw, 10)) : guiaRaw;
      return `
        <tr style="cursor:pointer;" onclick="window.INGAMA_LIVE.openPreview('${r.id}')" title="Clic para abrir planilla oficial RC.PD.01">
          <td>${fmtDateLatam(dp.fecha_recepcion || r.fecha_registro)}</td>
          <td class="lv-num">${esc(guiaClean)}</td>
          <td>${esc(dp.proveedor || '')}</td>
          <td><b>${esc(dp.lote_proveedor || '')}</b></td>
          <td>${esc(dp.lote_trazabilidad || '')}</td>
          <td>${esc(dp.municipio || '')}</td>
          <td class="lv-num"><b>${esc(cpClean)}</b></td>
          <td class="lv-num">${sc}</td>
          <td class="lv-num"><b>${fmtNum(nt, 2)}</b></td>
          <td class="lv-num">${fmtNum(pc, 2)}</td>
          <td class="lv-num"><b>${fmtNum(cj, 2)}</b></td>
          <td>${esc(dp.cfo || '')}</td>
          <td>${isApproved(r) ? '<span class="lv-chip ok">✅ Aprobado</span>' : '<span class="lv-chip warn">⏳ Pend.</span>'}</td>
        </tr>`;
    }).join('');

    return `
      ${provStrip ? `<div class="lv-panel"><div class="lv-panel-hdr"><div class="lv-panel-title">🤝 Consolidado por Proveedor 2027 (Clic para filtrar)</div>${q ? `<button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.setSearch('')">✕ Quitar filtro</button>` : ''}</div><div class="lv-grid-4">${provStrip}</div></div>` : ''}
      <div class="lv-panel">
        <div class="lv-panel-hdr">
          <div>
            <div class="lv-panel-title">📦 Libro Oficial de Recepción de Castaña en Cáscara (RC.PD.02)</div>
            <div class="lv-panel-sub">12 columnas reglamentarias sincronizadas en vivo desde RC.PD.01</div>
          </div>
          <input type="text" value="${esc(LIVE_STATE.searchQuery)}" oninput="window.INGAMA_LIVE.setSearch(this.value)" placeholder="🔍 Filtrar por proveedor, lote, CP o CFO..." style="padding:8px 12px; border:1.5px solid var(--border,#CBD5E1); border-radius:9px; font-size:12.5px; min-width:260px; background:var(--bg-elevated,#fff); color:var(--ink,#0F172A);">
        </div>
        <div class="lv-table-wrap">
          <table class="lv-table">
            <thead>
              <tr>
                <th>Fecha Recepción</th><th>Nº Guía</th><th>PROVEEDOR</th><th>LOTE Proveedor</th><th>LOTE TRAZABILIDAD</th>
                <th>Municipio</th><th>CP-</th><th class="lv-num">Nº SACOS</th><th class="lv-num">KILOS</th>
                <th class="lv-num">P/Cja</th><th class="lv-num">CAJAS</th><th>CFO</th><th>Firma 2</th>
              </tr>
            </thead>
            <tbody>
              ${rowsHtml || '<tr><td colspan="13" style="text-align:center; padding:18px; color:#64748B;">Sin registros para mostrar</td></tr>'}
              <tr class="lv-tot">
                <td colspan="7">TOTAL CONSOLIDADO (${list.length} CPs)</td>
                <td class="lv-num">${sSc}</td>
                <td class="lv-num">${fmtNum(sNt, 2)}</td>
                <td></td>
                <td class="lv-num">${fmtNum(sCj, 2)}</td>
                <td colspan="2"></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>`;
  }

  function renderOperacionalTab(M, roleCfg) {
    const allowedOp = [];
    if (roleCfg.canApprove || roleCfg.pillars.includes('produccion')) {
      allowedOp.push({ id: 'aprobaciones', label: `✍️ Seguimiento & Firma 2 (${M.pendCount})` });
      allowedOp.push({ id: 'recepcion', label: '📦 Libro Recepción RC.PD.02' });
    }
    allowedOp.push({ id: 'registros', label: `📋 Registros Operacionales (${M.catProd.length} Prod · ${M.catCal.length} Cal)` });
    if (!allowedOp.some(x => x.id === LIVE_STATE.opSubtab)) LIVE_STATE.opSubtab = allowedOp[0].id;

    const subBar = `
      <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:14px; align-items:center; justify-content:space-between;">
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          ${allowedOp.map(o => `<button type="button" class="lv-role-tab ${LIVE_STATE.opSubtab === o.id ? 'active' : ''}" onclick="window.INGAMA_LIVE.setOpSubtab('${o.id}')">${o.label}</button>`).join('')}
        </div>
        <span class="lv-chip gold">ISO 22000 §8 · Control Operacional FSSC v7</span>
      </div>`;

    if (LIVE_STATE.opSubtab === 'aprobaciones') return subBar + renderAprobacionesTab(M.cps, roleCfg);
    if (LIVE_STATE.opSubtab === 'recepcion') return subBar + renderRecepcionTab(M.cps);

    const makeCard = (c) => {
      const cnt = LIVE_STATE.rows.filter(r => r.codigo_registro === c.codigo_registro).length;
      const sheetUrl = c.drive_spreadsheet_id ? `https://docs.google.com/spreadsheets/d/${c.drive_spreadsheet_id}/edit` : '';
      return `
        <div class="lv-box">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <span class="lv-box-code">${esc(c.codigo_registro)}</span>
            <span class="lv-chip ${cnt > 0 ? 'ok' : ''}">${cnt > 0 ? `${cnt} reg.` : 'Listo 2027'}</span>
          </div>
          <div class="lv-box-title">${esc(c.nombre)}</div>
          ${sheetUrl ? `<div style="margin-top:auto; padding-top:6px;"><a href="${sheetUrl}" target="_blank" rel="noopener" class="lv-btn lv-btn-outline" style="font-size:11px; padding:4px 8px;">📊 Hoja 2027 ↗</a></div>` : ''}
        </div>`;
    };

    return subBar + `
      <div class="lv-panel">
        <div class="lv-panel-hdr">
          <div>
            <div class="lv-panel-title">🏭 Registros de Producción 2027 (${M.catProd.length} hojas conectadas)</div>
            <div class="lv-panel-sub">Flujo operacional completo RC.PD.01 ➔ RC.PD.15 vinculado a Google Drive 2027 y Supabase</div>
          </div>
        </div>
        <div class="lv-grid-4">${M.catProd.map(makeCard).join('')}</div>
      </div>
      <div class="lv-panel">
        <div class="lv-panel-hdr">
          <div>
            <div class="lv-panel-title">🔬 Registros de Calidad & PPRO/PCC 2027 (${M.catCal.length} hojas conectadas)</div>
            <div class="lv-panel-sub">Controles en línea, muestreos y verificaciones de inocuidad</div>
          </div>
        </div>
        <div class="lv-grid-4">${M.catCal.map(makeCard).join('')}</div>
      </div>`;
  }

  function exportTraceabilityDossier(lp) {
    const lotRows = LIVE_STATE.rows.filter(r => {
      const dp = r.datos_payload || {};
      const rlp = String(dp.lote_proveedor || r.drive_tab_name || 'POR ASIGNAR').trim() || 'POR ASIGNAR';
      return rlp === lp;
    });
    const lt = (lotRows.find(r => r.datos_payload && r.datos_payload.lote_trazabilidad)?.datos_payload?.lote_trazabilidad) || '—';
    const now = new Date();
    const fechaTxt = now.toLocaleDateString('es-BO');
    const horaTxt = now.toLocaleTimeString('es-BO', { hour: '2-digit', minute: '2-digit' });
    const byCode = {};
    lotRows.forEach(r => {
      if (!byCode[r.codigo_registro]) byCode[r.codigo_registro] = [];
      byCode[r.codigo_registro].push(r);
    });
    const allCodes = [
      ...['RC.PD.01','RC.PD.02','RC.PD.03','RC.PD.04','RC.PD.05','RC.PD.06','RC.PD.07','RC.PD.08','RC.PD.09','RC.PD.10','RC.PD.11','RC.PD.11.1','RC.PD.12','RC.PD.13','RC.PD.15'].map(c => ({ area: 'RC.TR.02 PRODUCCIÓN', code: c })),
      ...['RC.CC.1.1','RC.CC.14','RC.CC.01','RC.CC.17','RC.CC.02','RC.CC.04','RC.CC.05','RC.CC.06','RC.CC.07','RC.CC.08','RC.CC.09','RC.CC.10','RC.CC.11'].map(c => ({ area: 'RC.TR.03 CALIDAD', code: c })),
    ];
    const trRows = allCodes.map(x => {
      const list = byCode[x.code] || [];
      const kgOut = list.reduce((a, r) => a + (Number(r.kilos_salida) || 0), 0);
      const cj = list.reduce((a, r) => a + (Number(r.total_cajas) || 0), 0);
      const cat = (LIVE_STATE.catalogo || []).find(c => c.codigo_registro === x.code);
      return `<tr>
        <td>${x.area}</td><td><b>${x.code}</b></td><td>${cat ? cat.nombre : ''}</td>
        <td style="text-align:center;">${list.length ? '✅ ' + list.length + ' reg.' : '⏳ Pendiente'}</td>
        <td style="text-align:right;">${kgOut ? fmtNum(kgOut, 2) + ' kg' : '—'}</td>
        <td style="text-align:right;">${cj ? fmtNum(cj, 0) : '—'}</td>
      </tr>`;
    }).join('');
    const html = `<!doctype html><html lang="es"><head><meta charset="utf-8"><title>RC.TR.01 Test de Trazabilidad - ${lp}</title>
      <style>body{font-family:Arial,sans-serif;padding:24px;color:#0F172A;} h1{font-size:18px;color:#0A2463;margin:0;} table{width:100%;border-collapse:collapse;margin-top:14px;font-size:12px;} th,td{border:1px solid #CBD5E1;padding:6px 8px;} th{background:#0A2463;color:#fff;text-align:left;} .hdr{display:flex;justify-content:space-between;border:2px solid #0A2463;padding:12px;border-radius:8px;}</style>
      </head><body>
      <div class="hdr"><div><h1>BENEFICIADORA INGAMA — TEST DE TRAZABILIDAD (RC.TR.01)</h1><div>Procedimiento PR.TR.01 · Esquema FSSC 22000 v7</div></div>
      <div style="text-align:right;font-size:12px;"><b>Fecha:</b> ${fechaTxt} · <b>Hora:</b> ${horaTxt}<br><b>Lote Prov.:</b> ${lp} · <b>Trazabilidad:</b> ${lt}</div></div>
      <table><thead><tr><th>Área</th><th>Código</th><th>Registro</th><th>Evidencia</th><th>Kilos Salida</th><th>Cajas</th></tr></thead><tbody>${trRows}</tbody></table>
      <script>window.print();</script></body></html>`;
    const w = window.open('', '_blank');
    if (w) { w.document.write(html); w.document.close(); }
  }

  function renderTrazabilidadTab() {
    const STAGES = [
      { code: 'RC.PD.01', name: 'Recepción MP' },
      { code: 'RC.PD.02', name: 'Consolidado' },
      { code: 'RC.PD.03', name: 'Pre-Limpieza' },
      { code: 'RC.PD.04', name: 'Digital' },
      { code: 'RC.PD.05', name: 'Cilindros' },
      { code: 'RC.PD.06', name: 'Sal. Cilindros' },
      { code: 'RC.PD.07', name: 'Kardex Dep.' },
      { code: 'RC.PD.08', name: 'Quebrado' },
      { code: 'RC.PD.09', name: 'Horno' },
      { code: 'RC.PD.10', name: 'Clasif. Final' },
      { code: 'RC.PD.11', name: 'Sellado' },
      { code: 'RC.PD.11.1', name: 'Verif. Sellado' },
      { code: 'RC.PD.12', name: 'Almacén PT' },
      { code: 'RC.PD.13', name: 'Guía/Export.' },
      { code: 'RC.PD.15', name: 'El Alto/Ventas' },
    ];
    const CAL_CODES = ['RC.CC.1.1','RC.CC.14','RC.CC.01','RC.CC.17','RC.CC.02','RC.CC.04','RC.CC.05','RC.CC.06','RC.CC.07','RC.CC.08','RC.CC.09','RC.CC.10','RC.CC.11'];
    const ALM_CODES = ['RC.PD.07','RC.PD.12','RC.PD.15'];
    const COM_CODES = ['RC.PD.13','RC.CC.09','RC.CC.10'];

    const byLot = new Map();
    LIVE_STATE.rows.forEach(r => {
      const dp = r.datos_payload || {};
      const lp = String(dp.lote_proveedor || r.drive_tab_name || 'POR ASIGNAR').trim() || 'POR ASIGNAR';
      if (!byLot.has(lp)) {
        const obj = { lp, lt: dp.lote_trazabilidad || '', isTest: Boolean(dp.es_prueba_2026), cps: 0, stages: {}, cajas: {}, counts: {}, loteIA: new Set() };
        STAGES.forEach(s => { obj.stages[s.code] = 0; obj.cajas[s.code] = 0; obj.counts[s.code] = 0; });
        CAL_CODES.forEach(c => { obj.counts[c] = 0; });
        byLot.set(lp, obj);
      }
      const g = byLot.get(lp);
      if (!g.lt && dp.lote_trazabilidad) g.lt = dp.lote_trazabilidad;
      if (dp.es_prueba_2026) g.isTest = true;
      if (dp.lote_ia) g.loteIA.add(dp.lote_ia);
      const c = r.codigo_registro;
      if (c === 'RC.PD.01') g.cps++;
      g.counts[c] = (g.counts[c] || 0) + 1;
      if (g.stages[c] !== undefined) {
        g.stages[c] += Number(r.kilos_salida) || 0;
        g.cajas[c] += Number(r.total_cajas) || 0;
      }
    });

    const lots = Array.from(byLot.values()).sort((a, b) => (b.stages['RC.PD.01'] || 0) - (a.stages['RC.PD.01'] || 0));
    if (!LIVE_STATE.selectedLot || !byLot.has(LIVE_STATE.selectedLot)) {
      LIVE_STATE.selectedLot = lots[0] ? lots[0].lp : '';
    }
    const focusLot = byLot.get(LIVE_STATE.selectedLot) || lots[0];

    const renderCodeChipBox = (code, fallbackName) => {
      const cat = (LIVE_STATE.catalogo || []).find(x => x.codigo_registro === code);
      const cnt = focusLot ? (focusLot.counts[code] || 0) : 0;
      const kg = focusLot ? (focusLot.stages[code] || 0) : 0;
      const cj = focusLot ? (focusLot.cajas[code] || 0) : 0;
      const sid = getDashSheetId(code);
      const link = sid ? `<a href="https://docs.google.com/spreadsheets/d/${sid}/edit" target="_blank" rel="noopener" style="font-size:11px; color:var(--accent,#0A2463); font-weight:700; text-decoration:none;">Sheet 2027 ↗</a>` : '';
      return `
        <div class="lv-box">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <span class="lv-box-code">${esc(code)}</span>
            <span class="lv-chip ${cnt > 0 ? 'ok' : ''}">${cnt > 0 ? `✅ ${cnt} reg.` : 'Pend.'}</span>
          </div>
          <div class="lv-box-title">${esc(fallbackName || (cat ? cat.nombre : code))}</div>
          <div style="font-family:var(--mono); font-size:13px; font-weight:800; color:var(--ink);">${kg > 0 ? fmtNum(kg, 2) + ' kg' : (cnt > 0 ? 'Con evidencia' : '—')}</div>
          <div style="display:flex; justify-content:space-between; align-items:center; margin-top:auto; padding-top:4px;">
            <span class="lv-box-desc">${cj > 0 ? `${fmtNum(cj, 0)} cajas` : (cnt > 0 ? 'Registrado' : 'Sin datos')}</span>
            ${link}
          </div>
        </div>`;
    };

    let dossierHtml = '';
    if (focusLot) {
      const prodDone = STAGES.filter(s => (focusLot.counts[s.code] || 0) > 0).length;
      const calDone = CAL_CODES.filter(c => (focusLot.counts[c] || 0) > 0).length;
      const covPct = Math.round(((prodDone + calDone) / (STAGES.length + CAL_CODES.length)) * 100);
      const lotOptions = lots.map(l =>
        `<option value="${esc(l.lp)}" ${l.lp === focusLot.lp ? 'selected' : ''}>📦 ${esc(l.lp)}${l.lt ? ` (${esc(l.lt)})` : ''} · ${l.cps} CPs · ${fmtNum(l.stages['RC.PD.01'], 2)} kg</option>`
      ).join('');

      dossierHtml = `
        <div class="lv-panel">
          <div class="lv-panel-hdr">
            <div>
              <div class="lv-panel-title">🔎 Sistema de Trazabilidad Completa por Lote — RC.TR.01 (PR.TR.01)</div>
              <div class="lv-panel-sub">Armado instantáneo de evidencia FSSC 22000 v7 (Producción + Calidad + Almacenes + Exportación) · Cobertura documental: <b>${covPct}%</b> (${prodDone}/${STAGES.length} Prod · ${calDone}/${CAL_CODES.length} Cal)</div>
            </div>
            <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
              <select onchange="window.INGAMA_LIVE.setSelectedLot(this.value)" style="padding:8px 12px; border:1.5px solid var(--border,#CBD5E1); border-radius:9px; font-weight:700; font-size:12.5px; background:var(--bg-elevated,#fff); color:var(--ink,#0F172A);">
                ${lotOptions}
              </select>
              <button type="button" class="lv-btn lv-btn-primary" onclick="window.INGAMA_LIVE.exportDossier('${esc(focusLot.lp)}')">📄 Exportar Test RC.TR.01</button>
            </div>
          </div>

          <div style="font-size:12px; font-weight:800; color:var(--ink3); text-transform:uppercase; letter-spacing:.05em; margin:10px 0 8px;">1. RC.TR.02 — Producción (${prodDone}/${STAGES.length} registros con datos)</div>
          <div class="lv-grid-4">${STAGES.map(s => renderCodeChipBox(s.code, s.name)).join('')}</div>

          <div style="font-size:12px; font-weight:800; color:var(--ink3); text-transform:uppercase; letter-spacing:.05em; margin:18px 0 8px;">2. RC.TR.03 — Calidad & Inocuidad (${calDone}/${CAL_CODES.length} registros con datos)</div>
          <div class="lv-grid-4">${CAL_CODES.map(c => renderCodeChipBox(c)).join('')}</div>

          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:14px; margin-top:18px;">
            <div>
              <div style="font-size:12px; font-weight:800; color:var(--ink3); text-transform:uppercase; letter-spacing:.05em; margin-bottom:8px;">3. RC.TR.04 — Almacenes (MP & PT)</div>
              <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:8px;">${ALM_CODES.map(c => renderCodeChipBox(c)).join('')}</div>
            </div>
            <div>
              <div style="font-size:12px; font-weight:800; color:var(--ink3); text-transform:uppercase; letter-spacing:.05em; margin-bottom:8px;">4. RC.TR.05 — Comercialización / Exportación ${focusLot.loteIA.size ? `(Lotes IA: ${Array.from(focusLot.loteIA).join(', ')})` : ''}</div>
              <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:8px;">${COM_CODES.map(c => renderCodeChipBox(c)).join('')}</div>
            </div>
          </div>
        </div>`;
    }

    const rowsHtml = lots.map(g => {
      const base = g.stages['RC.PD.01'] || 0;
      const emb = g.stages['RC.PD.10'] || 0;
      const rend = base > 0 && emb > 0 ? `${fmtNum((emb / base) * 100, 1)}%` : '—';
      return `
      <tr style="cursor:pointer;" onclick="window.INGAMA_LIVE.setSelectedLot('${esc(g.lp)}')" title="Clic para abrir el dossier de trazabilidad de este lote">
        <td><b>${esc(g.lp)}</b> ${g.isTest ? '<span class="lv-chip gold" style="margin-left:4px;">Prueba</span>' : ''}</td>
        <td>${esc(g.lt || '—')}</td>
        <td class="lv-num">${g.cps}</td>
        <td class="lv-num"><b>${fmtNum(g.stages['RC.PD.01'], 2)}</b></td>
        <td class="lv-num">${g.stages['RC.PD.03'] ? fmtNum(g.stages['RC.PD.03'], 2) : '—'}</td>
        <td class="lv-num">${g.stages['RC.PD.05'] ? fmtNum(g.stages['RC.PD.05'], 2) : '—'}</td>
        <td class="lv-num">${g.stages['RC.PD.06'] ? fmtNum(g.stages['RC.PD.06'], 2) : '—'}</td>
        <td class="lv-num">${g.stages['RC.PD.08'] ? fmtNum(g.stages['RC.PD.08'], 2) : '—'}</td>
        <td class="lv-num">${g.stages['RC.PD.09'] ? fmtNum(g.stages['RC.PD.09'], 2) : '—'}</td>
        <td class="lv-num"><b>${emb ? `${fmtNum(emb, 0)} (${g.cajas['RC.PD.10']} cj)` : '—'}</b></td>
        <td class="lv-num">${g.cajas['RC.PD.13'] ? `${g.cajas['RC.PD.13']} cj` : '—'}</td>
        <td class="lv-num"><b>${rend}</b></td>
      </tr>`;
    }).join('');

    return `
      ${dossierHtml}
      <div class="lv-panel">
        <div class="lv-panel-hdr">
          <div>
            <div class="lv-panel-title">📊 Balance de Masa Consolidado por Lote (RC.PD.01 ➔ RC.PD.13)</div>
            <div class="lv-panel-sub">Haz clic en cualquier lote para armar su Dossier de Trazabilidad RC.TR.01 arriba</div>
          </div>
          <span class="lv-chip ok">15 Etapas Conectadas</span>
        </div>
        <div class="lv-table-wrap">
          <table class="lv-table">
            <thead>
              <tr>
                <th>Lote Prov.</th><th>Trazab.</th><th class="lv-num">CPs</th>
                <th class="lv-num">01 Recep.</th><th class="lv-num">03 Pre-Limp.</th><th class="lv-num">05 Cilind.</th>
                <th class="lv-num">06 Pelado</th><th class="lv-num">08 Quebr.</th><th class="lv-num">09 Horno</th>
                <th class="lv-num">10 Embal.</th><th class="lv-num">13 Export.</th><th class="lv-num">Rend. %</th>
              </tr>
            </thead>
            <tbody>
              ${rowsHtml || '<tr><td colspan="12" style="text-align:center; padding:18px; color:#64748B;">Aún no hay lotes registrados</td></tr>'}
            </tbody>
          </table>
        </div>
      </div>`;
  }

  function openPreview(rowId) {
    const r = LIVE_STATE.rows.find(x => x.id === rowId);
    if (!r) return;
    ensureModals();
    const dp = r.datos_payload || {};
    const m = dp.resumen || {};
    const chk = dp.condiciones_transporte || {};
    const pes = Array.isArray(dp.pesadas) ? dp.pesadas : [];
    const roleCfg = ROLE_CONFIG[LIVE_STATE.previewRole] || ROLE_CONFIG.ADMIN;

    let pesRows = '';
    for (let i = 0; i < 10; i++) {
      const p1 = pes[i], p2 = pes[10 + i], p3 = pes[20 + i], p4 = pes[30 + i];
      if (!p1 && !p2 && !p3 && !p4 && i >= 3) continue;
      pesRows += `<tr>
        <td class="lv-num">${i + 1}</td>
        <td class="lv-num">${p1 ? p1.sacos : ''}</td><td class="lv-num">${p1 ? fmtNum(p1.kg, 1) : ''}</td>
        <td class="lv-num">${p2 ? p2.sacos : ''}</td><td class="lv-num">${p2 ? fmtNum(p2.kg, 1) : ''}</td>
        <td class="lv-num">${p3 ? p3.sacos : ''}</td><td class="lv-num">${p3 ? fmtNum(p3.kg, 1) : ''}</td>
        <td class="lv-num">${p4 ? p4.sacos : ''}</td><td class="lv-num">${p4 ? fmtNum(p4.kg, 1) : ''}</td>
      </tr>`;
    }

    const f1 = dp.firma_control ? `<img src="${dp.firma_control}" style="height:36px; max-width:130px; object-fit:contain;">` : '<i>Sin firma</i>';
    const f2 = dp.firma_seguimiento ? `<img src="${dp.firma_seguimiento}" style="height:36px; max-width:130px; object-fit:contain;">` : '<span style="color:#B45309; font-weight:700;">⏳ Pendiente de Firma 2</span>';

    document.getElementById('lvPreviewTitle').textContent = `📊 RC.PD.01 — Control de Peso CP ${dp.cp_numero || r.planilla}`;
    document.getElementById('lvPreviewBody').innerHTML = `
      <table class="lv-sheet-tbl" style="margin-bottom:12px;">
        <tr><th colspan="6">BENEFICIADORA INGAMA — REGISTRO CONTROL DE PESO (RC.PD.01)</th><th colspan="3">CP Nº ${esc(dp.cp_numero || r.planilla)}</th></tr>
        <tr>
          <td colspan="5"><b>Responsable de Control:</b> ${esc(dp.responsable_control || r.responsable_control || '—')}</td>
          <td colspan="4" style="text-align:center;">${f1}</td>
        </tr>
        <tr>
          <td colspan="5"><b>Responsable de Seguimiento:</b> ${esc(dp.responsable_seguimiento || r.responsable_seguimiento || 'Pendiente')}</td>
          <td colspan="4" style="text-align:center;">${f2}</td>
        </tr>
        <tr>
          <td colspan="3"><b>Tipo MP:</b> ${esc(dp.tipo_mp || 'CONVENCIONAL')}</td>
          <td colspan="3"><b>Lugar:</b> ${esc(dp.lugar_recepcion || 'Riberalta')}</td>
          <td colspan="2"><b>Fecha:</b> ${fmtDateLatam(dp.fecha_recepcion || r.fecha_registro)}</td>
          <td><b>Depósito:</b> ${esc(dp.no_deposito || '—')}</td>
        </tr>
        <tr>
          <td colspan="3"><b>Proveedor:</b> ${esc(dp.proveedor || '—')}</td>
          <td colspan="3"><b>Lote Prov.:</b> ${esc(dp.lote_proveedor || '—')}</td>
          <td colspan="3"><b>Lote Traz.:</b> ${esc(dp.lote_trazabilidad || '—')}</td>
        </tr>
        <tr>
          <td colspan="3"><b>Depto.:</b> ${esc(dp.departamento || '—')}</td>
          <td colspan="3"><b>Provincia:</b> ${esc(dp.provincia || '—')}</td>
          <td colspan="3"><b>Municipio:</b> ${esc(dp.municipio || '—')}</td>
        </tr>
        <tr>
          <td colspan="2"><b>Guía:</b> ${esc(dp.guia_transporte || '—')}</td>
          <td colspan="2"><b>Nota Venta:</b> ${esc(dp.nota_venta || '—')}</td>
          <td colspan="3"><b>CFO:</b> ${esc(dp.cfo || '—')}</td>
          <td colspan="2"><b>Certificadora:</b> ${esc(dp.codigo_certificadora || '—')}</td>
        </tr>
        <tr>
          <td colspan="3"><b>Conductor:</b> ${esc(dp.conductor || '—')}</td>
          <td colspan="2"><b>C.I.:</b> ${esc(dp.ci_conductor || '—')}</td>
          <td colspan="2"><b>Placa:</b> ${esc(dp.placa || '—')}</td>
          <td colspan="2"><b>Marca/Color:</b> ${esc(dp.marca || '')} ${esc(dp.color || '')}</td>
        </tr>
        <tr>
          <td colspan="9">
            <b>Inspección Transporte:</b>
            Físicos: <b>${chk.fisicos !== false ? '✅' : '❌'}</b> ·
            Químicos: <b>${chk.quimicos !== false ? '✅' : '❌'}</b> ·
            Biológicos: <b>${chk.biologicos !== false ? '✅' : '❌'}</b> ·
            Estado Transp.: <b>${chk.estado_transporte !== false ? '✅' : '❌'}</b> ·
            Cumple MP: <b>${chk.cumple_mp !== false ? '✅ SÍ' : '❌ NO'}</b>
          </td>
        </tr>
        <tr class="sub">
          <th>#</th><th>Ord 1 Sacos</th><th>Ord 1 Kg</th><th>Ord 2 Sacos</th><th>Ord 2 Kg</th>
          <th>Ord 3 Sacos</th><th>Ord 3 Kg</th><th>Ord 4 Sacos</th><th>Ord 4 Kg</th>
        </tr>
        ${pesRows}
        <tr style="background:#ECFDF5; font-weight:800;">
          <td colspan="2">Total Sacos: ${m.totalSacos ?? 0}</td>
          <td colspan="2">Bruto: ${fmtNum(m.pesoBruto ?? r.kilos_entrada, 1)} kg</td>
          <td colspan="2">Desc.: ${fmtNum(m.totalDesc ?? r.merma_kg, 1)} kg</td>
          <td colspan="2">Neto: ${fmtNum(m.pesoNeto ?? r.kilos_salida, 1)} kg</td>
          <td>Cajas: ${fmtNum(m.totalCajas ?? r.total_cajas, 2)}</td>
        </tr>
      </table>`;

    document.getElementById('lvPreviewFooter').innerHTML = `
      <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.closePreview()">Cerrar</button>
      ${roleCfg.canApprove ? `<button type="button" class="lv-btn lv-btn-primary" onclick="window.INGAMA_LIVE.closePreview(); window.INGAMA_LIVE.openSignModal('${r.id}')">✍️ ${isApproved(r) ? 'Actualizar Firma 2' : 'Autorizar y Firmar (Firma 2)'}</button>` : ''}`;
    document.getElementById('lvPreviewModal').classList.add('open');
  }

  function closePreview() {
    const m = document.getElementById('lvPreviewModal');
    if (m) m.classList.remove('open');
  }

  function openSignModal(rowId) {
    const r = LIVE_STATE.rows.find(x => x.id === rowId);
    if (!r) return;
    ensureModals();
    LIVE_STATE.activeApproveRow = r;
    LIVE_STATE.firmaHasStroke = false;
    const dp = r.datos_payload || {};
    const m = dp.resumen || {};

    document.getElementById('lvSignSummary').innerHTML = `
      <b>Registro:</b> RC.PD.01 · <b>CP ${esc(dp.cp_numero || r.planilla)}</b> (${fmtDateLatam(dp.fecha_recepcion || r.fecha_registro)})<br>
      <b>Proveedor:</b> ${esc(dp.proveedor || '—')} · <b>Peso Neto:</b> ${fmtNum(r.kilos_salida ?? m.pesoNeto, 1)} kg · <b>Cajas:</b> ${fmtNum(m.totalCajas ?? r.total_cajas, 1)}`;
    const savedName = localStorage.getItem(SIGNER_NAME_KEY) || dp.responsable_seguimiento || '';
    document.getElementById('lvSigner2Name').value = savedName;

    const modal = document.getElementById('lvSignModal');
    modal.classList.add('open');

    setTimeout(() => {
      const canvas = document.getElementById('lvSignCanvas');
      if (canvas && canvas._resize) canvas._resize();
      const savedSig = localStorage.getItem(SIG_STORAGE_KEY);
      LIVE_STATE.savedFirma2 = savedSig || null;
      const hint = document.getElementById('lvSavedSigHint');
      if (savedSig && canvas) {
        const img = new Image();
        img.onload = () => {
          const ctx = canvas.getContext('2d');
          const cw = canvas.width / 2, ch = canvas.height / 2;
          ctx.clearRect(0, 0, cw, ch);
          const scale = Math.min((cw - 24) / img.width, (ch - 24) / img.height, 1.4);
          const dw = img.width * scale, dh = img.height * scale;
          ctx.drawImage(img, (cw - dw) / 2, (ch - dh) / 2, dw, dh);
          LIVE_STATE.firmaHasStroke = true;
          if (hint) hint.style.display = 'block';
        };
        img.src = savedSig;
      } else if (hint) {
        hint.style.display = 'none';
      }
    }, 60);
  }

  function clearSignCanvas() {
    const canvas = document.getElementById('lvSignCanvas');
    if (canvas) {
      const ctx = canvas.getContext('2d');
      ctx.clearRect(0, 0, canvas.width, canvas.height);
    }
    LIVE_STATE.firmaHasStroke = false;
    LIVE_STATE.savedFirma2 = null;
    const hint = document.getElementById('lvSavedSigHint');
    if (hint) hint.style.display = 'none';
  }

  function closeSignModal() {
    const m = document.getElementById('lvSignModal');
    if (m) m.classList.remove('open');
  }

  async function confirmApproveFirma2() {
    const r = LIVE_STATE.activeApproveRow;
    if (!r) return;
    const signerName = (document.getElementById('lvSigner2Name').value || '').trim();
    if (!signerName) {
      showLiveToast('Escribe el nombre del Responsable de Seguimiento', true);
      return;
    }
    const canvas = document.getElementById('lvSignCanvas');
    const sigDataUrl = exportTransparentFirma2(canvas) || LIVE_STATE.savedFirma2;
    if (!sigDataUrl) {
      showLiveToast('Dibuja tu firma en el recuadro primero', true);
      return;
    }

    const btn = document.getElementById('lvBtnConfirmSign');
    btn.disabled = true;
    btn.textContent = '⏳ Guardando Firma 2 en Supabase y Drive...';

    try {
      localStorage.setItem(SIGNER_NAME_KEY, signerName);
      localStorage.setItem(SIG_STORAGE_KEY, sigDataUrl);

      const updatedPayload = {
        ...(r.datos_payload || {}),
        responsable_seguimiento: signerName,
        firma_seguimiento: sigDataUrl,
        firma_seguimiento_por: signerName,
        firma_seguimiento_fecha: new Date().toISOString(),
        estado_aprobacion: 'APROBADO',
      };

      await sbFetch(`registros_produccion?id=eq.${encodeURIComponent(r.id)}`, {
        method: 'PATCH',
        body: JSON.stringify({
          responsable_seguimiento: signerName,
          datos_payload: updatedPayload,
        }),
      });

      let driveOk = false;
      try {
        const res = await fetch('/api/sync-drive', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            codigo_registro: r.codigo_registro,
            spreadsheet_id: getDashSheetId(r.codigo_registro),
            datos: updatedPayload,
          }),
        });
        const j = await res.json();
        driveOk = Boolean(j && j.ok);
      } catch (_) {}

      closeSignModal();
      showLiveToast(driveOk
        ? `✅ CP ${updatedPayload.cp_numero || r.planilla} aprobado con Firma 2 en Supabase y Google Drive!`
        : `✅ Aprobado en Supabase (Drive se actualizará en el próximo reenvío)`
      );
      await loadLive2027(true);
    } catch (err) {
      showLiveToast('Error al aprobar: ' + err.message, true);
    } finally {
      btn.disabled = false;
      btn.textContent = '✅ Autorizar y Sincronizar Drive';
    }
  }

  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('/sw.js').catch(() => {});
    });
  }

  window.INGAMA_LIVE = {
    load: loadLive2027,
    reload: loadLive2027,
    setSubtab: (t) => {
      if (t === 'aprobaciones' || t === 'recepcion') {
        LIVE_STATE.subtab = 'operacional';
        LIVE_STATE.opSubtab = t;
      } else {
        LIVE_STATE.subtab = t;
      }
      renderLive2027();
    },
    setOpSubtab: (t) => { LIVE_STATE.opSubtab = t; renderLive2027(); },
    setSelectedLot: (lp) => { LIVE_STATE.selectedLot = lp; renderLive2027(); },
    exportDossier: exportTraceabilityDossier,
    setFilter: (f) => { LIVE_STATE.filterStatus = f; renderLive2027(); },
    setSearch: (q) => { LIVE_STATE.searchQuery = q; renderLive2027(); },
    setRole: applyRolePreview,
    openPreview,
    closePreview,
    openSignModal,
    closeSignModal,
    clearSignCanvas,
    confirmApproveFirma2,
    goView: openExternalView,
    goPpr: openExternalPpr,
    goFssc: openExternalFssc,
  };

  window.addEventListener('DOMContentLoaded', () => {
    setTimeout(() => loadLive2027(true), 800);
  });
})();
