const SB_URL = 'https://wqyxlhiqicsfvbhecgwe.supabase.co';
const SB_KEY = 'sb_publishable_4lzI3NeyroWviQhOd0LHLQ_p766xPH1';
const DRIVE_WEBHOOK_URL = 'https://script.google.com/macros/s/AKfycbx-POwDRIlSIvSkfbf3Eej9ZWYcGCG3wB5m1wGa126hfSFHb71Wnnd0PnqH3YjdQzgzQQ/exec';
const DRIVE_SECRET_TOKEN = 'INGAMA-DRIVE-2026';
const DRIVE_SHEET_IDS_2027 = {
  'RC.PD.01': '1Te0Y_BDVk7TeBhW84HIocVK7potDeAD65TAiOiyPykU',
  'RC.PD.02': '1_BuyFsNwZBmGhBY9XzIkfOFTKc2ZsQKaY0kiNkJ4feA',
  'RC.PD.03': '1MHFf_S64MDX3ESzyv1UFwDOWK1SfIHxHKXrAQvaTZ9Q',
  'RC.PD.04': '1IaWUVrat-NDpfNCa1KNiebrxeRdOPHoD6bKqsKg7-vg',
  'RC.PD.05': '1lVguGljb-e1ighSVayAx77yfjol6vy1qP1vkizpGLIc',
  'RC.PD.07': '1z-tkPzDyZ5HG0N3dKcpTmXOj3wPQdxO2ZGzDuPYSX0E',
  'RC.CC.1.1': '1Z-DgejXI5w9i_tgGCCdYuLgD5UnjdIhG6ka5wh7DVtI',
  'RC.CC.14': '1a7PhFGAEd4eVlr8GhBCRXhQ6U3Ibt4q05SO52eHaP-0',
  'RC.CC.17': '1c5lq72y6R7k2LAXEi2uahjJ9Ep_hVAYG_vIrihW_rhg',
};
function getDriveSheetId(codigo) {
  const cat = (STATE.catalogo || []).find(c => c.codigo_registro === codigo);
  if (cat && cat.drive_spreadsheet_id) return String(cat.drive_spreadsheet_id).trim();
  return DRIVE_SHEET_IDS_2027[codigo] || null;
}
const LOTE_BASED_REGS = ['RC.PD.03', 'RC.PD.04', 'RC.PD.05', 'RC.PD.06', 'RC.PD.07', 'RC.CC.1.1', 'RC.CC.14', 'RC.CC.17'];
const SESSION_KEY = 'ingama_planta_user_v1';
const SHARED_HEADER_KEY = 'ingama_shared_lote_hdr_v1';
const CP_HEADER_DRAFT_KEY = 'ingama_cp_hdr_draft_v1';
const SAVED_FIRMA_KEY = 'ingama_saved_firma_v1';
const OFFLINE_QUEUE_KEY = 'ingama_offline_queue_v1';
const LAST_REG_KEY = 'ingama_last_reg_v1';

async function sbFetch(path, options = {}) {
  const headers = {
    'apikey': SB_KEY,
    'Authorization': `Bearer ${SB_KEY}`,
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  };
  const res = await fetch(`${SB_URL}/rest/v1/${path}`, { ...options, headers });
  const text = await res.text();
  if (!res.ok) throw new Error(text || `HTTP ${res.status}`);
  if (!text || res.status === 204) return null;
  try { return JSON.parse(text); } catch { return null; }
}

const CALIBRES_5 = [
  { key: 'large', label: 'LARGE' },
  { key: 'medium', label: 'MEDIUM' },
  { key: 'mezclada', label: 'MEZCLADA' },
  { key: 'midget', label: 'MIDGET' },
  { key: 'tiny', label: 'TINY' },
];
const CALIBRES_4 = [
  { key: 'large', label: 'LARGE' },
  { key: 'medium', label: 'MEDIUM' },
  { key: 'midget', label: 'MIDGET' },
  { key: 'tiny', label: 'TINY' },
];

const STATE = {
  user: null,
  catalogo: [],
  selectedReg: null,
  activeView: 'REG', // 'REG' | 'TRAZ'
  // RC.PD.01
  cpTipos: ['CONVENCIONAL'],
  cpTipo: 'CONVENCIONAL',
  editingCpId: null,
  cpChecks: { fisicos: true, quimicos: true, biologicos: true, estado_transporte: true, etiqueta_docs: true, cumple_mp: true },
  pesadas: [],
  recentCps: [],
  openCpGroups: new Set(),
  previewCpObj: null,
  // RC.PD.02, 03, 04, 05, 07 rows del lote actual y edición en vivo
  loteRows: [],
  pd02Cps: [],
  pd02Groups: [],
  pd02SavedRows: [],
  pd02OpenGroups: new Set(),
  pd02ActiveGroupIdx: 0,
  pd01LotesList: [],
  editingRowId: null,
  editingRowReg: null,
  // RC.PD.05 estado de 3 cilindros
  activeCil: 1,
  cilData: { 1: {}, 2: {}, 3: {} },
  // RC.PD.07 y RC.CC.14 modos
  pd07Mode: 'INGRESO',
  cc14Mode: 'RECEPCION',
  cc11LotCps: [],
  // Trazabilidad
  trazLotes: [],
  // Firma digital obligatoria (Control en Planta; Seguimiento se autoriza luego en Dashboard)
  currentFirma: null,
  lastSessionFirma: null,
  firmaHasStroke: false,
  pendingSaveAfterSign: false,
  existingApprovalMeta: null,
  // Excel export actual
  excelExportHtml: '',
  excelExportFilename: 'Registro.xls',
  excelExportSheetName: 'Hoja1',
};

function resetCilData() {
  STATE.cilData = { 1: {}, 2: {}, 3: {} };
  [1, 2, 3].forEach(c => {
    CALIBRES_5.forEach(cal => {
      STATE.cilData[c][cal.key] = { peso: '', h_in: '', h_out: '' };
    });
  });
}
resetCilData();

function showToast(msg, isError = false) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'toast' + (isError ? ' error' : '');
  t.style.display = 'block';
  setTimeout(() => { t.style.display = 'none'; }, 3300);
}

function fmtNum(v, dec = 2) {
  if (v === null || v === undefined || v === '') return '—';
  const n = Number(v);
  if (Number.isNaN(n)) return String(v);
  return n.toLocaleString('es-BO', { minimumFractionDigits: dec, maximumFractionDigits: dec });
}

function todayISO() { return new Date().toISOString().slice(0, 10); }
function fmtDateLatam(str) {
  if (!str) return '—';
  const m = String(str).match(/^(\d{4})-(\d{2})-(\d{2})/);
  return m ? `${m[3]}/${m[2]}/${m[1]}` : String(str);
}
function cleanCpNum(v) {
  return String(v ?? '').trim().replace(/^P-/i, '');
}
function cleanGuiaNum(v) {
  const s = String(v ?? '').trim();
  if (!s) return '';
  return /^\d+$/.test(s) ? String(parseInt(s, 10)) : s;
}
function nextCpNumber(curr) {
  const num = parseInt(String(curr || '0').replace(/\D/g, ''), 10) || 0;
  return String(num + 1).padStart(6, '0');
}

// ── DRAWER ──
function openDrawer() {
  document.getElementById('drawerBackdrop').classList.add('open');
  document.getElementById('drawer').classList.add('open');
}
function closeDrawer() {
  document.getElementById('drawerBackdrop').classList.remove('open');
  document.getElementById('drawer').classList.remove('open');
}

// ── LOGIN / LOGOUT ──
async function doLogin(e) {
  e.preventDefault();
  const email = document.getElementById('loginEmail').value.trim();
  const codigo = document.getElementById('loginCodigo').value.trim();
  const errBox = document.getElementById('loginErr');
  const btn = document.getElementById('btnLogin');
  errBox.style.display = 'none';
  btn.disabled = true;
  btn.textContent = '⏳ Verificando...';
  try {
    const res = await sbFetch('rpc/login_planta', {
      method: 'POST',
      body: JSON.stringify({ p_email: email, p_codigo: codigo }),
    });
    if (!res || !res.ok) {
      errBox.textContent = (res && res.error) || 'Correo o código incorrecto.';
      errBox.style.display = 'block';
      return;
    }
    STATE.user = res;
    localStorage.setItem(SESSION_KEY, JSON.stringify(res));
    enterApp();
  } catch (err) {
    errBox.textContent = 'Error de conexión: ' + err.message;
    errBox.style.display = 'block';
  } finally {
    btn.disabled = false;
    btn.textContent = '🔐 Ingresar';
  }
}

function doLogout() {
  closeDrawer();
  localStorage.removeItem(SESSION_KEY);
  STATE.user = null;
  document.getElementById('appShell').classList.remove('visible');
  document.getElementById('loginScreen').style.display = 'flex';
  document.getElementById('loginCodigo').value = '';
}

async function enterApp() {
  document.getElementById('loginScreen').style.display = 'none';
  document.getElementById('appShell').classList.add('visible');
  document.getElementById('hdrUserSub').textContent = `${STATE.user.nombre} • ${STATE.user.area}`;
  document.getElementById('drawerUserName').textContent = STATE.user.nombre;
  document.getElementById('drawerUserEmail').textContent = STATE.user.email;

  const t = todayISO();
  ['cpFecha', 'pd03Fecha', 'pd04Fecha', 'pd05FechaIn', 'pd05FechaOut', 'pd07FechaIn', 'pd07FechaOut'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = t;
  });
  loadSharedHeaderLocal();
  loadCpHeaderDraft();
  ['cpRespControl', 'shRespControl', 'genRespControl'].forEach(id => {
    const el = document.getElementById(id);
    if (el && !el.value.trim() && STATE.user && STATE.user.nombre) el.value = STATE.user.nombre;
  });
  try {
    const savedSig = localStorage.getItem(SAVED_FIRMA_KEY);
    if (savedSig) {
      STATE.lastSessionFirma = savedSig;
      STATE.currentFirma = savedSig;
      cleanWhiteBgDataUrl(savedSig).then(clean => {
        if (!clean) return;
        STATE.lastSessionFirma = clean;
        if (STATE.currentFirma === savedSig) STATE.currentFirma = clean;
        try { localStorage.setItem(SAVED_FIRMA_KEY, clean); } catch (_) {}
      });
    }
  } catch (_) {}
  buildPd07OutCalibresInputs();
  updateOfflineBanner();
  syncOfflineQueue(false);

  try {
    if (STATE.user && STATE.user.email) {
      try {
        const fresh = await sbFetch('rpc/get_permisos_planta', {
          method: 'POST',
          body: JSON.stringify({ p_email: STATE.user.email }),
        });
        if (fresh && fresh.ok && Array.isArray(fresh.registros_permitidos)) {
          STATE.user = { ...STATE.user, ...fresh };
          localStorage.setItem(SESSION_KEY, JSON.stringify(STATE.user));
        }
      } catch (_) {}
    }
    const allCat = await sbFetch('catalogo_registros?select=*&activo=eq.true&order=modulo.asc,orden_flujo.asc');
    (allCat || []).forEach(c => {
      if (c.codigo_registro && c.drive_spreadsheet_id) {
        DRIVE_SHEET_IDS_2027[c.codigo_registro] = String(c.drive_spreadsheet_id).trim();
      }
    });
    const allowed = STATE.user.registros_permitidos || [];
    const isAll = allowed.includes('*');
    STATE.catalogo = (allCat || []).filter(c => isAll || allowed.includes(c.codigo_registro));
    renderDrawerList();
    if (STATE.catalogo.length) {
      let lastReg = '';
      try { lastReg = localStorage.getItem(LAST_REG_KEY) || ''; } catch (_) {}
      if (lastReg === '__TRAZ__') {
        openTrazabilidadView();
      } else if (lastReg && STATE.catalogo.some(c => c.codigo_registro === lastReg)) {
        selectRegistro(lastReg);
      } else {
        selectRegistro(STATE.catalogo[0].codigo_registro);
      }
    }
  } catch (err) {
    showToast('Error cargando catálogo: ' + err.message, true);
  }
}

function renderDrawerList() {
  const trazActive = STATE.activeView === 'TRAZ';
  const trazBtn = `
    <button type="button" class="drawer-item ${trazActive ? 'active' : ''}" style="border-left:4px solid var(--crimson); margin-bottom:10px;"
            onclick="openTrazabilidadView(); closeDrawer();">
      <div class="drawer-item-top">
        <span class="drawer-code">🔀 TRAZABILIDAD</span>
        <span class="chip green">EN VIVO</span>
      </div>
      <div class="drawer-name">Balance de Lotes (01 → 03 → 05 → 07) y Mermas</div>
    </button>`;
  const modOrder = ['PRODUCCION', 'CALIDAD', 'PPR', 'TRAZABILIDAD'];
  const modTitles = {
    PRODUCCION: '🏭 Producción (RC.PD)',
    CALIDAD: '🧪 Calidad (RC.CC)',
    PPR: '🛡️ Prerrequisitos (PPR 8.2.4)',
    TRAZABILIDAD: '🔗 Trazabilidad (RC.TR)',
  };
  const modsPresent = modOrder.filter(m => STATE.catalogo.some(c => c.modulo === m));
  const showHeaders = modsPresent.length > 1;
  const listHtml = modsPresent.map(mod => {
    const items = STATE.catalogo.filter(c => c.modulo === mod);
    const hdr = showHeaders ? `<div class="drawer-lbl" style="margin-top:12px;">${modTitles[mod] || mod}</div>` : '';
    return hdr + items.map(c => `
      <button type="button" class="drawer-item ${!trazActive && STATE.selectedReg && STATE.selectedReg.codigo_registro === c.codigo_registro ? 'active' : ''}"
              onclick="selectRegistro('${c.codigo_registro}'); closeDrawer();">
        <div class="drawer-item-top">
          <span class="drawer-code">${c.codigo_registro}</span>
          <span class="chip ${c.clasificacion === 'PPRO' ? 'warn' : (c.clasificacion === 'PCC' ? 'danger' : 'green')}">${c.clasificacion}</span>
        </div>
        <div class="drawer-name">${c.nombre}</div>
      </button>
    `).join('');
  }).join('');
  document.getElementById('drawerRegList').innerHTML = trazBtn + listHtml;
  renderBottomNav();
}

// ── Barra de acciones inferior: Guardar / Hoja Excel / Recientes (solo interfaz) ──
const SAVE_BTN_BY_REG = { 'RC.PD.01': 'btnGuardarCp', 'RC.PD.02': 'btnSavePd02', 'RC.PD.03': 'btnSavePd03', 'RC.PD.04': 'btnSavePd04', 'RC.PD.05': 'btnSavePd05', 'RC.PD.06': 'btnSavePd06', 'RC.PD.07': 'btnSavePd07', 'RC.CC.1.1': 'btnSaveCc11', 'RC.CC.14': 'btnSaveCc14', 'RC.CC.17': 'btnSaveCc17', '__GENERIC__': 'btnSaveGeneric' };

function openRecentSheet() {
  const code = STATE.selectedReg && STATE.selectedReg.codigo_registro;
  if (code === 'RC.PD.02') {
    const s2 = document.getElementById('recentPd02Sheet');
    if (s2) s2.classList.add('open');
    document.getElementById('recentBackdrop').classList.add('open');
    renderPd02SavedSheet();
    return;
  }
  document.getElementById('recentSheet').classList.add('open');
  document.getElementById('recentBackdrop').classList.add('open');
  loadRecentCps();
}
function closeRecentSheet() {
  ['recentSheet', 'recentPd02Sheet'].forEach(id => {
    const s = document.getElementById(id);
    if (s) s.classList.remove('open');
  });
  const b = document.getElementById('recentBackdrop');
  if (b) b.classList.remove('open');
}
function getSaveBtnForCode(code) {
  if (!code) return null;
  return document.getElementById(SAVE_BTN_BY_REG[code] || SAVE_BTN_BY_REG.__GENERIC__);
}
function actionBarSave() {
  const code = STATE.selectedReg && STATE.selectedReg.codigo_registro;
  const real = getSaveBtnForCode(code);
  if (real && !real.disabled) real.click();
}
function actionBarExcel() {
  const code = STATE.selectedReg && STATE.selectedReg.codigo_registro;
  if (code) openExcelPreview(code);
}

function renderBottomNav() {
  const nav = document.getElementById('bottomNav');
  if (!nav) return;
  const code = STATE.selectedReg && STATE.selectedReg.codigo_registro;
  const real = getSaveBtnForCode(code);
  if (STATE.activeView === 'TRAZ' || !real) {
    nav.style.display = 'none';
    closeRecentSheet();
    return;
  }
  nav.style.display = 'flex';
  if (code !== 'RC.PD.01' && code !== 'RC.PD.02') closeRecentSheet();
  const saveLbl = real.textContent.trim() || '💾 Guardar';
  const signed = Boolean(STATE.currentFirma);
  const showRec = (code === 'RC.PD.01' || code === 'RC.PD.02');
  const showSign = (code !== 'RC.PD.02' && code !== 'RC.PD.04' && code !== 'RC.CC.1.1');
  nav.innerHTML =
    (showRec ? `<button type="button" class="btn btn-outline ab-btn ab-small" onclick="openRecentSheet()">📁<span>Recientes</span></button>` : '') +
    `<button type="button" class="btn btn-outline ab-btn ab-small" onclick="actionBarExcel()">📊<span>Hoja</span></button>` +
    (showSign ? `<button type="button" class="btn btn-outline ab-btn ab-small ${signed ? 'ab-sign-ok' : 'ab-sign-req'}" onclick="openFirmaModal(false)">${signed ? '✅<span>Firmado</span>' : '✍️<span>Firmar*</span>'}</button>` : '') +
    `<button type="button" class="btn btn-primary ab-btn ab-main" ${real.disabled ? 'disabled' : ''} onclick="actionBarSave()">${saveLbl}</button>`;
}

// ── FIRMA DIGITAL TÁCTIL (OBLIGATORIA EN 01, 03, 05, 07) ──
function getCurrentSignerName() {
  const code = STATE.selectedReg && STATE.selectedReg.codigo_registro;
  if (code === 'RC.PD.01') {
    const v = (document.getElementById('cpRespControl').value || '').trim();
    if (v) return v;
  } else {
    const v = (document.getElementById('shRespControl').value || '').trim();
    if (v) return v;
  }
  return (STATE.user && STATE.user.nombre) || 'Responsable de Control';
}

function clearCurrentFirma() {
  // Mantiene automáticamente la firma guardada del encargado si existe (puede limpiarla/re-firmar tocando ✅ Firmado)
  STATE.currentFirma = STATE.lastSessionFirma || null;
  STATE.existingApprovalMeta = null;
  STATE.pendingSaveAfterSign = false;
  renderBottomNav();
}

function loadFirmaFromPayload(dp) {
  const d = dp || {};
  const rawSig = d.firma_control || STATE.lastSessionFirma || null;
  STATE.currentFirma = rawSig;
  if (rawSig) {
    cleanWhiteBgDataUrl(rawSig).then(clean => {
      if (clean && STATE.currentFirma === rawSig) STATE.currentFirma = clean;
    });
  }
  STATE.existingApprovalMeta = {
    estado_aprobacion: d.estado_aprobacion || 'PENDIENTE_SEGUIMIENTO',
    firma_seguimiento: d.firma_seguimiento || null,
    firma_seguimiento_por: d.firma_seguimiento_por || null,
    firma_seguimiento_fecha: d.firma_seguimiento_fecha || null,
  };
  renderBottomNav();
}

function buildFirmaMetadata() {
  const prev = STATE.existingApprovalMeta || {};
  return {
    firma_control: STATE.currentFirma || null,
    firma_control_por: getCurrentSignerName(),
    firma_control_fecha: new Date().toISOString(),
    estado_aprobacion: prev.estado_aprobacion || 'PENDIENTE_SEGUIMIENTO',
    firma_seguimiento: prev.firma_seguimiento || null,
    firma_seguimiento_por: prev.firma_seguimiento_por || null,
    firma_seguimiento_fecha: prev.firma_seguimiento_fecha || null,
  };
}

function requireFirmaBeforeSave() {
  if (STATE.currentFirma) return true;
  STATE.pendingSaveAfterSign = true;
  showToast('✍️ Firma obligatoria: firma abajo para confirmar el guardado', true);
  openFirmaModal(true);
  return false;
}

function openFirmaModal(autoSaveAfter = false) {
  if (!autoSaveAfter) STATE.pendingSaveAfterSign = false;
  document.getElementById('firmaSignerName').textContent = getCurrentSignerName();
  document.getElementById('btnConfirmFirma').textContent = STATE.pendingSaveAfterSign ? '✅ Firmar y Guardar Ahora' : '✅ Confirmar Firma';
  const reuseBtn = document.getElementById('btnReuseFirma');
  if (reuseBtn) reuseBtn.style.display = STATE.lastSessionFirma ? 'inline-flex' : 'none';
  document.getElementById('firmaModal').classList.add('open');
  setupFirmaCanvasSize();
  if (STATE.currentFirma) {
    drawDataUrlOnFirmaCanvas(STATE.currentFirma);
  } else {
    clearFirmaCanvas();
  }
}

function closeFirmaModal() {
  STATE.pendingSaveAfterSign = false;
  document.getElementById('firmaModal').classList.remove('open');
}

function setupFirmaCanvasSize() {
  const canvas = document.getElementById('firmaCanvas');
  if (!canvas) return;
  const rect = canvas.getBoundingClientRect();
  const w = Math.max(300, Math.round(rect.width || 420)) * 2;
  const h = 170 * 2;
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w;
    canvas.height = h;
  }
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.strokeStyle = '#0B1F5C';
  ctx.lineWidth = 4.2;
}

function clearFirmaCanvas() {
  const canvas = document.getElementById('firmaCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  STATE.firmaHasStroke = false;
}

function drawDataUrlOnFirmaCanvas(dataUrl) {
  const canvas = document.getElementById('firmaCanvas');
  if (!canvas || !dataUrl) return;
  const ctx = canvas.getContext('2d');
  const img = new Image();
  img.onload = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const pad = 20;
    const scale = Math.min((canvas.width - pad * 2) / img.width, (canvas.height - pad * 2) / img.height);
    const dw = img.width * scale, dh = img.height * scale;
    ctx.drawImage(img, (canvas.width - dw) / 2, (canvas.height - dh) / 2, dw, dh);
    STATE.firmaHasStroke = true;
  };
  img.src = dataUrl;
}

function reuseLastFirma() {
  if (!STATE.lastSessionFirma) return;
  drawDataUrlOnFirmaCanvas(STATE.lastSessionFirma);
}

function initFirmaCanvasEvents() {
  const canvas = document.getElementById('firmaCanvas');
  if (!canvas) return;
  let drawing = false;
  let pts = [];

  const getPos = (ev) => {
    const r = canvas.getBoundingClientRect();
    const t = (ev.touches && ev.touches[0]) || (ev.changedTouches && ev.changedTouches[0]) || ev;
    return {
      x: (t.clientX - r.left) * (canvas.width / (r.width || canvas.width)),
      y: (t.clientY - r.top) * (canvas.height / (r.height || canvas.height)),
    };
  };

  const start = (ev) => {
    ev.preventDefault();
    drawing = true;
    const p = getPos(ev);
    pts = [p];
    const ctx = canvas.getContext('2d');
    ctx.strokeStyle = '#0B1F5C';
    ctx.fillStyle = '#0B1F5C';
    ctx.lineWidth = 4.2;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    ctx.arc(p.x, p.y, 2.0, 0, Math.PI * 2);
    ctx.fill();
    STATE.firmaHasStroke = true;
  };

  const move = (ev) => {
    if (!drawing) return;
    ev.preventDefault();
    const p = getPos(ev);
    pts.push(p);
    const ctx = canvas.getContext('2d');
    ctx.strokeStyle = '#0B1F5C';
    ctx.lineWidth = 4.2;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    if (pts.length >= 3) {
      const prev = pts[pts.length - 2];
      const prev2 = pts[pts.length - 3];
      const mid1 = { x: (prev2.x + prev.x) / 2, y: (prev2.y + prev.y) / 2 };
      const mid2 = { x: (prev.x + p.x) / 2, y: (prev.y + p.y) / 2 };
      ctx.beginPath();
      ctx.moveTo(mid1.x, mid1.y);
      ctx.quadraticCurveTo(prev.x, prev.y, mid2.x, mid2.y);
      ctx.stroke();
    } else if (pts.length === 2) {
      ctx.beginPath();
      ctx.moveTo(pts[0].x, pts[0].y);
      ctx.lineTo(p.x, p.y);
      ctx.stroke();
    }
    STATE.firmaHasStroke = true;
  };

  const end = () => { drawing = false; pts = []; };

  canvas.addEventListener('mousedown', start);
  canvas.addEventListener('mousemove', move);
  window.addEventListener('mouseup', end);
  canvas.addEventListener('touchstart', start, { passive: false });
  canvas.addEventListener('touchmove', move, { passive: false });
  canvas.addEventListener('touchend', end);
}

function exportTransparentCroppedFirma(src) {
  const w = src.width, h = src.height;
  const ctx = src.getContext('2d');
  const imgData = ctx.getImageData(0, 0, w, h).data;
  let minX = w, minY = h, maxX = 0, maxY = 0, found = false;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      const a = imgData[i + 3];
      const isWhiteBg = imgData[i] > 240 && imgData[i + 1] > 240 && imgData[i + 2] > 240;
      if (a > 20 && !isWhiteBg) {
        if (x < minX) minX = x;
        if (y < minY) minY = y;
        if (x > maxX) maxX = x;
        if (y > maxY) maxY = y;
        found = true;
      }
    }
  }
  if (!found) return null;
  const pad = 12;
  minX = Math.max(0, minX - pad);
  minY = Math.max(0, minY - pad);
  maxX = Math.min(w - 1, maxX + pad);
  maxY = Math.min(h - 1, maxY + pad);
  const cw = Math.max(1, maxX - minX + 1);
  const ch = Math.max(1, maxY - minY + 1);

  // Exportar PNG transparente nítido manteniendo proporción (máx 280x88)
  const scale = Math.min(280 / cw, 88 / ch, 1);
  const outW = Math.max(60, Math.round(cw * scale));
  const outH = Math.max(24, Math.round(ch * scale));
  const out = document.createElement('canvas');
  out.width = outW; out.height = outH;
  const octx = out.getContext('2d');
  octx.clearRect(0, 0, outW, outH);
  octx.drawImage(src, minX, minY, cw, ch, 0, 0, outW, outH);
  // Eliminar cualquier fondo blanco/gris claro para transparencia 100% real en Excel y Drive
  const outImg = octx.getImageData(0, 0, outW, outH);
  const px = outImg.data;
  for (let i = 0; i < px.length; i += 4) {
    const lum = (px[i] + px[i + 1] + px[i + 2]) / 3;
    if (lum > 225) {
      px[i + 3] = 0;
    } else if (lum > 180 && px[i + 3] > 0) {
      px[i + 3] = Math.round(px[i + 3] * ((225 - lum) / 45));
    }
  }
  octx.putImageData(outImg, 0, 0);
  return out.toDataURL('image/png');
}

function cleanWhiteBgDataUrl(dataUrl) {
  return new Promise(resolve => {
    if (!dataUrl || String(dataUrl).indexOf('data:image') !== 0) { resolve(dataUrl); return; }
    const img = new Image();
    img.onload = () => {
      try {
        const c = document.createElement('canvas');
        c.width = img.width; c.height = img.height;
        const ctx = c.getContext('2d');
        ctx.clearRect(0, 0, c.width, c.height);
        ctx.drawImage(img, 0, 0);
        const cleaned = exportTransparentCroppedFirma(c);
        resolve(cleaned || dataUrl);
      } catch (_) { resolve(dataUrl); }
    };
    img.onerror = () => resolve(dataUrl);
    img.src = dataUrl;
  });
}

function confirmFirmaCanvas() {
  if (!STATE.firmaHasStroke) {
    showToast('Dibuja tu firma en el recuadro blanco primero', true);
    return;
  }
  const src = document.getElementById('firmaCanvas');
  const dataUrl = exportTransparentCroppedFirma(src);
  if (!dataUrl) {
    showToast('Dibuja tu firma en el recuadro blanco primero', true);
    return;
  }
  STATE.currentFirma = dataUrl;
  STATE.lastSessionFirma = dataUrl;
  try { localStorage.setItem(SAVED_FIRMA_KEY, dataUrl); } catch (_) {}
  const shouldAutoSave = STATE.pendingSaveAfterSign;
  STATE.pendingSaveAfterSign = false;
  document.getElementById('firmaModal').classList.remove('open');
  renderBottomNav();
  if (shouldAutoSave) {
    actionBarSave();
  } else {
    showToast('✅ Firma registrada lista para guardar');
  }
}

function renderFirmaImgHtml(dataUrl, fallbackText = '⏳ Pendiente firma') {
  if (!dataUrl) return `<span style="color:#64748B; font-style:italic;">${fallbackText}</span>`;
  return `<img src="${dataUrl}" alt="Firma" class="sig-img-excel">`;
}

function initActionBar() {
  Object.values(SAVE_BTN_BY_REG).forEach(id => {
    const b = document.getElementById(id);
    if (!b) return;
    if (b.parentElement) b.parentElement.classList.add('orig-actions');
    new MutationObserver(() => renderBottomNav()).observe(b, { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ['disabled'] });
  });
  document.getElementById('recentSheet').addEventListener('click', e => {
    const t = e.target.closest('button');
    if (t && /editSavedCp|openSavedCpExcel/.test(t.getAttribute('onclick') || '')) closeRecentSheet();
  });
}

function applyTheme(t) {
  document.documentElement.setAttribute('data-theme', t);
  try { localStorage.setItem('ingama_theme_v1', t); } catch (e) {}
  const dark = t === 'dark';
  const h = document.getElementById('btnThemeHdr');
  const d = document.getElementById('btnThemeDrawer');
  if (h) h.textContent = dark ? '☀️' : '🌙';
  if (d) d.textContent = dark ? '☀️ Tema claro' : '🌙 Tema oscuro';
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute('content', dark ? '#0B1220' : '#0A2463');
}
function toggleTheme() {
  applyTheme(document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
}
document.addEventListener('DOMContentLoaded', () => { applyTheme(document.documentElement.getAttribute('data-theme') || 'light'); initActionBar(); initFirmaCanvasEvents(); });

function openTrazabilidadView() {
  STATE.activeView = 'TRAZ';
  try { localStorage.setItem(LAST_REG_KEY, '__TRAZ__'); } catch (_) {}
  cancelEditRow(true);
  renderDrawerList();
  document.getElementById('hdrCodeBadge').textContent = 'TRZ';
  document.getElementById('hdrRegTitle').textContent = '🔀 Trazabilidad de Lotes (01 → 03 → 05 → 07)';
  ['viewRcPd01', 'viewRcPd02', 'viewRcPd03', 'viewRcPd04', 'viewRcPd05', 'viewRcPd06', 'viewRcPd07', 'viewRcCc1_1', 'viewRcCc14', 'viewRcCc17', 'viewGenericRc', 'sharedLoteHeaderCard', 'sharedEditingBanner'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = 'none';
  });
  document.getElementById('viewTrazabilidad').style.display = 'block';
  loadTrazabilidad();
}

function selectRegistro(codigo) {
  STATE.activeView = 'REG';
  STATE.selectedReg = STATE.catalogo.find(c => c.codigo_registro === codigo) || null;
  if (!STATE.selectedReg) return;
  try { localStorage.setItem(LAST_REG_KEY, codigo); } catch (_) {}
  cancelEditRow(true);
  clearCurrentFirma();
  renderDrawerList();
  document.getElementById('hdrCodeBadge').textContent = codigo.replace(/^RC\.(PD|CC|PP)\./, '');
  document.getElementById('hdrRegTitle').textContent = `${codigo} — ${STATE.selectedReg.nombre}`;

  ['viewRcPd01', 'viewRcPd02', 'viewRcPd03', 'viewRcPd04', 'viewRcPd05', 'viewRcPd06', 'viewRcPd07', 'viewRcCc1_1', 'viewRcCc14', 'viewRcCc17', 'viewTrazabilidad', 'viewGenericRc', 'sharedLoteHeaderCard', 'sharedEditingBanner'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = 'none';
  });

  if (codigo === 'RC.PD.01') {
    document.getElementById('viewRcPd01').style.display = 'block';
    renderOrdersGrid();
    recalcCpTotals();
    loadRecentCps();
  } else if (codigo === 'RC.PD.02') {
    document.getElementById('viewRcPd02').style.display = 'block';
    loadPd02ForSelectedLote();
  } else if (LOTE_BASED_REGS.includes(codigo)) {
    document.getElementById('sharedLoteHeaderCard').style.display = 'block';
    document.getElementById('shExtraPd03').style.display = (codigo === 'RC.PD.03' || codigo === 'RC.PD.04') ? 'grid' : 'none';
    loadSharedHeaderLocal(codigo);
    updateSharedHeaderSummaryUI();

    if (codigo === 'RC.PD.03') document.getElementById('viewRcPd03').style.display = 'block';
    if (codigo === 'RC.PD.04') document.getElementById('viewRcPd04').style.display = 'block';
    if (codigo === 'RC.PD.05') { document.getElementById('viewRcPd05').style.display = 'block'; renderCilInputs(); }
    if (codigo === 'RC.PD.06') {
      document.getElementById('viewRcPd06').style.display = 'block';
      const fi = document.getElementById('pd06FechaIn'); if (fi && !fi.value) fi.value = todayISO();
      const fs = document.getElementById('pd06FechaSal'); if (fs && !fs.value) fs.value = todayISO();
    }
    if (codigo === 'RC.PD.07') {
      document.getElementById('viewRcPd07').style.display = 'block';
      const fo = document.getElementById('pd07FechaOut'); if (fo && !fo.value) fo.value = todayISO();
    }
    if (codigo === 'RC.CC.1.1') { document.getElementById('viewRcCc1_1').style.display = 'block'; initCc11Defaults(); }
    if (codigo === 'RC.CC.14') { document.getElementById('viewRcCc14').style.display = 'block'; initCc14Defaults(); }
    if (codigo === 'RC.CC.17') { document.getElementById('viewRcCc17').style.display = 'block'; initCc17Defaults(); }
    loadPd01LotesPicker(false);
    loadLoteRowsForCurrentReg();
  } else {
    document.getElementById('viewGenericRc').style.display = 'block';
    document.getElementById('genTitle').textContent = `${codigo} — ${STATE.selectedReg.nombre}`;
    const badge = document.getElementById('genClasifBadge');
    badge.textContent = STATE.selectedReg.clasificacion || 'CALIDAD';
    badge.className = 'chip ' + (STATE.selectedReg.clasificacion === 'PCC' ? 'danger' : (STATE.selectedReg.clasificacion === 'PPRO' ? 'warn' : 'green'));
    const limBox = document.getElementById('genLimitesBox');
    const lim = STATE.selectedReg.limites_criticos || {};
    if (lim.descripcion) {
      limBox.textContent = `⚠️ Límite / Control FSSC: ${lim.descripcion}`;
      limBox.style.display = 'block';
    } else {
      limBox.style.display = 'none';
    }
    const gf = document.getElementById('genFecha');
    if (gf && !gf.value) gf.value = todayISO();
    loadGenericRows();
  }
}

async function loadGenericRows() {
  if (!STATE.selectedReg) return;
  const code = STATE.selectedReg.codigo_registro;
  const box = document.getElementById('genRowsList');
  try {
    const rows = await sbFetch(`registros_produccion?select=*&codigo_registro=eq.${encodeURIComponent(code)}&order=fecha_registro.desc,created_at.desc&limit=40`);
    STATE.loteRows = rows || [];
    document.getElementById('genCount').textContent = STATE.loteRows.length;
    if (!STATE.loteRows.length) { box.innerHTML = 'Sin registros guardados aún para este formato.'; return; }
    box.innerHTML = STATE.loteRows.map((r, i) => {
      const dp = r.datos_payload || {};
      const synced = r.estado_drive === 'SINCRONIZADO';
      return `
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 0; border-bottom:1px solid var(--border); flex-wrap:wrap;">
          <div>
            <strong>${r.fecha_registro}</strong> · ${r.planilla || '—'} · <b>${dp.lote_proveedor || 'GENERAL'}</b>
            <span class="chip ${r.cumple_norma === false ? 'danger' : 'green'}" style="margin-left:4px;">${r.cumple_norma === false ? '⚠️ Desvío' : '✅ Conforme'}</span>
            <span class="chip ${synced ? 'green' : 'warn'}" style="margin-left:4px;">${synced ? '✅ Drive' : '⏳ Pendiente'}</span>
            <div style="font-size:11.5px; color:var(--ink-muted);">${dp.medicion || ''}${dp.observaciones ? ' · ' + dp.observaciones : ''}</div>
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button type="button" class="btn-del-inline" onclick="deleteRowById('${r.id}')">🗑️</button>
          </div>
        </div>`;
    }).join('');
  } catch (err) {
    box.innerHTML = 'Error cargando registros: ' + err.message;
  }
}

async function guardarGenericRc() {
  if (!STATE.selectedReg) return;
  const code = STATE.selectedReg.codigo_registro;
  const fecha = document.getElementById('genFecha').value || todayISO();
  const planilla = document.getElementById('genPlanilla').value.trim() || code;
  const lp = document.getElementById('genLoteProv').value.trim() || 'GENERAL';
  const lt = document.getElementById('genLoteTraz').value.trim();
  const respCtrl = document.getElementById('genRespControl').value.trim() || (STATE.user ? STATE.user.nombre : '');
  const medicion = document.getElementById('genMedicion').value.trim();
  const cumple = document.getElementById('genCumple').value === 'SI';
  const cant = parseFloat(document.getElementById('genCantidad').value) || null;
  const obs = document.getElementById('genObs').value.trim();
  if (!medicion && !obs) { showToast('Ingresa la medición u observación del control', true); return; }
  if (!requireFirmaBeforeSave()) return;

  const payload = {
    codigo_registro: code,
    lote_proveedor: lp,
    lote_trazabilidad: lt,
    fecha,
    planilla,
    responsable_control: respCtrl,
    responsable_seguimiento: STATE.user ? STATE.user.nombre : '',
    medicion,
    cantidad: cant,
    cumple_norma: cumple,
    observaciones: obs,
    ...buildFirmaMetadata(),
  };
  const rowBodyBase = {
    codigo_registro: code,
    fecha_registro: fecha,
    planilla,
    responsable_control: respCtrl,
    responsable_seguimiento: STATE.user ? STATE.user.nombre : '',
    kilos_entrada: cant,
    datos_payload: payload,
    cumple_norma: cumple,
    alertas_desvios: cumple ? [] : [`Desvío reportado en ${code}`],
    estado_drive: 'PENDIENTE',
    drive_tab_name: lp,
    origen: 'APP_WEB',
  };

  const btn = document.getElementById('btnSaveGeneric');
  btn.disabled = true; btn.textContent = '⏳ Guardando...';
  try {
    const loteId = await ensureLoteId(lp, lt, 'CONVENCIONAL', null);
    await sbFetch('registros_produccion', {
      method: 'POST',
      headers: { 'Prefer': 'return=representation' },
      body: JSON.stringify({ ...rowBodyBase, lote_id: loteId }),
    });
    showToast(`✅ Registro guardado en ${code}`);
    document.getElementById('genMedicion').value = '';
    document.getElementById('genCantidad').value = '';
    document.getElementById('genObs').value = '';
    clearCurrentFirma();
    await loadGenericRows();
  } catch (err) {
    if (!navigator.onLine || /Failed to fetch|NetworkError|Load failed/i.test(String(err.message))) {
      enqueueOfflineReg(code, { lote_proveedor: lp, lote_trazabilidad: lt, caracteristica: 'CONVENCIONAL', cantidad_kg_lote: null }, rowBodyBase, payload);
      showToast(`📱 Sin internet: ${code} guardado en el celular. Se enviará al reconectar.`);
      document.getElementById('genMedicion').value = '';
      document.getElementById('genObs').value = '';
      clearCurrentFirma();
    } else {
      showToast('Error: ' + err.message, true);
    }
  } finally {
    btn.disabled = false; btn.textContent = '💾 Guardar Registro';
  }
}

// ── ENCABEZADO DE LOTE INDEPENDIENTE POR REGISTRO (03, 04, 05, 07, CC) ──
function getHeaderKeyForReg(codigo) {
  const c = codigo || (STATE.selectedReg && STATE.selectedReg.codigo_registro) || '';
  return c ? `${SHARED_HEADER_KEY}_${c}` : SHARED_HEADER_KEY;
}

function saveSharedHeaderLocal(codigo) {
  const obj = {
    loteProv: document.getElementById('shLoteProv').value.trim(),
    loteTraz: document.getElementById('shLoteTraz').value.trim(),
    caract: document.getElementById('shCaract').value,
    respControl: document.getElementById('shRespControl').value.trim(),
    cantKgLote: document.getElementById('shCantKgLote').value,
    transportista: document.getElementById('shTransportista').value.trim(),
    camionApto: document.getElementById('shCamionApto').value,
  };
  try {
    localStorage.setItem(getHeaderKeyForReg(codigo), JSON.stringify(obj));
    localStorage.setItem(SHARED_HEADER_KEY, JSON.stringify(obj));
  } catch (_) {}
  updateSharedHeaderSummaryUI();
}

function loadSharedHeaderLocal(codigo) {
  try {
    const raw = localStorage.getItem(getHeaderKeyForReg(codigo)) || localStorage.getItem(SHARED_HEADER_KEY);
    if (!raw) return;
    const o = JSON.parse(raw);
    document.getElementById('shLoteProv').value = o.loteProv || '';
    document.getElementById('shLoteTraz').value = o.loteTraz || '';
    if (o.caract) document.getElementById('shCaract').value = o.caract;
    if (o.respControl) document.getElementById('shRespControl').value = o.respControl;
    document.getElementById('shCantKgLote').value = o.cantKgLote || '';
    document.getElementById('shTransportista').value = o.transportista || '';
    if (o.camionApto) document.getElementById('shCamionApto').value = o.camionApto;
  } catch (_) {}
}

let _loteDebounce = null;
function onSharedLoteInput() {
  saveSharedHeaderLocal();
  clearTimeout(_loteDebounce);
  _loteDebounce = setTimeout(() => { loadLoteRowsForCurrentReg(); }, 450);
}

function mapTipoMpToCaract(tipoMp) {
  const s = String(tipoMp || '').toUpperCase();
  if (s.includes('ORG')) return 'ORG';
  if (s.includes('FAIR') || s.includes('FT')) return 'FT';
  return 'CON';
}

async function loadPd01LotesPicker(manual = false) {
  const sel = document.getElementById('shLotePicker');
  if (!sel) return;
  try {
    const rows = await sbFetch('registros_produccion?select=kilos_salida,total_cajas,fecha_registro,datos_payload&codigo_registro=eq.RC.PD.01&order=fecha_registro.desc,created_at.desc&limit=250');
    const map = new Map();
    (rows || []).forEach(r => {
      const dp = r.datos_payload || {};
      const lp = String(dp.lote_proveedor || 'POR DEFINIR').trim() || 'POR DEFINIR';
      if (!map.has(lp)) {
        map.set(lp, {
          lp,
          lt: String(dp.lote_trazabilidad || '').trim(),
          tipo_mp: dp.tipo_mp || 'CONVENCIONAL',
          respControl: dp.responsable_control || '',
          cps: 0,
          netoKg: 0,
          cajas: 0,
          lastDate: r.fecha_registro || '',
        });
      }
      const L = map.get(lp);
      if (!L.lt && dp.lote_trazabilidad) L.lt = String(dp.lote_trazabilidad).trim();
      if (!L.respControl && dp.responsable_control) L.respControl = dp.responsable_control;
      L.cps++;
      L.netoKg += Number(r.kilos_salida) || 0;
      L.cajas += Number(r.total_cajas) || 0;
    });

    STATE.pd01LotesList = Array.from(map.values());
    if (!STATE.pd01LotesList.length) {
      sel.innerHTML = '<option value="">Aún no hay lotes cargados en RC.PD.01</option>';
      return;
    }

    const currentLp = document.getElementById('shLoteProv').value.trim();
    let matchedIdx = STATE.pd01LotesList.findIndex(L => L.lp === currentLp);

    sel.innerHTML =
      '<option value="">— Selecciona un lote recibido en RC.PD.01 —</option>' +
      STATE.pd01LotesList.map((L, i) => {
        const trazTxt = L.lt ? ` (${L.lt})` : '';
        return `<option value="${i}">📦 ${L.lp}${trazTxt} · ${L.cps} CP${L.cps === 1 ? '' : 's'} · ${fmtNum(L.netoKg, 2)} kg · ${L.tipo_mp}</option>`;
      }).join('') +
      '<option value="__MANUAL__">✏️ Escribir otro lote manualmente...</option>';

    if (matchedIdx >= 0) {
      sel.value = String(matchedIdx);
      const L = STATE.pd01LotesList[matchedIdx];
      if (!document.getElementById('shCantKgLote').value && L.netoKg > 0) {
        document.getElementById('shCantKgLote').value = L.netoKg.toFixed(2);
        saveSharedHeaderLocal();
        refreshCurrentRegCalculations();
      }
    } else if (!currentLp && STATE.pd01LotesList.length > 0) {
      sel.value = '0';
      onPickPd01Lote('0', true);
    }
    if (manual) showToast(`✅ ${STATE.pd01LotesList.length} lote(s) cargados desde RC.PD.01`);
  } catch (err) {
    sel.innerHTML = '<option value="">Sin conexión (usa ingreso manual abajo)</option>';
  }
}

function onPickPd01Lote(val, silent = false) {
  if (!val || val === '__MANUAL__') {
    if (val === '__MANUAL__') {
      document.getElementById('shLoteProv').value = '';
      document.getElementById('shLoteTraz').value = '';
      document.getElementById('shCantKgLote').value = '';
      document.getElementById('shLoteProv').focus();
      saveSharedHeaderLocal();
      refreshCurrentRegCalculations();
    }
    return;
  }
  const L = STATE.pd01LotesList[Number(val)];
  if (!L) return;
  document.getElementById('shLoteProv').value = L.lp;
  document.getElementById('shLoteTraz').value = L.lt || '';
  document.getElementById('shCaract').value = mapTipoMpToCaract(L.tipo_mp);
  if (L.netoKg > 0) document.getElementById('shCantKgLote').value = L.netoKg.toFixed(2);
  if (!document.getElementById('shRespControl').value.trim() && L.respControl) {
    document.getElementById('shRespControl').value = L.respControl;
  }
  saveSharedHeaderLocal();
  loadLoteRowsForCurrentReg();
  if (!silent) showToast(`📦 Lote ${L.lp} cargado (${L.cps} CPs · ${fmtNum(L.netoKg, 2)} kg netos)`);
}

function updateSharedHeaderSummaryUI() {
  const lp = document.getElementById('shLoteProv').value.trim() || 'SIN LOTE';
  const lt = document.getElementById('shLoteTraz').value.trim() || '—';
  const ca = document.getElementById('shCaract').value;
  const kg = document.getElementById('shCantKgLote').value;
  const extra = (STATE.selectedReg && STATE.selectedReg.codigo_registro === 'RC.PD.03' && kg)
    ? ` · MP Lote: <b>${fmtNum(kg, 2)} kg</b>` : '';
  document.getElementById('shSummaryText').innerHTML =
    `Lote: <strong>${lp}</strong> (${lt}) · ${ca}${extra}`;
}

function toggleSharedHeader(openEdit) {
  if (!openEdit && !document.getElementById('shLoteProv').value.trim()) {
    showToast('Ingresa el Nº Lote Proveedor primero', true);
    return;
  }
  saveSharedHeaderLocal();
  document.getElementById('shFull').style.display = openEdit ? 'block' : 'none';
  document.getElementById('shSummary').style.display = openEdit ? 'none' : 'flex';
  if (!openEdit) loadLoteRowsForCurrentReg();
}

function getSharedHdr() {
  return {
    lote_proveedor: document.getElementById('shLoteProv').value.trim(),
    lote_trazabilidad: document.getElementById('shLoteTraz').value.trim(),
    caracteristica: document.getElementById('shCaract').value,
    responsable_control: document.getElementById('shRespControl').value.trim() || (STATE.user ? STATE.user.nombre : ''),
    responsable_seguimiento: STATE.user ? STATE.user.nombre : '',
    cantidad_kg_lote: parseFloat(document.getElementById('shCantKgLote').value) || 0,
    transportista: document.getElementById('shTransportista').value.trim(),
    camion_apto: document.getElementById('shCamionApto').value,
  };
}

async function ensureLoteId(loteProv, loteTraz, tipoMp, pesoNeto) {
  const keyProv = String(loteProv || '').trim() || 'POR DEFINIR';
  const existing = await sbFetch(`lotes_produccion?select=id&lote_proveedor=eq.${encodeURIComponent(keyProv)}&limit=1`);
  if (existing && existing.length) return existing[0].id;
  const created = await sbFetch('lotes_produccion', {
    method: 'POST',
    headers: { 'Prefer': 'return=representation' },
    body: JSON.stringify({
      lote_proveedor: keyProv,
      lote_trazabilidad: String(loteTraz || '').trim() || null,
      tipo_producto: (tipoMp === 'ORGANICO' || tipoMp === 'ORG') ? 'ORGANICO' : 'CONVENCIONAL',
      recepcion_mp_kg: pesoNeto || null,
    }),
  });
  return created[0].id;
}

async function pullKgFromPd01() {
  const lp = document.getElementById('shLoteProv').value.trim();
  if (!lp) { showToast('Escribe primero el Lote Proveedor', true); return; }
  try {
    const lotes = await sbFetch(`lotes_produccion?select=id,recepcion_mp_kg&lote_proveedor=eq.${encodeURIComponent(lp)}&limit=1`);
    if (!lotes || !lotes.length) { showToast('No se encontró ese lote en RC.PD.01 aún', true); return; }
    const cps = await sbFetch(`registros_produccion?select=kilos_salida&codigo_registro=eq.RC.PD.01&lote_id=eq.${lotes[0].id}`);
    const sumCps = (cps || []).reduce((a, r) => a + (Number(r.kilos_salida) || 0), 0);
    const finalKg = sumCps > 0 ? sumCps : (Number(lotes[0].recepcion_mp_kg) || 0);
    if (finalKg > 0) {
      document.getElementById('shCantKgLote').value = finalKg.toFixed(2);
      saveSharedHeaderLocal();
      recalcPd03();
      renderPd03List();
      showToast(`✅ Cargados ${fmtNum(finalKg, 2)} kg del lote ${lp}`);
    } else {
      showToast('Ese lote aún no tiene kilos registrados en RC.PD.01', true);
    }
  } catch (err) {
    showToast('Error consultando RC.PD.01: ' + err.message, true);
  }
}

async function loadLoteRowsForCurrentReg() {
  if (!STATE.selectedReg) return;
  const code = STATE.selectedReg.codigo_registro;
  if (code === 'RC.PD.02') { await loadPd02ForSelectedLote(); return; }
  const lp = document.getElementById('shLoteProv').value.trim();
  if (!lp) {
    STATE.loteRows = [];
    refreshCurrentRegCalculations();
    return;
  }
  try {
    const rows = await sbFetch(`registros_produccion?select=*&codigo_registro=eq.${encodeURIComponent(code)}&drive_tab_name=eq.${encodeURIComponent(lp)}&order=created_at.asc`);
    STATE.loteRows = rows || [];
    if (code === 'RC.PD.05') {
      STATE.loteRows.sort((a, b) => (Number((a.datos_payload || {}).proceso_numero) || 999) - (Number((b.datos_payload || {}).proceso_numero) || 999));
    }
    if (code === 'RC.PD.07') {
      STATE.loteRows.sort((a, b) => (Number((a.datos_payload || {}).n_plla) || 999) - (Number((b.datos_payload || {}).n_plla) || 999));
    }
    refreshCurrentRegCalculations();
  } catch (err) {
    showToast('Error cargando filas del lote: ' + err.message, true);
  }
}

function refreshCurrentRegCalculations() {
  if (!STATE.selectedReg) return;
  const c = STATE.selectedReg.codigo_registro;
  if (c === 'RC.PD.03') { renderPd03List(); recalcPd03(); }
  if (c === 'RC.PD.04') { loadPd04AutoData(); }
  if (c === 'RC.PD.05') { renderPd05List(); refreshPd05AvailableSaldos(); recalcPd05(); }
  if (c === 'RC.PD.06') { loadPd06CorridasPicker(); renderPd06List(); recalcPd06(); }
  if (c === 'RC.PD.07') { loadPd07IngresosFrom06(); renderPd07List(); recalcPd07(); }
  if (c === 'RC.CC.1.1') { loadCc11LotCpsPicker(); renderCc11List(); recalcCc11(); }
  if (c === 'RC.CC.14') { renderCc14List(); recalcCc14(); }
  if (c === 'RC.CC.17') { renderCc17List(); recalcCc17(); }
}

async function deleteDriveTab(codigo, tabName) {
  const targetSheetId = getDriveSheetId(codigo);
  if (!targetSheetId || !tabName) return { ok: false, error: 'Sin pestaña de Drive' };
  try {
    const res = await fetch('/api/sync-drive', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        action: 'delete',
        codigo_registro: codigo,
        spreadsheet_id: targetSheetId,
        tab_name: tabName,
      }),
    });
    const data = await res.json();
    if (!data || !data.ok) throw new Error((data && data.error) || 'Error en Drive');
    return { ok: true, deleted: Boolean(data.deleted), actionEcho: data.action === 'delete' };
  } catch (err) {
    return { ok: false, error: err.message };
  }
}

async function deleteRowById(id) {
  if (!confirm('¿Eliminar este registro de Supabase y Google Drive?')) return;
  try {
    const found = await sbFetch(`registros_produccion?select=id,codigo_registro,planilla,drive_tab_name,datos_payload&id=eq.${encodeURIComponent(id)}&limit=1`);
    const row = found && found[0] ? found[0] : null;
    await sbFetch(`registros_produccion?id=eq.${encodeURIComponent(id)}`, { method: 'DELETE' });

    let driveMsg = '';
    if (row) {
      const code = row.codigo_registro;
      const dp = row.datos_payload || {};
      const tabName = String(row.drive_tab_name || dp.cp_numero || row.planilla || dp.lote_proveedor || '').trim();
      if (code === 'RC.PD.01' || code === 'RC.PD.02') {
        const dRes = await deleteDriveTab(code, tabName);
        driveMsg = (dRes.ok && dRes.actionEcho)
          ? ' y Google Drive'
          : ' (Drive pendiente: actualiza Apps Script)';
      } else if (LOTE_BASED_REGS.includes(code) && tabName) {
        const rem = await sbFetch(`registros_produccion?select=id,datos_payload&codigo_registro=eq.${encodeURIComponent(code)}&drive_tab_name=eq.${encodeURIComponent(tabName)}&order=fecha_registro.asc,created_at.asc&limit=1`);
        if (rem && rem.length) {
          const sRes = await syncRegToDrive(code, rem[0].datos_payload || { lote_proveedor: tabName }, null);
          driveMsg = sRes.ok ? ' y actualizado en Google Drive' : ' (Drive pendiente)';
        } else {
          const dRes = await deleteDriveTab(code, tabName);
          driveMsg = (dRes.ok && dRes.actionEcho)
            ? ' y pestaña eliminada en Google Drive'
            : ' (Drive pendiente: actualiza Apps Script)';
        }
      }
    }

    showToast(`🗑️ Eliminado de Supabase${driveMsg}`);
    const curCode = STATE.selectedReg ? STATE.selectedReg.codigo_registro : '';
    if (curCode === 'RC.PD.01') loadRecentCps();
    else if (curCode === 'RC.PD.02') loadPd02ForSelectedLote();
    else if (LOTE_BASED_REGS.includes(curCode)) loadLoteRowsForCurrentReg();
    else loadGenericRows();
  } catch (err) {
    showToast('Error al eliminar: ' + err.message, true);
  }
}

