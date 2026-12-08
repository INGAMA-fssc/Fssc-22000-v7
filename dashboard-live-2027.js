/**
 * =========================================================================
 * INGAMA DASHBOARD — CENTRO DE CONTROL EN VIVO 2027 (FSSC 22000 v6)
 * 100% Supabase en Vivo (Cero Scrapers) · 6 Perfiles (incl. RRHH) · Firma 2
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
    lastSyncAt: null,
    loading: false,
    loadedOnce: false,
    subtab: 'mapa', // 'mapa' | 'aprobaciones' | 'recepcion' | 'trazabilidad' | 'rrhh'
    filterStatus: 'PENDIENTE', // 'PENDIENTE' | 'APROBADO' | 'TODOS'
    searchQuery: '',
    previewRole: 'ADMIN', // 'ADMIN' | 'GERENTE_GENERAL' | 'GERENTE_ADM' | 'JEFE_CALIDAD' | 'RRHH' | 'ASESOR'
    activeApproveRow: null,
    firmaHasStroke: false,
    savedFirma2: null,
  };

  const PPR_CLAUSES_OFFICIAL = [
    { key: '8.2.4_a', code: '8.2.4 a,b', icon: '🏭', title: 'Infraestructuras y Layout', filter: 'ppr01', btn: 'sb-ppr01', owner: 'Producción / Mant.' },
    { key: '8.2.4_b', code: '8.2.4 c', icon: '💧', title: 'Servicios (Agua, Aire, Energía)', filter: 'ppr02', btn: 'sb-ppr02', owner: 'Mantenimiento' },
    { key: '8.2.4_c', code: '8.2.4 d', icon: '🐛', title: 'Control de Plagas y Residuos', filter: 'ppr03', btn: 'sb-ppr03', owner: 'Calidad' },
    { key: '8.2.4_d', code: '8.2.4 e', icon: '🔧', title: 'Idoneidad y Mantenimiento', filter: 'ppr04', btn: 'sb-ppr04', owner: 'Mantenimiento' },
    { key: '8.2.4_e', code: '8.2.4 f', icon: '🤝', title: 'Gestión de Proveedores', filter: 'ppr05', btn: 'sb-ppr05', owner: 'Gerencia Adm.' },
    { key: '8.2.4_f', code: '8.2.4 g', icon: '📦', title: 'Materiales Comprados', filter: 'ppr06', btn: 'sb-ppr06', owner: 'Almacén / Adm.' },
    { key: '8.2.4_g', code: '8.2.4 h', icon: '🚫', title: 'Contaminación Cruzada y Alérgenos', filter: 'ppr07', btn: 'sb-ppr07', owner: 'Calidad' },
    { key: '8.2.4_h', code: '8.2.4 i', icon: '🧹', title: 'Sanitización (Limpieza POES)', filter: 'ppr08', btn: 'sb-ppr08', owner: 'Calidad / Planta' },
    { key: '8.2.4_i', code: '8.2.4 j', icon: '👥', title: 'Higiene del Personal y EPP', filter: 'ppr09', btn: 'sb-ppr09', owner: 'RRHH / Calidad' },
    { key: '8.2.4_j', code: '8.2.4 k', icon: '🏷️', title: 'Información del Producto y Rotulado', filter: 'ppr10', btn: 'sb-ppr10', owner: 'Calidad / Empaque' },
    { key: '8.2.4_k', code: '8.2.4 +', icon: '🚚', title: 'Transporte, Almacenamiento y Quebradizos', filter: 'ppr11', btn: 'sb-ppr11', owner: 'Producción / Calidad' },
  ];

  const ROLE_CONFIG = {
    ADMIN: {
      label: '👑 Administrador',
      badge: 'ACCESO TOTAL',
      color: '#0A2463',
      desc: 'Control completo del sistema FSSC 22000 v6: todos los módulos en vivo 2027, trazabilidad 360°, autorizaciones Firma 2, RRHH, Calidad y configuración de perfiles.',
      canApprove: true,
      defaultSubtab: 'mapa',
      tabs: ['mapa', 'aprobaciones', 'recepcion', 'trazabilidad', 'rrhh'],
      pillars: ['produccion', 'calidad', 'ppr', 'rrhh', 'fssc'],
      sidebarIds: ['sb-live2027', 'sb-sgia', 'sb-parent-control', 'sb-ppr', 'sb-parent-reqs', 'sb-parent-mejora'],
    },
    GERENTE_GENERAL: {
      label: '🏢 Gerente General',
      badge: 'DIRECCIÓN EJECUTIVA',
      color: '#1D4ED8',
      desc: 'Resumen ejecutivo de zafra 2027: volumen recibido en vivo, rendimientos y saldos por lote, alertas críticas, cumplimiento SGIA y Revisión por la Dirección.',
      canApprove: true,
      defaultSubtab: 'mapa',
      tabs: ['mapa', 'aprobaciones', 'recepcion', 'trazabilidad'],
      pillars: ['produccion', 'calidad', 'fssc'],
      sidebarIds: ['sb-live2027', 'sb-sgia', 'sb-parent-control', 'sb-parent-mejora'],
    },
    GERENTE_ADM: {
      label: '📊 Gerente Adm.',
      badge: 'ADMINISTRACIÓN',
      color: '#0F766E',
      desc: 'Control administrativo y operativo: recepción de castaña por proveedor (RC.PD.01 / RC.PD.02), guías, CFO, sacos, kilos netos, cajas, almacén y gestión de proveedores.',
      canApprove: false,
      defaultSubtab: 'recepcion',
      tabs: ['mapa', 'recepcion', 'trazabilidad'],
      pillars: ['produccion', 'ppr'],
      sidebarIds: ['sb-live2027', 'sb-sgia', 'sb-parent-control'],
    },
    JEFE_CALIDAD: {
      label: '🔬 Jefe de Calidad',
      badge: 'FIRMA 2 · INOCUIDAD',
      color: '#047857',
      desc: 'Control de inocuidad y autorización oficial (Firma 2 — Seguimiento): registros RC.CC, HACCP/PCCs, PPRs §8.2.4, Salidas No Conformes y Trazabilidad 360°.',
      canApprove: true,
      defaultSubtab: 'aprobaciones',
      tabs: ['mapa', 'aprobaciones', 'recepcion', 'trazabilidad'],
      pillars: ['produccion', 'calidad', 'ppr', 'fssc'],
      sidebarIds: ['sb-live2027', 'sb-sgia', 'sb-parent-control', 'sb-ppr', 'sb-parent-reqs', 'sb-parent-mejora'],
    },
    RRHH: {
      label: '👥 RRHH',
      badge: 'GESTIÓN HUMANA · §7.2',
      color: '#7C3AED',
      desc: 'Gestión de personas e inocuidad: Higiene del Personal y EPP (§8.2.4 j), Cultura de Inocuidad (FSSC 2.5.8), Plan de Capacitación BPM/HACCP y vigencia de Carnets Sanitarios.',
      canApprove: false,
      defaultSubtab: 'rrhh',
      tabs: ['mapa', 'rrhh'],
      pillars: ['rrhh', 'ppr', 'fssc'],
      sidebarIds: ['sb-live2027', 'sb-sgia', 'sb-ppr', 'sb-parent-reqs'],
    },
    ASESOR: {
      label: '📋 Asesor FSSC',
      badge: 'AUDITORÍA · SOLO LECTURA',
      color: '#B45309',
      desc: 'Vista de auditoría normativa FSSC 22000 v6 (solo lectura): cláusulas ISO 22000, PPRs §8.2.4, Plan HACCP, evidencias con doble firma, CAPA y Trazabilidad 360°.',
      canApprove: false,
      defaultSubtab: 'mapa',
      tabs: ['mapa', 'aprobaciones', 'recepcion', 'trazabilidad', 'rrhh'],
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
    if (r.origen === 'APP_WEB') return true;
    if (r.fecha_registro && r.fecha_registro >= '2026-12-01') return true;
    return false;
  }

  function isApproved(r) {
    const dp = r.datos_payload || {};
    return dp.estado_aprobacion === 'APROBADO' && Boolean(dp.firma_seguimiento);
  }

  function injectStyles() {
    if (document.getElementById('live2027Styles')) return;
    const st = document.createElement('style');
    st.id = 'live2027Styles';
    st.textContent = `
      .lv-wrap { max-width: 1400px; margin: 0 auto; padding: 4px 2px 48px; }

      /* Hero Ejecutivo */
      .lv-hero {
        position: relative; overflow: hidden;
        display:flex; justify-content:space-between; align-items:center; gap:16px; flex-wrap:wrap;
        background: linear-gradient(135deg, #071A4B 0%, #0A2463 52%, #134E4A 100%);
        color:#fff; border-radius:18px; padding:20px 24px; margin-bottom:16px;
        box-shadow:0 14px 34px rgba(10,36,99,0.24); border:1px solid rgba(255,255,255,0.12);
      }
      .lv-hero::after {
        content:""; position:absolute; right:-60px; top:-60px; width:240px; height:240px;
        background:radial-gradient(circle, rgba(16,185,129,0.25) 0%, transparent 70%); pointer-events:none;
      }
      .lv-hero-left { display:flex; align-items:center; gap:14px; position:relative; z-index:1; }
      .lv-hero-logo { width:52px; height:52px; border-radius:14px; background:#fff; object-fit:cover; box-shadow:0 6px 18px rgba(0,0,0,0.28); flex-shrink:0; }
      .lv-hero h2 { margin:0; font-size:20px; font-weight:800; letter-spacing:-0.015em; color:#fff; line-height:1.2; }
      .lv-hero p { margin:5px 0 0; font-size:12.5px; color:rgba(226,232,240,0.9); }
      .lv-live-pill { display:inline-flex; align-items:center; gap:6px; font-size:11px; font-weight:800; background:rgba(16,185,129,0.2); border:1px solid rgba(52,211,153,0.45); color:#6EE7B7; padding:3px 10px; border-radius:999px; margin-bottom:5px; }
      .lv-live-dot { width:7px; height:7px; border-radius:50%; background:#34D399; box-shadow:0 0 8px #34D399; }
      .lv-actions { display:flex; gap:8px; flex-wrap:wrap; align-items:center; position:relative; z-index:1; }

      /* Botones */
      .lv-btn { border:1px solid transparent; border-radius:10px; padding:8px 14px; font-size:12.5px; font-weight:700; cursor:pointer; display:inline-flex; align-items:center; gap:6px; transition:all .15s; font-family:inherit; }
      .lv-btn-primary { background:#10B981; color:#042F2E; }
      .lv-btn-primary:hover { background:#34D399; transform:translateY(-1px); }
      .lv-btn-navy { background:#0A2463; color:#fff; }
      .lv-btn-navy:hover { background:#154399; }
      .lv-btn-ghost { background:rgba(255,255,255,0.14); color:#fff; border-color:rgba(255,255,255,0.28); }
      .lv-btn-ghost:hover { background:rgba(255,255,255,0.24); }
      .lv-btn-outline { background:var(--panel, #fff); color:var(--ink, #0F172A); border-color:var(--border, #CBD5E1); }
      .lv-btn-outline:hover { border-color:#1D4ED8; color:#1D4ED8; }

      /* Barra de 6 Perfiles */
      .lv-rolebar {
        background:var(--panel, #fff); border:1px solid var(--border, #E2E8F0);
        border-radius:14px; padding:12px 16px; margin-bottom:16px;
        box-shadow:0 2px 10px rgba(15,23,42,0.04);
      }
      .lv-role-row { display:flex; align-items:center; gap:7px; flex-wrap:wrap; }
      .lv-role-pill {
        border:1px solid var(--border, #CBD5E1); background:transparent; color:var(--ink, #1E293B);
        border-radius:999px; padding:6px 12px; font-size:12px; font-weight:700; cursor:pointer; transition:all .15s;
      }
      .lv-role-pill:hover { border-color:#0A2463; }
      .lv-role-pill.active { background:#0A2463; color:#fff; border-color:#0A2463; box-shadow:0 4px 12px rgba(10,36,99,0.22); }
      .lv-role-desc {
        margin-top:9px; padding:8px 12px; border-radius:10px; font-size:12.5px;
        background:rgba(10,36,99,0.06); border-left:3.5px solid #0A2463; color:var(--ink, #1E293B);
        display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap;
      }
      :root[data-theme="dark"] .lv-role-desc { background:rgba(56,189,248,0.08); border-left-color:#38BDF8; color:#E2E8F0; }

      /* KPIs Ejecutivos */
      .lv-kpis { display:grid; grid-template-columns:repeat(auto-fit, minmax(215px, 1fr)); gap:12px; margin-bottom:16px; }
      .lv-kpi {
        background:var(--panel, #fff); border:1px solid var(--border, #E2E8F0);
        border-radius:14px; padding:15px 17px; position:relative; overflow:hidden;
        box-shadow:0 2px 10px rgba(15,23,42,0.04);
      }
      .lv-kpi-bar { position:absolute; top:0; left:0; right:0; height:3.5px; }
      .lv-kpi-lbl { font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:.05em; color:var(--ink2, #64748B); }
      .lv-kpi-val { font-size:25px; font-weight:800; color:var(--ink, #0F172A); margin-top:4px; font-family:'JetBrains Mono', monospace; }
      .lv-kpi-sub { font-size:12px; color:var(--ink2, #64748B); margin-top:3px; }

      /* Sub-pestañas */
      .lv-subtabs { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:16px; padding:5px; background:var(--panel, #fff); border:1px solid var(--border, #E2E8F0); border-radius:13px; }
      .lv-subtab { border:none; background:transparent; color:var(--ink2, #475569); border-radius:9px; padding:9px 14px; font-size:13px; font-weight:700; cursor:pointer; transition:all .15s; display:inline-flex; align-items:center; gap:6px; }
      .lv-subtab:hover { background:rgba(10,36,99,0.07); color:var(--ink, #0F172A); }
      .lv-subtab.active { background:#0A2463; color:#fff; box-shadow:0 4px 12px rgba(10,36,99,0.22); }
      :root[data-theme="dark"] .lv-subtab.active { background:#1D4ED8; color:#fff; }

      /* Tarjetas y Grid de Cláusulas FSSC 2027 */
      .lv-card { background:var(--panel, #fff); border:1px solid var(--border, #E2E8F0); border-radius:15px; padding:18px; margin-bottom:16px; box-shadow:0 2px 12px rgba(15,23,42,0.04); }
      .lv-sec-hdr { display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:14px; }
      .lv-sec-title { font-size:16px; font-weight:800; color:var(--ink, #0F172A); display:flex; align-items:center; gap:8px; }
      .lv-pillar-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(310px, 1fr)); gap:14px; margin-bottom:16px; }
      .lv-pillar {
        background:var(--panel, #fff); border:1px solid var(--border, #E2E8F0); border-radius:15px;
        padding:16px 18px; display:flex; flex-direction:column; gap:10px; transition:transform .15s, box-shadow .15s;
      }
      .lv-pillar:hover { transform:translateY(-2px); box-shadow:0 10px 26px rgba(15,23,42,0.08); }
      .lv-pillar.live { border-top:4px solid #10B981; }
      .lv-pillar.ready { border-top:4px solid #3B82F6; }
      .lv-pillar.rrhh { border-top:4px solid #8B5CF6; }
      .lv-pillar-top { display:flex; justify-content:space-between; align-items:flex-start; gap:8px; }
      .lv-pillar-title { font-size:15px; font-weight:800; color:var(--ink, #0F172A); }
      .lv-pillar-code { font-size:11px; font-weight:700; color:var(--ink2, #64748B); font-family:'JetBrains Mono', monospace; }
      .lv-pillar-desc { font-size:12.5px; color:var(--ink2, #475569); line-height:1.45; }
      .lv-pillar-metrics { display:flex; gap:8px; flex-wrap:wrap; }
      .lv-pillar-foot { margin-top:auto; padding-top:10px; border-top:1px dashed var(--border, #E2E8F0); display:flex; gap:8px; flex-wrap:wrap; }

      /* Mini Grid PPR / Calidad / RRHH */
      .lv-mini-grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(220px, 1fr)); gap:10px; }
      .lv-mini-card {
        border:1px solid var(--border, #E2E8F0); border-radius:11px; padding:11px 13px;
        background:var(--bg, #F8FAFC); display:flex; flex-direction:column; gap:4px; cursor:pointer; transition:all .15s;
      }
      .lv-mini-card:hover { border-color:#1D4ED8; transform:translateY(-1px); }
      :root[data-theme="dark"] .lv-mini-card { background:rgba(15,23,42,0.55); }
      .lv-mini-card-top { display:flex; justify-content:space-between; align-items:center; gap:6px; }
      .lv-mini-title { font-size:12.5px; font-weight:700; color:var(--ink, #0F172A); }
      .lv-mini-sub { font-size:11px; color:var(--ink2, #64748B); }

      /* Tarjetas CP Aprobaciones */
      .lv-cp-item {
        display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap;
        padding:14px 16px; border:1px solid var(--border, #E2E8F0); border-radius:13px; margin-bottom:10px;
        background:var(--bg, #F8FAFC);
      }
      :root[data-theme="dark"] .lv-cp-item { background:rgba(15,23,42,0.55); }

      /* Chips */
      .lv-chip { display:inline-flex; align-items:center; gap:4px; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700; background:#E2E8F0; color:#1E293B; }
      .lv-chip.ok { background:#DCFCE7; color:#166534; }
      .lv-chip.warn { background:#FEF3C7; color:#92400E; }
      .lv-chip.blue { background:#DBEAFE; color:#1E40AF; }
      .lv-chip.purple { background:#EDE9FE; color:#5B21B6; }

      /* Tablas (siempre alto contraste) */
      .lv-table-wrap { overflow-x:auto; border:1px solid var(--border, #CBD5E1); border-radius:12px; background:#fff; }
      .lv-table { width:100%; border-collapse:collapse; font-size:12.5px; color:#0F172A; }
      .lv-table th { background:#0A2463; color:#fff; padding:9px 10px; text-align:left; font-size:11.5px; white-space:nowrap; }
      .lv-table td { padding:7.5px 10px; border-bottom:1px solid #E2E8F0; color:#0F172A; white-space:nowrap; }
      .lv-table tr:nth-child(even) td { background:#F8FAFC; }
      .lv-table tr.lv-tot td { background:#E8F0FE; font-weight:800; color:#0A2463; border-top:2px solid #0A2463; }
      .lv-num { text-align:right; font-family:'JetBrains Mono', monospace; }

      /* Modales */
      .lv-modal-backdrop { position:fixed; inset:0; background:rgba(15,23,42,0.72); z-index:10050; display:none; align-items:center; justify-content:center; padding:16px; backdrop-filter:blur(4px); }
      .lv-modal-backdrop.open { display:flex; }
      .lv-modal { background:#fff; color:#0F172A; border-radius:16px; width:min(960px, 100%); max-height:92vh; display:flex; flex-direction:column; overflow:hidden; box-shadow:0 24px 60px rgba(0,0,0,0.35); }
      .lv-modal-hdr { display:flex; justify-content:space-between; align-items:center; padding:14px 18px; background:#0A2463; color:#fff; }
      .lv-modal-body { padding:16px 18px; overflow-y:auto; flex:1; background:#fff; color:#0F172A; }
      .lv-modal-ftr { display:flex; justify-content:flex-end; gap:8px; padding:12px 18px; border-top:1px solid #E2E8F0; background:#F8FAFC; }
      .lv-sig-pad { width:100%; height:170px; border:2px dashed #94A3B8; border-radius:12px; background:#fff; touch-action:none; cursor:crosshair; display:block; }
      .lv-sheet-tbl { width:100%; border-collapse:collapse; font-size:12px; color:#0F172A; }
      .lv-sheet-tbl th, .lv-sheet-tbl td { border:1px solid #94A3B8; padding:5px 7px; color:#0F172A; }
      .lv-sheet-tbl th { background:#0A2463; color:#fff; }
      .lv-sheet-tbl .sub th { background:#E8F0FE; color:#0A2463; }
      .lv-toast { position:fixed; bottom:20px; right:20px; z-index:10100; background:#0A2463; color:#fff; padding:12px 16px; border-radius:12px; font-size:13px; font-weight:700; box-shadow:0 12px 30px rgba(0,0,0,0.28); display:none; max-width:380px; }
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
            <div id="lvSignSummary" style="background:#EEF3FC; border:1px solid #BFDBFE; border-radius:10px; padding:10px 12px; margin-bottom:12px; font-size:12.5px; color:#0A2463;"></div>
            <div style="margin-bottom:10px;">
              <label style="display:block; font-size:12px; font-weight:700; color:#334155; margin-bottom:4px;">Nombre del Responsable de Seguimiento (Firma 2)</label>
              <input type="text" id="lvSigner2Name" placeholder="ej. Nombre del Jefe de Calidad / Gerente" style="width:100%; padding:9px 11px; border:1.5px solid #CBD5E1; border-radius:9px; font-size:13.5px; font-weight:600; color:#0F172A; background:#fff; box-sizing:border-box;">
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
              <span style="font-size:12px; font-weight:700; color:#334155;">Dibuja tu firma (transparente para Supabase y Google Drive):</span>
              <button type="button" class="lv-btn lv-btn-outline" style="padding:4px 10px; font-size:11.5px;" onclick="window.INGAMA_LIVE.clearSignCanvas()">🧹 Limpiar</button>
            </div>
            <canvas id="lvSignCanvas" class="lv-sig-pad"></canvas>
            <div id="lvSavedSigHint" style="font-size:11.5px; color:#15803D; margin-top:6px; display:none;">✅ Se cargó tu firma guardada. Puedes aprobar directo o limpiar para firmar de nuevo.</div>
          </div>
          <div class="lv-modal-ftr">
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.closeSignModal()">Cancelar</button>
            <button type="button" class="lv-btn lv-btn-primary" id="lvBtnConfirmSign" onclick="window.INGAMA_LIVE.confirmApproveFirma2()">✅ Autorizar y Enviar a Drive</button>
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
    let drawing = false;
    let lastPt = null;
    let lastMid = null;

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
      container.innerHTML = '<div class="lv-wrap"><div class="lv-card" style="text-align:center; padding:42px; font-weight:700;">⏳ Conectando en vivo con Supabase 2027...</div></div>';
    }
    try {
      const [rows, cat] = await Promise.all([
        sbFetch('registros_produccion?select=*&order=fecha_registro.desc,created_at.desc&limit=300'),
        sbFetch('catalogo_registros?select=*&activo=eq.true&order=modulo.asc,orden_flujo.asc'),
      ]);
      LIVE_STATE.rows = (rows || []).filter(isRow2027);
      LIVE_STATE.catalogo = cat || [];
      LIVE_STATE.lastSyncAt = new Date();
      LIVE_STATE.loadedOnce = true;
      updateSidebarBadge();
      renderLive2027();
      if (!silent) showLiveToast(`✅ Datos 2027 actualizados en vivo (${LIVE_STATE.rows.length} registros)`);
    } catch (err) {
      if (container) {
        container.innerHTML = `<div class="lv-wrap"><div class="lv-card" style="color:#B91C1C;">❌ Error conectando con Supabase: ${esc(err.message)}</div></div>`;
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
      LIVE_STATE.subtab = cfg.defaultSubtab || 'mapa';
    }
    renderLive2027();
  }

  function openExternalView(viewName) {
    if (typeof window.setView === 'function') window.setView(viewName);
  }

  function openExternalPpr(filter, btnId) {
    if (typeof window.selectPPRFilter === 'function') window.selectPPRFilter(filter, btnId);
  }

  function openExternalFssc(mod, btnId) {
    if (typeof window.selectFSSCModule === 'function') window.selectFSSCModule(mod, btnId);
  }

  function renderLive2027() {
    const container = document.getElementById('view-live2027');
    if (!container) return;
    injectStyles();
    ensureModals();

    const cps = LIVE_STATE.rows.filter(r => r.codigo_registro === 'RC.PD.01');
    const pendCount = cps.filter(r => !isApproved(r)).length;
    const apprCount = cps.filter(r => isApproved(r)).length;
    let totSacos = 0, totNeto = 0, totCajas = 0;
    cps.forEach(r => {
      const m = (r.datos_payload && r.datos_payload.resumen) || {};
      totSacos += Number(m.totalSacos) || 0;
      totNeto += Number(r.kilos_salida ?? m.pesoNeto) || 0;
      totCajas += Number(m.totalCajas ?? r.total_cajas) || 0;
    });

    const roleCfg = ROLE_CONFIG[LIVE_STATE.previewRole] || ROLE_CONFIG.ADMIN;
    const catProd = LIVE_STATE.catalogo.filter(c => c.modulo === 'PRODUCCION');
    const catCal = LIVE_STATE.catalogo.filter(c => c.modulo === 'CALIDAD');
    const catPpr = LIVE_STATE.catalogo.filter(c => c.modulo === 'PPR');

    const roleButtons = Object.keys(ROLE_CONFIG).map(k =>
      `<button type="button" class="lv-role-pill ${LIVE_STATE.previewRole === k ? 'active' : ''}" onclick="window.INGAMA_LIVE.setRole('${k}')">${ROLE_CONFIG[k].label}</button>`
    ).join('');

    const allTabsMeta = [
      { id: 'mapa', label: '🗺️ Mapa FSSC 2027 (Cláusulas)' },
      { id: 'aprobaciones', label: `✍️ Autorizaciones Firma 2 (${pendCount} pend.)` },
      { id: 'recepcion', label: '📦 Recepción 2027 (RC.PD.02)' },
      { id: 'trazabilidad', label: '🏭 Flujo & Trazabilidad' },
      { id: 'rrhh', label: '👥 RRHH & Cultura' },
    ];
    const tabsHtml = allTabsMeta
      .filter(t => roleCfg.tabs.includes(t.id))
      .map(t => `<button type="button" class="lv-subtab ${LIVE_STATE.subtab === t.id ? 'active' : ''}" onclick="window.INGAMA_LIVE.setSubtab('${t.id}')">${t.label}</button>`)
      .join('');

    let bodyHtml = '';
    if (LIVE_STATE.subtab === 'mapa') bodyHtml = renderMapaFsscTab(cps, pendCount, apprCount, totNeto, totCajas, catProd, catCal, catPpr, roleCfg);
    else if (LIVE_STATE.subtab === 'aprobaciones') bodyHtml = renderAprobacionesTab(cps, roleCfg);
    else if (LIVE_STATE.subtab === 'recepcion') bodyHtml = renderRecepcionTab(cps);
    else if (LIVE_STATE.subtab === 'trazabilidad') bodyHtml = renderTrazabilidadTab();
    else if (LIVE_STATE.subtab === 'rrhh') bodyHtml = renderRrhhTab(catPpr);

    container.innerHTML = `
      <div class="lv-wrap">
        <div class="lv-hero">
          <div class="lv-hero-left">
            <img src="/icon-192.png" alt="INGAMA" class="lv-hero-logo">
            <div>
              <div class="lv-live-pill"><span class="lv-live-dot"></span> SUPABASE EN VIVO 2027 · SIN SCRAPERS</div>
              <h2>Centro de Control SGIA — INGAMA 2027</h2>
              <p>Estructura FSSC 22000 v6 por cláusulas · Doble Firma sincronizada a Drive · Última sync: ${fmtTimeNow(LIVE_STATE.lastSyncAt)}</p>
            </div>
          </div>
          <div class="lv-actions">
            <button type="button" class="lv-btn lv-btn-primary" onclick="window.INGAMA_LIVE.reload(false)">🔄 Actualizar en Vivo</button>
          </div>
        </div>

        <div class="lv-rolebar">
          <div class="lv-role-row">
            <span style="font-size:12px; font-weight:800; color:var(--ink2,#64748B); margin-right:2px;">👁️ Vista por Perfil:</span>
            ${roleButtons}
          </div>
          <div class="lv-role-desc">
            <span><b>${esc(roleCfg.label)}:</b> ${esc(roleCfg.desc)}</span>
            <span class="lv-chip blue">${esc(roleCfg.badge)}</span>
          </div>
        </div>

        <div class="lv-kpis">
          <div class="lv-kpi">
            <div class="lv-kpi-bar" style="background:linear-gradient(90deg,#0A2463,#2563EB);"></div>
            <div class="lv-kpi-lbl">CPs Recibidos 2027 (RC.PD.01)</div>
            <div class="lv-kpi-val">${cps.length}</div>
            <div class="lv-kpi-sub">${totSacos} sacos registrados en planta</div>
          </div>
          <div class="lv-kpi">
            <div class="lv-kpi-bar" style="background:linear-gradient(90deg,#0D9488,#10B981);"></div>
            <div class="lv-kpi-lbl">Peso Neto Recibido</div>
            <div class="lv-kpi-val">${fmtNum(totNeto, 1)} kg</div>
            <div class="lv-kpi-sub">${fmtNum(totCajas, 1)} cajas equivalentes</div>
          </div>
          <div class="lv-kpi">
            <div class="lv-kpi-bar" style="background:linear-gradient(90deg,#D97706,#F59E0B);"></div>
            <div class="lv-kpi-lbl">Autorización Firma 2</div>
            <div class="lv-kpi-val" style="color:${pendCount > 0 ? '#D97706' : '#16A34A'};">${pendCount} pend. / ${apprCount} ok</div>
            <div class="lv-kpi-sub">${pendCount > 0 ? 'Esperando firma de Seguimiento' : 'Todo autorizado con doble firma'}</div>
          </div>
          <div class="lv-kpi">
            <div class="lv-kpi-bar" style="background:linear-gradient(90deg,#7C3AED,#A855F7);"></div>
            <div class="lv-kpi-lbl">Catálogo SGIA 2027 (Supabase)</div>
            <div class="lv-kpi-val">${LIVE_STATE.catalogo.length} reg.</div>
            <div class="lv-kpi-sub">${catProd.length} Prod. · ${catCal.length} Calidad · ${catPpr.length} PPR</div>
          </div>
        </div>

        <div class="lv-subtabs">${tabsHtml}</div>

        ${bodyHtml}
      </div>
    `;
  }

  function renderMapaFsscTab(cps, pendCount, apprCount, totNeto, totCajas, catProd, catCal, catPpr, roleCfg) {
    const show = (p) => roleCfg.pillars.includes(p);

    const pillarsHtml = `
      <div class="lv-pillar-grid">
        ${show('produccion') ? `
        <div class="lv-pillar live">
          <div class="lv-pillar-top">
            <div>
              <div class="lv-pillar-code">CLÁUSULA §8.5 · OPERACIÓN DE PLANTA</div>
              <div class="lv-pillar-title">🏭 Producción y Trazabilidad (RC.PD)</div>
            </div>
            <span class="lv-chip ok">🟢 EN VIVO</span>
          </div>
          <div class="lv-pillar-desc">Recepción de materia prima (RC.PD.01), consolidado por lote (RC.PD.02), pre-limpieza (03), secado (04), descascarado (05) y almacén/kardex (07) directo desde Supabase.</div>
          <div class="lv-pillar-metrics">
            <span class="lv-chip blue">${cps.length} CPs</span>
            <span class="lv-chip ok">${fmtNum(totNeto, 1)} kg netos</span>
            <span class="lv-chip ${pendCount > 0 ? 'warn' : 'ok'}">${pendCount} pend. Firma 2</span>
          </div>
          <div class="lv-pillar-foot">
            ${roleCfg.tabs.includes('aprobaciones') ? `<button type="button" class="lv-btn lv-btn-primary" onclick="window.INGAMA_LIVE.setSubtab('aprobaciones')">✍️ Autorizaciones (${pendCount})</button>` : ''}
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.setSubtab('recepcion')">📦 Ver RC.PD.02</button>
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.setSubtab('trazabilidad')">🏭 Balance Lotes</button>
          </div>
        </div>` : ''}

        ${show('calidad') ? `
        <div class="lv-pillar ready">
          <div class="lv-pillar-top">
            <div>
              <div class="lv-pillar-code">CLÁUSULA §8.5.4 · INOCUIDAD & PCC/PPRO</div>
              <div class="lv-pillar-title">🔬 Control de Calidad y HACCP (RC.CC)</div>
            </div>
            <span class="lv-chip blue">🟡 ${catCal.length} EN CATÁLOGO</span>
          </div>
          <div class="lv-pillar-desc">Los ${catCal.length || 14} registros oficiales RC.CC ya están creados en Google Drive 2027 y catalogados en Supabase. Listos para encender captura en planta y tendencias en vivo.</div>
          <div class="lv-pillar-metrics">
            <span class="lv-chip blue">${catCal.length} registros RC.CC</span>
            <span class="lv-chip">HACCP / PCCs</span>
            <span class="lv-chip">Salidas No Conformes</span>
          </div>
          <div class="lv-pillar-foot">
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.goView('haccp')">🛡️ Plan HACCP</button>
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.goView('ncs')">⚠️ No Conformes</button>
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.goView('tendencias')">📈 Tendencias</button>
          </div>
        </div>` : ''}

        ${show('rrhh') ? `
        <div class="lv-pillar rrhh">
          <div class="lv-pillar-top">
            <div>
              <div class="lv-pillar-code">CLÁUSULA §7.2 · §8.2.4 j · FSSC 2.5.8</div>
              <div class="lv-pillar-title">👥 Recursos Humanos y Cultura</div>
            </div>
            <span class="lv-chip purple">✨ PERFIL RRHH</span>
          </div>
          <div class="lv-pillar-desc">Higiene del personal y uso de EPP, capacitaciones BPM/HACCP, control de carnets sanitarios, salud del personal y evaluación de Cultura de Inocuidad Alimentaria.</div>
          <div class="lv-pillar-metrics">
            <span class="lv-chip purple">Higiene & EPP</span>
            <span class="lv-chip purple">Capacitaciones</span>
            <span class="lv-chip purple">Carnets Sanitarios</span>
          </div>
          <div class="lv-pillar-foot">
            ${roleCfg.tabs.includes('rrhh') ? `<button type="button" class="lv-btn lv-btn-navy" onclick="window.INGAMA_LIVE.setSubtab('rrhh')">👥 Abrir Espacio RRHH</button>` : ''}
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.goView('cultura')">✨ Cultura de Inocuidad</button>
          </div>
        </div>` : ''}

        ${show('fssc') ? `
        <div class="lv-pillar ready">
          <div class="lv-pillar-top">
            <div>
              <div class="lv-pillar-code">CLÁUSULAS §9–§10 · FSSC 22000 v6</div>
              <div class="lv-pillar-title">🛡️ Requisitos FSSC v6 y Mejora Continua</div>
            </div>
            <span class="lv-chip blue">📋 AUDITORÍA</span>
          </div>
          <div class="lv-pillar-desc">Defensa Alimentaria, Fraude Alimentario, Gestión de Desperdicios, Auditorías Internas, Acciones Correctivas (CAPA), Cláusulas ISO 22000 y Revisión por la Dirección.</div>
          <div class="lv-pillar-metrics">
            <span class="lv-chip">Defensa & Fraude</span>
            <span class="lv-chip">Auditorías</span>
            <span class="lv-chip">Revisión Dirección</span>
          </div>
          <div class="lv-pillar-foot">
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.goFssc('defensa_fraude','sb-reqs-defensa')">🔒 Defensa/Fraude</button>
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.goFssc('auditorias','sb-mejora-auditorias')">📋 Auditorías</button>
            <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.goFssc('desempeno','sb-mejora-desempeno')">📊 Rev. Dirección</button>
          </div>
        </div>` : ''}
      </div>
    `;

    const pprGridHtml = show('ppr') ? `
      <div class="lv-card">
        <div class="lv-sec-hdr">
          <div class="lv-sec-title">🏗️ Programas de Prerrequisitos 2027 — ISO/TS 22002-1 (§8.2.4 a–k)</div>
          <span class="lv-chip blue">11 Cláusulas configuradas en Drive 2027</span>
        </div>
        <div class="lv-mini-grid">
          ${PPR_CLAUSES_OFFICIAL.map(p => {
            const linked = catPpr.filter(c => String(c.subcarpeta_drive || '').toLowerCase().includes(p.key.toLowerCase()));
            return `
              <div class="lv-mini-card" onclick="window.INGAMA_LIVE.goPpr('${p.filter}','${p.btn}')">
                <div class="lv-mini-card-top">
                  <span style="font-size:11px; font-weight:800; color:#0A2463; font-family:'JetBrains Mono',monospace;">${p.icon} ${p.code}</span>
                  <span class="lv-chip ${linked.length ? 'ok' : ''}">${linked.length ? `${linked.length} reg.` : 'Listo'}</span>
                </div>
                <div class="lv-mini-title">${esc(p.title)}</div>
                <div class="lv-mini-sub">Responsable: ${esc(p.owner)}</div>
              </div>
            `;
          }).join('')}
        </div>
      </div>
    ` : '';

    const calGridHtml = (show('calidad') && catCal.length) ? `
      <div class="lv-card">
        <div class="lv-sec-hdr">
          <div class="lv-sec-title">🔬 Catálogo Oficial de Calidad 2027 en Supabase (${catCal.length} Registros RC.CC)</div>
          <span class="lv-chip">Se encenderán en vivo al activar captura Calidad</span>
        </div>
        <div class="lv-mini-grid">
          ${catCal.map(c => {
            const count = LIVE_STATE.rows.filter(r => r.codigo_registro === c.codigo_registro).length;
            return `
              <div class="lv-mini-card" onclick="window.INGAMA_LIVE.goView('tendencias')">
                <div class="lv-mini-card-top">
                  <span style="font-size:11.5px; font-weight:800; color:#047857; font-family:'JetBrains Mono',monospace;">${esc(c.codigo_registro)}</span>
                  <span class="lv-chip ${count > 0 ? 'ok' : ''}">${count > 0 ? `${count} en vivo` : 'En espera'}</span>
                </div>
                <div class="lv-mini-title">${esc(c.nombre)}</div>
                <div class="lv-mini-sub">Carpeta Drive 2027 conectada</div>
              </div>
            `;
          }).join('')}
        </div>
      </div>
    ` : '';

    return pillarsHtml + pprGridHtml + calGridHtml;
  }

  function renderRrhhTab(catPpr) {
    const rrhhCards = [
      {
        code: '§8.2.4 j · PPR Higiene',
        icon: '🧤',
        title: 'Higiene del Personal, Indumentaria y EPP',
        desc: 'Control diario de ingreso a planta: lavado de manos, cofia, barbijo, botas, uñas cortas, ausencia de joyas y estado de salud del personal operativo.',
        status: 'Listo para activar en App Planta',
        actionLbl: 'Abrir PPR 8.2.4 j',
        actionJs: "window.INGAMA_LIVE.goPpr('ppr09','sb-ppr09')",
      },
      {
        code: 'FSSC 2.5.8 · Cultura',
        icon: '✨',
        title: 'Cultura de Inocuidad Alimentaria',
        desc: 'Seguimiento del plan de cultura de inocuidad, comunicación interna, encuestas al personal, liderazgo y objetivos medibles de compromiso en planta.',
        status: 'Módulo disponible',
        actionLbl: 'Ver Cultura de Inocuidad',
        actionJs: "window.INGAMA_LIVE.goView('cultura')",
      },
      {
        code: '§7.2 · Competencia',
        icon: '🎓',
        title: 'Capacitaciones BPM, POES y HACCP',
        desc: 'Registro de asistencias, evaluaciones de eficacia, inducción de personal nuevo de zafra y cronograma anual de formación FSSC 22000 v6.',
        status: 'Próximo módulo 2027',
        actionLbl: 'Ver Cláusulas ISO 22000',
        actionJs: "window.INGAMA_LIVE.goView('clausulas')",
      },
      {
        code: '§8.2.4 j · Salud',
        icon: '🩺',
        title: 'Carnets Sanitarios y Control Médico',
        desc: 'Control de vigencia de carnets sanitarios de operarios, fechas de vencimiento y alertas preventivas para renovación antes de auditorías.',
        status: 'Próximo módulo 2027',
        actionLbl: 'Ver Requisitos FSSC',
        actionJs: "window.INGAMA_LIVE.goView('reqs')",
      },
    ];

    return `
      <div class="lv-card" style="border-top:4px solid #7C3AED;">
        <div class="lv-sec-hdr">
          <div class="lv-sec-title">👥 Espacio de Recursos Humanos (RRHH) — FSSC 22000 v6</div>
          <span class="lv-chip purple">Gestión Humana & Cultura de Inocuidad</span>
        </div>
        <p style="margin:0 0 14px; font-size:13px; color:var(--ink2,#475569);">
          Este perfil concentra únicamente los controles de personas, higiene, capacitación y cultura de inocuidad. A medida que carguemos los registros de RRHH en Supabase 2027, los indicadores se llenarán en tiempo real (sin datos inventados).
        </p>
        <div class="lv-pillar-grid">
          ${rrhhCards.map(c => `
            <div class="lv-pillar rrhh">
              <div class="lv-pillar-top">
                <div>
                  <div class="lv-pillar-code">${esc(c.code)}</div>
                  <div class="lv-pillar-title">${c.icon} ${esc(c.title)}</div>
                </div>
                <span class="lv-chip purple">${esc(c.status)}</span>
              </div>
              <div class="lv-pillar-desc">${esc(c.desc)}</div>
              <div class="lv-pillar-foot">
                <button type="button" class="lv-btn lv-btn-outline" onclick="${c.actionJs}">${esc(c.actionLbl)} ➔</button>
              </div>
            </div>
          `).join('')}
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
          <button type="button" class="lv-role-pill ${LIVE_STATE.filterStatus === 'PENDIENTE' ? 'active' : ''}" onclick="window.INGAMA_LIVE.setFilter('PENDIENTE')">⏳ Pendientes (${cps.filter(r => !isApproved(r)).length})</button>
          <button type="button" class="lv-role-pill ${LIVE_STATE.filterStatus === 'APROBADO' ? 'active' : ''}" onclick="window.INGAMA_LIVE.setFilter('APROBADO')">✅ Aprobados (${cps.filter(r => isApproved(r)).length})</button>
          <button type="button" class="lv-role-pill ${LIVE_STATE.filterStatus === 'TODOS' ? 'active' : ''}" onclick="window.INGAMA_LIVE.setFilter('TODOS')">📋 Todos (${cps.length})</button>
        </div>
        ${!roleCfg.canApprove ? '<span class="lv-chip warn">🔒 Modo solo lectura para este perfil</span>' : ''}
      </div>
    `;

    if (!filtered.length) {
      return `<div class="lv-card">${filterBar}<div style="padding:26px; text-align:center; color:#64748B;">No hay registros en este filtro.</div></div>`;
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
        : '<span class="lv-chip warn">⏳ Falta Firma 2</span>';

      return `
        <div class="lv-cp-item">
          <div style="min-width:260px; flex:1;">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
              <strong style="font-size:15px; color:#1D4ED8; font-family:'JetBrains Mono',monospace;">CP ${esc(dp.cp_numero || r.planilla)}</strong>
              <span class="lv-chip blue">${fmtDateLatam(dp.fecha_recepcion || r.fecha_registro)}</span>
              <span class="lv-chip ${approved ? 'ok' : 'warn'}">${approved ? '✅ Aprobado (Doble Firma)' : '⏳ Pendiente Seguimiento'}</span>
              <span class="lv-chip ${r.estado_drive === 'SINCRONIZADO' ? 'ok' : 'warn'}">${r.estado_drive === 'SINCRONIZADO' ? '☁️ Drive OK' : '⏳ Drive'}</span>
            </div>
            <div style="font-size:13px; margin-top:6px; color:var(--ink,#0F172A);">
              <b>Proveedor:</b> ${esc(dp.proveedor || '—')} · <b>Lote Prov.:</b> ${esc(dp.lote_proveedor || 'Sin asignar')} · <b>Traz.:</b> ${esc(dp.lote_trazabilidad || '—')}
            </div>
            <div style="font-size:12.5px; margin-top:4px; color:var(--ink2,#475569); font-family:'JetBrains Mono',monospace;">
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
        </div>
      `;
    }).join('');

    return `<div class="lv-card">${filterBar}${items}</div>`;
  }

  function renderRecepcionTab(cps) {
    const q = (LIVE_STATE.searchQuery || '').trim().toLowerCase();
    const list = cps.filter(r => {
      if (!q) return true;
      const dp = r.datos_payload || {};
      return `${dp.cp_numero || r.planilla} ${dp.proveedor || ''} ${dp.lote_proveedor || ''} ${dp.lote_trazabilidad || ''} ${dp.municipio || ''} ${dp.cfo || ''}`.toLowerCase().includes(q);
    });

    // Resumen por proveedor (en vivo)
    const byProv = new Map();
    list.forEach(r => {
      const dp = r.datos_payload || {};
      const m = dp.resumen || {};
      const prov = (dp.proveedor || 'Sin proveedor').trim() || 'Sin proveedor';
      if (!byProv.has(prov)) byProv.set(prov, { prov, cps: 0, sacos: 0, neto: 0, cajas: 0 });
      const g = byProv.get(prov);
      g.cps++;
      g.sacos += Number(m.totalSacos) || 0;
      g.neto += Number(r.kilos_salida ?? m.pesoNeto) || 0;
      g.cajas += Number(m.totalCajas ?? r.total_cajas) || 0;
    });

    const provStrip = Array.from(byProv.values()).map(g => `
      <div class="lv-mini-card" onclick="window.INGAMA_LIVE.setSearch('${esc(g.prov === 'Sin proveedor' ? '' : g.prov)}')">
        <div class="lv-mini-card-top">
          <span class="lv-mini-title">🤝 ${esc(g.prov)}</span>
          <span class="lv-chip blue">${g.cps} CP${g.cps === 1 ? '' : 's'}</span>
        </div>
        <div class="lv-mini-sub" style="font-family:'JetBrains Mono',monospace;">
          ${g.sacos} sacos · <b>${fmtNum(g.neto, 1)} kg</b> · ${fmtNum(g.cajas, 1)} cajas
        </div>
      </div>
    `).join('');

    let sSc = 0, sNt = 0, sCj = 0;
    const rowsHtml = list.map(r => {
      const dp = r.datos_payload || {};
      const m = dp.resumen || {};
      const sc = Number(m.totalSacos) || 0;
      const nt = Number(r.kilos_salida ?? m.pesoNeto) || 0;
      const pc = Number(m.pesoCaja) || 22.6;
      const cj = Number(m.totalCajas ?? r.total_cajas) || 0;
      sSc += sc; sNt += nt; sCj += cj;
      return `
        <tr style="cursor:pointer;" onclick="window.INGAMA_LIVE.openPreview('${r.id}')" title="Clic para ver planilla completa">
          <td>${fmtDateLatam(dp.fecha_recepcion || r.fecha_registro)}</td>
          <td class="lv-num">${esc(dp.guia_transporte || '')}</td>
          <td>${esc(dp.proveedor || '')}</td>
          <td><b>${esc(dp.lote_proveedor || '')}</b></td>
          <td>${esc(dp.lote_trazabilidad || '')}</td>
          <td>${esc(dp.municipio || '')}</td>
          <td class="lv-num"><b>${esc(dp.cp_numero || r.planilla)}</b></td>
          <td class="lv-num">${sc}</td>
          <td class="lv-num"><b>${fmtNum(nt, 1)}</b></td>
          <td class="lv-num">${fmtNum(pc, 1)}</td>
          <td class="lv-num"><b>${fmtNum(cj, 1)}</b></td>
          <td>${esc(dp.cfo || '')}</td>
          <td>${isApproved(r) ? '<span class="lv-chip ok">✅ Aprobado</span>' : '<span class="lv-chip warn">⏳ Pend.</span>'}</td>
        </tr>`;
    }).join('');

    return `
      ${provStrip ? `<div class="lv-card"><div class="lv-sec-hdr"><div class="lv-sec-title">🤝 Resumen por Proveedor 2027 (Clic para filtrar)</div>${q ? `<button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.setSearch('')">✕ Limpiar filtro</button>` : ''}</div><div class="lv-mini-grid">${provStrip}</div></div>` : ''}
      <div class="lv-card">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:12px;">
          <strong style="font-size:15px;">📦 Resumen de Recepción 2027 (Formato Oficial RC.PD.02)</strong>
          <input type="text" value="${esc(LIVE_STATE.searchQuery)}" oninput="window.INGAMA_LIVE.setSearch(this.value)" placeholder="🔍 Buscar proveedor, lote, CP o CFO..." style="padding:8px 12px; border:1.5px solid var(--border,#CBD5E1); border-radius:9px; font-size:13px; min-width:250px; background:var(--panel,#fff); color:var(--ink,#0F172A);">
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
                <td colspan="7">TOTAL (${list.length} CPs)</td>
                <td class="lv-num">${sSc}</td>
                <td class="lv-num">${fmtNum(sNt, 1)}</td>
                <td></td>
                <td class="lv-num">${fmtNum(sCj, 1)}</td>
                <td colspan="2"></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    `;
  }

  function renderTrazabilidadTab() {
    const byLot = new Map();
    LIVE_STATE.rows.forEach(r => {
      const dp = r.datos_payload || {};
      const lp = String(dp.lote_proveedor || r.drive_tab_name || 'SIN LOTE').trim() || 'SIN LOTE';
      if (!byLot.has(lp)) {
        byLot.set(lp, { lp, lt: dp.lote_trazabilidad || '', pd01: 0, pd03: 0, pd04: 0, pd05: 0, pd07In: 0, pd07Out: 0, cps: 0 });
      }
      const g = byLot.get(lp);
      if (!g.lt && dp.lote_trazabilidad) g.lt = dp.lote_trazabilidad;
      const c = r.codigo_registro;
      if (c === 'RC.PD.01') { g.cps++; g.pd01 += Number(r.kilos_salida) || 0; }
      else if (c === 'RC.PD.03') g.pd03 += Number(r.kilos_salida) || 0;
      else if (c === 'RC.PD.04') g.pd04 += Number(r.kilos_salida) || 0;
      else if (c === 'RC.PD.05') g.pd05 += Number(r.kilos_salida) || 0;
      else if (c === 'RC.PD.07') { g.pd07In += Number(r.kilos_entrada) || 0; g.pd07Out += Number(r.kilos_salida) || 0; }
    });

    const rowsHtml = Array.from(byLot.values()).map(g => `
      <tr>
        <td><b>${esc(g.lp)}</b></td>
        <td>${esc(g.lt || '—')}</td>
        <td class="lv-num">${g.cps}</td>
        <td class="lv-num"><b>${fmtNum(g.pd01, 1)} kg</b></td>
        <td class="lv-num">${g.pd03 ? `${fmtNum(g.pd03, 1)} kg` : '—'}</td>
        <td class="lv-num">${g.pd04 ? `${fmtNum(g.pd04, 1)} kg` : '—'}</td>
        <td class="lv-num">${g.pd05 ? `${fmtNum(g.pd05, 1)} kg` : '—'}</td>
        <td class="lv-num">${(g.pd07In || g.pd07Out) ? `${fmtNum(g.pd07In - g.pd07Out, 1)} kg` : '—'}</td>
      </tr>
    `).join('');

    return `
      <div class="lv-card">
        <div class="lv-sec-hdr">
          <div class="lv-sec-title">🏭 Balance de Masa por Lote 2027 (En Vivo desde Supabase)</div>
          <span class="lv-chip ok">Cero datos simulados</span>
        </div>
        <div class="lv-table-wrap">
          <table class="lv-table">
            <thead>
              <tr>
                <th>Lote Proveedor</th><th>Lote Trazabilidad</th><th class="lv-num">CPs</th>
                <th class="lv-num">RC.PD.01 Recepción</th><th class="lv-num">RC.PD.03 Pre-Limpieza</th>
                <th class="lv-num">RC.PD.04 Secado</th><th class="lv-num">RC.PD.05 Descascarado</th>
                <th class="lv-num">RC.PD.07 Saldo Almacén</th>
              </tr>
            </thead>
            <tbody>
              ${rowsHtml || '<tr><td colspan="8" style="text-align:center; padding:18px; color:#64748B;">Aún no hay lotes cargados en 2027</td></tr>'}
            </tbody>
          </table>
        </div>
      </div>
    `;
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
        <tr style="background:#E8F0FE; font-weight:800;">
          <td colspan="2">Total Sacos: ${m.totalSacos ?? 0}</td>
          <td colspan="2">Bruto: ${fmtNum(m.pesoBruto ?? r.kilos_entrada, 1)} kg</td>
          <td colspan="2">Desc.: ${fmtNum(m.totalDesc ?? r.merma_kg, 1)} kg</td>
          <td colspan="2">Neto: ${fmtNum(m.pesoNeto ?? r.kilos_salida, 1)} kg</td>
          <td>Cajas: ${fmtNum(m.totalCajas ?? r.total_cajas, 2)}</td>
        </tr>
      </table>
    `;

    document.getElementById('lvPreviewFooter').innerHTML = `
      <button type="button" class="lv-btn lv-btn-outline" onclick="window.INGAMA_LIVE.closePreview()">Cerrar</button>
      ${roleCfg.canApprove ? `<button type="button" class="lv-btn lv-btn-primary" onclick="window.INGAMA_LIVE.closePreview(); window.INGAMA_LIVE.openSignModal('${r.id}')">✍️ ${isApproved(r) ? 'Actualizar Firma 2' : 'Autorizar y Firmar (Firma 2)'}</button>` : ''}
    `;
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
      <b>Proveedor:</b> ${esc(dp.proveedor || '—')} · <b>Peso Neto:</b> ${fmtNum(r.kilos_salida ?? m.pesoNeto, 1)} kg · <b>Cajas:</b> ${fmtNum(m.totalCajas ?? r.total_cajas, 1)}
    `;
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
            spreadsheet_id: SHEET_IDS_2027[r.codigo_registro] || null,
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
      btn.textContent = '✅ Autorizar y Enviar a Drive';
    }
  }

  // ── SERVICE WORKER (instalación nativa en la barra de direcciones del navegador) ──
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('/sw.js').catch(() => {});
    });
  }

  window.INGAMA_LIVE = {
    load: loadLive2027,
    reload: loadLive2027,
    setSubtab: (t) => { LIVE_STATE.subtab = t; renderLive2027(); },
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
