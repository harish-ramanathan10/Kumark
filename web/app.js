/* Kumark — web app */
'use strict';

/* ============================================================ icons */
const P = {
  home: '<path d="M4 10.5 12 4l8 6.5V20a1 1 0 0 1-1 1h-4.5v-6h-5v6H5a1 1 0 0 1-1-1z"/>',
  users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.5 3.4-5.5 6.5-5.5s5.7 2 6.5 5.5"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18.6 14.8c1.6.8 2.6 2.6 2.9 5.2"/>',
  sheets: '<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M9 8h6M9 12h6M9 16h3"/>',
  inbox: '<path d="M4 13h4.5l1.5 2.5h4l1.5-2.5H20"/><path d="M6 5h12l2 8v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-5z"/>',
  chart: '<path d="M5 20V12M12 20V5M19 20v-8"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v2.2M12 19.3v2.2M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  search: '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4-4"/>',
  upload: '<path d="M12 15V4M7.5 8.5 12 4l4.5 4.5"/><path d="M4 15v3.5A1.5 1.5 0 0 0 5.5 20h13a1.5 1.5 0 0 0 1.5-1.5V15"/>',
  download: '<path d="M12 4v11M7.5 10.5 12 15l4.5-4.5"/><path d="M4 15v3.5A1.5 1.5 0 0 0 5.5 20h13a1.5 1.5 0 0 0 1.5-1.5V15"/>',
  check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
  close: '<path d="M6 6l12 12M18 6 6 18"/>',
  back: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
  prev: '<path d="m15 6-6 6 6 6"/>', next: '<path d="m9 6 6 6-6 6"/>',
  more: '<circle cx="12" cy="5.5" r="1.4"/><circle cx="12" cy="12" r="1.4"/><circle cx="12" cy="18.5" r="1.4"/>',
  pdf: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
  trash: '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>',
  refresh: '<path d="M20 11a8 8 0 0 0-14.9-3.5M4 4v4h4M4 13a8 8 0 0 0 14.9 3.5M20 20v-4h-4"/>',
  edit: '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13.5 6.5 4 4"/>',
  moon: '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  sparkle: '<path d="M12 3.5 13.9 9l5.6 2-5.6 2L12 18.5 10.1 13 4.5 11l5.6-2z"/>',
  clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
  alert: '<path d="M12 9v4M12 16.5h.01"/><path d="M10.3 4 2.6 17.5A2 2 0 0 0 4.3 20.5h15.4a2 2 0 0 0 1.7-3L13.7 4a2 2 0 0 0-3.4 0z"/>',
  bolt: '<path d="M13 2 4.5 14H11l-1 8 8.5-12H12z"/>',
  file: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>',
  open: '<path d="M14 4h6v6M20 4l-9 9"/><path d="M18 14v4.5a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 4 18.5v-11A1.5 1.5 0 0 1 5.5 6H10"/>',
  undo: '<path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
};
const ic = (n, s = 24, w = 1.9) => `<svg class="ic" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${P[n] || ''}</svg>`;

/* ============================================================ helpers */
const $ = id => document.getElementById(id);
const view = $('view');
const S = { ov: null, settings: {}, route: '', poll: null, ws: null, students: null, dlg: null, palIdx: 0, menu: null };
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fm = v => v == null || v === '' || isNaN(+v) ? '–' : (Number.isInteger(+v) ? String(+v) : String(+(+v).toFixed(1)));
const pct = (s, m) => m ? Math.round(1000 * s / m) / 10 : null;
const hue = n => [...String(n || '?')].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 360, 11);
const ini = n => String(n || '?').trim().split(/\s+/).map(w => w[0] || '').join('').slice(0, 2).toUpperCase() || '?';
const avatar = (name, cls = '') => `<span class="av ${cls}" style="--h:${hue(name)}">${esc(ini(name))}</span>`;
const ago = t => { if (!t) return ''; const m = (Date.now() / 1000 - t) / 60; return m < 1 ? 'Now' : m < 60 ? `${Math.round(m)}m` : m < 1440 ? `${Math.round(m / 60)}h` : m < 10080 ? `${Math.round(m / 1440)}d` : new Date(t * 1000).toLocaleDateString(undefined, { month: 'short', day: 'numeric' }); };
const colorFor = p => p == null ? 'var(--on-s-v)' : p >= 90 ? 'var(--good)' : p >= 70 ? 'var(--half)' : 'var(--bad)';
const markCls = m => m >= 1 ? 'good' : m > 0 ? 'half' : 'bad';
const glyph = m => m >= 1 ? '✓' : m > 0 ? '½' : '✕';
const sheets = s => !s.level && !s.first_sheet ? '' : `${esc(s.level || '')} ${s.first_sheet ? s.first_sheet + (s.sheet_count > 1 ? '–' + (s.first_sheet + s.sheet_count - 1) : '') : ''}`.trim();
const STATUS = { queued: ['Waiting', 'prim live'], grading: ['Grading', 'prim live'], needs_review: ['To review', 'half'], graded: ['Ready', ''], approved: ['Done', 'good'], failed: ['Failed', 'bad'] };
const chip = st => { const [t, c] = STATUS[st] || [st, '']; return `<span class="chip ${c}"><span class="dot"></span>${t}</span>`; };
const busy = st => st === 'queued' || st === 'grading';

async function api(path, body) {
  const init = body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) };
  let r;
  try { r = await fetch(path, init); } catch (e) { throw new Error('Kumark isn’t running. Start it with run.bat.'); }
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.error || `Something went wrong (${r.status})`);
  return d;
}
const post = (p, b = {}) => api(p, b);

function snack(msg, err = false) {
  const el = document.createElement('div');
  el.className = 'snack' + (err ? ' err' : '');
  el.textContent = msg;
  $('snack').appendChild(el);
  while ($('snack').children.length > 3) $('snack').firstChild.remove();
  setTimeout(() => { el.classList.add('out'); setTimeout(() => el.remove(), 220); }, err ? 6000 : 2600);
}
const fail = e => snack(e && e.message ? e.message : String(e), true);

function ring(p, size = 88, stroke = 8, label = '', sub = '') {
  const r = (size - stroke) / 2, c = 2 * Math.PI * r, v = p == null ? 0 : Math.max(0, Math.min(100, p));
  return `<div class="ring" style="width:${size}px;height:${size}px"><svg width="${size}" height="${size}" aria-hidden="true">
    <circle cx="${size / 2}" cy="${size / 2}" r="${r}" fill="none" stroke="var(--s-highest)" stroke-width="${stroke}"/>
    <circle class="arc" cx="${size / 2}" cy="${size / 2}" r="${r}" fill="none" stroke="${p == null ? 'transparent' : colorFor(p)}" stroke-width="${stroke}" stroke-linecap="round" stroke-dasharray="${c}" stroke-dashoffset="${c}" data-off="${c * (1 - v / 100)}"/></svg>
    <div class="lab">${label || `<b>${p == null ? '–' : Math.round(v) + '%'}</b>`}${sub ? `<span>${sub}</span>` : ''}</div></div>`;
}
function spark(vals, w = 88, h = 32) {
  const v = (vals || []).filter(x => x != null);
  if (v.length < 2) return '';
  const lo = Math.min(...v), hi = Math.max(...v), st = w / (v.length - 1), rg = Math.max(1, hi - lo);
  const pts = v.map((x, i) => [i * st, h - 4 - (x - lo) / rg * (h - 8)]);
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" aria-hidden="true"><path class="draw" d="${pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('')}" stroke="var(--primary)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="${pts.at(-1)[0]}" cy="${pts.at(-1)[1]}" r="3" fill="var(--primary)"/></svg>`;
}
function afterRender() {
  requestAnimationFrame(() => {
    view.querySelectorAll('.ring .arc[data-off]').forEach(a => { a.style.strokeDashoffset = a.dataset.off; });
    view.querySelectorAll('[data-count]').forEach(el => {
      const to = parseFloat(el.dataset.count), dec = +(el.dataset.dec || 0), t0 = performance.now();
      if (isNaN(to)) return;
      const step = now => { const k = Math.min(1, (now - t0) / 800), e = 1 - Math.pow(1 - k, 3); el.textContent = (to * e).toFixed(dec); if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    });
    view.querySelectorAll('.stagger').forEach(g => [...g.children].forEach((c, i) => c.style.setProperty('--i', Math.min(i, 14))));
  });
}
function render(html, animateIn = true) {
  view.innerHTML = animateIn ? `<div class="page">${html}</div>` : `<div>${html}</div>`;
  afterRender();
}
const num = (v, dec = 0) => v == null ? '–' : `<span data-count="${v}" data-dec="${dec}">0</span>`;

/* ripple */
document.addEventListener('pointerdown', e => {
  const t = e.target.closest('.btn,.icon,.li,.click,.pick,.fab,.menu button,.menu a,.pal-i,.dest .pill');
  if (!t || t.disabled) return;
  const r = t.getBoundingClientRect(), d = Math.max(r.width, r.height) * 2.2;
  const s = document.createElement('span');
  s.className = 'ripple';
  Object.assign(s.style, { width: d + 'px', height: d + 'px', left: e.clientX - r.left - d / 2 + 'px', top: e.clientY - r.top - d / 2 + 'px' });
  t.appendChild(s);
  setTimeout(() => s.remove(), 600);
});

/* ============================================================ shell */
const DEST = [['home', 'Home', 'home', '#/'], ['students', 'Students', 'users', '#/students'], ['worksheets', 'Worksheets', 'sheets', '#/worksheets'], ['review', 'Review', 'inbox', '#/review'], ['insights', 'Insights', 'chart', '#/insights']];
function shell(active, title, { back = '', actions = '' } = {}) {
  const o = S.ov || {};
  setHtml($('rail'), `
    <div class="logo" title="Kumark">${ic('check', 22, 3)}</div>
    <button class="fab" data-act="newWs" title="New worksheet (N)" aria-label="New worksheet">${ic('plus', 26, 2.4)}</button>
    ${DEST.map(([k, l, i, h]) => `<a class="dest ${active === k ? 'on' : ''}" href="${h}"><span class="pill">${ic(i, 22)}</span>${l}${k === 'review' && o.pending_review ? `<span class="badge">${o.pending_review > 99 ? '99+' : o.pending_review}</span>` : ''}</a>`).join('')}
    <div class="rail-end"><a class="dest ${active === 'settings' ? 'on' : ''}" href="#/settings"><span class="pill">${ic('settings', 22)}</span>Settings</a>
    <button class="icon" data-act="theme" title="Dark mode" aria-label="Toggle dark mode">${ic(document.documentElement.dataset.theme === 'dark' ? 'sun' : 'moon', 20)}</button></div>`);
  setHtml($('bar'), `${back ? `<a class="icon" href="${back}" aria-label="Back">${ic('back', 22)}</a>` : ''}<h1>${title}</h1>
    ${actions || `<button class="searchbar" data-act="palette">${ic('search', 20)}<span>Search</span><kbd>Ctrl K</kbd></button>`}`);
}
function setHtml(el, html) { if (el._html !== html) { el.innerHTML = html; el._html = html; } }
async function meta() {
  try { S.ov = await api('/api/overview'); S.settings = S.ov.settings || {}; } catch (e) { fail(e); S.ov = S.ov || {}; }
}

/* ============================================================ router */
const ROUTES = [
  [/^#?\/?$/, () => pHome()],
  [/^#\/students$/, () => pStudents()],
  [/^#\/students\/(\d+)$/, m => pStudent(+m[1])],
  [/^#\/worksheets$/, () => pWorksheets()],
  [/^#\/w\/(\d+)$/, m => pWorksheet(+m[1])],
  [/^#\/review$/, () => pReview()],
  [/^#\/insights$/, () => pInsights()],
  [/^#\/settings$/, () => pSettings()],
];
let routeSeq = 0;
async function router() {
  const seq = ++routeSeq;
  clearTimeout(S.poll); S.poll = null; S.ws = null; S.menu = null;
  closeOverlays(true);
  S.route = location.hash || '#/';
  await meta();
  if (seq !== routeSeq) return;
  const r = ROUTES.find(([rx]) => rx.test(S.route));
  if (!r) { location.hash = '#/'; return; }
  try { await r[1](S.route.match(r[0])); }
  catch (e) {
    shell('', 'Something went wrong');
    render(`<div class="banner err">${ic('alert', 20)}<span>${esc(e.message)}</span><a class="btn text" href="#/" style="margin-left:auto">Home</a></div>`);
  }
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', router);
const go = h => { if (location.hash === h) router(); else location.hash = h; };

/* ============================================================ home */
async function pHome() {
  const o = S.ov, st = S.settings;
  shell('home', 'Home');
  const h = new Date().getHours();
  const noAI = st.ai_provider !== 'demo' && !st.gemini_key_set;
  render(`
    <div class="hello"><div class="date">${new Date().toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' })}</div>
      <h2>Good ${h < 12 ? 'morning' : h < 18 ? 'afternoon' : 'evening'}${st.tutor_name ? ', ' + esc(st.tutor_name.split(' ')[0]) : ''}</h2></div>
    ${noAI ? `<a class="banner err" href="#/settings">${ic('bolt', 20)}<span><span class="lbl">Connect Gemini</span>Add your API key to start grading</span><span style="margin-left:auto">${ic('next', 20)}</span></a>` : ''}
    <label class="drop" id="homeDrop" data-act="newWs"><span class="blob"></span><span class="blob b2"></span>
      <span class="dz">${ic('upload', 30, 2.1)}</span><div><h3>New worksheet</h3><p>Drop a PDF or click to choose</p></div></label>
    <div class="grid g4 stagger" style="margin-top:16px">
      <div class="card stat"><div class="k">This week</div><div class="v">${num(o.worksheets_week)}<small>worksheets</small></div></div>
      <div class="card stat"><div class="k">Average score</div><div class="v">${num(o.avg_score, 1)}${o.avg_score != null ? '<small>%</small>' : ''}</div></div>
      <div class="card stat"><div class="k">Time per sheet</div><div class="v">${num(o.min_per_sheet, 1)}${o.min_per_sheet != null ? '<small>min</small>' : ''}</div></div>
      <a class="card stat click" href="#/review"><div class="k">To review</div><div class="v" style="${o.pending_review ? 'color:var(--half)' : ''}">${num(o.pending_review)}</div></a>
    </div>
    <div class="sec-h"><h2>Recent</h2>${(o.recent || []).length ? '<a class="btn text" href="#/worksheets">See all</a>' : ''}</div>
    ${(o.recent || []).length ? wsList(o.recent) : emptyState('sheets', 'No worksheets yet', 'Your graded worksheets will appear here.', '<button class="btn filled" data-act="newWs">' + ic('plus', 20, 2.2) + 'New worksheet</button>')}`);
  bindDrop($('homeDrop'));
}
const emptyState = (icon, t, d, action = '') => `<div class="card empty"><div class="art">${ic(icon, 32)}</div><h3>${t}</h3><p>${d}</p>${action}</div>`;
function wsList(rows, showName = true) {
  return `<div class="list stagger">${rows.map(r => {
    const p = pct(r.score, r.max_score), sh = sheets(r);
    const extra = [r.page_count ? `${r.page_count} page${r.page_count > 1 ? 's' : ''}` : '', r.minutes ? `${fm(r.minutes)} min` : ''].filter(Boolean);
    const title = showName ? esc(r.student_name) : (sh || 'Worksheet');
    const sub = (showName ? [sh, ...extra] : extra).filter(Boolean).join(' · ');
    return `<a class="li" href="#/w/${r.id}">${showName ? avatar(r.student_name) : `<span class="av" style="--h:230">${ic('sheets', 20)}</span>`}
      <div class="mid"><div class="t">${title}</div><div class="s">${sub}</div></div>
      <div class="end">${r.status === 'needs_review' || busy(r.status) || r.status === 'failed' ? chip(r.status) : ''}
      <span class="score" style="color:${colorFor(p)}">${p == null ? '' : `${fm(r.score)}/${fm(r.max_score)}`}</span><span class="when">${ago(r.created_at)}</span></div></a>`;
  }).join('')}</div>`;
}

/* ============================================================ new worksheet dialog */
function openNew(opts = {}) {
  S.dlg = { kind: 'new', file: opts.file || null, studentId: opts.studentId || null, q: '', adding: false, uploading: false, pct: 0 };
  loadStudents().then(() => { drawNew(); maybeUpload(); }).catch(fail);
  openDialog('<div class="dh"><h2>New worksheet</h2></div><div class="db"><div class="skel" style="height:240px"></div></div><div class="df"></div>');
}
async function loadStudents(force) { if (!S.students || force) S.students = (await api('/api/students')).students; return S.students; }
function drawNew() {
  const D = S.dlg; if (!D || D.kind !== 'new') return;
  const st = (S.students || []).find(s => s.id === D.studentId);
  if (D.uploading) {
    $('dialog').innerHTML = `<div class="dh"><h2>Uploading</h2></div><div class="db"><div class="row" style="margin:8px 0 16px">${avatar(st ? st.name : '?')}<div style="min-width:0"><b>${esc(st ? st.name : '')}</b><div class="dim" style="font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(D.file.name)}</div></div></div>
      <div class="progress ${D.pct >= 100 ? 'ind' : ''}"><i style="width:${D.pct}%"></i></div><div class="dim" style="font-size:13px;margin-top:8px">${D.pct >= 100 ? 'Reading pages…' : D.pct + '%'}</div></div><div class="df"></div>`;
    return;
  }
  const q = D.q.toLowerCase();
  const list = (S.students || []).filter(s => s.name.toLowerCase().includes(q));
  $('dialog').innerHTML = `<div class="dh"><h2>New worksheet</h2></div>
    <div class="db">
      <div class="search">${ic('search', 20)}<input id="dlgQ" placeholder="Student" value="${esc(D.q)}" autocomplete="off" aria-label="Search students"></div>
      <div class="picklist" id="pickList">
        ${list.map(s => `<button class="pick ${s.id === D.studentId ? 'on' : ''}" data-act="pickStu" data-arg="${s.id}">${avatar(s.name, 'sm')}<div><div class="t">${esc(s.name)}</div>${s.level ? `<div class="s">Level ${esc(s.level)}</div>` : ''}</div><span class="chk">${ic('check', 14, 3)}</span></button>`).join('')}
        ${D.adding ? `<div class="row" style="padding:6px 4px"><input class="input sm" id="newName" placeholder="Name" value="${esc(D.q)}" autocomplete="off"><button class="btn filled" data-act="addStuInline">Add</button></div>`
          : `<button class="pick" data-act="addStuShow"><span class="av sm" style="--h:230;background:var(--primary-c);color:var(--on-primary-c)">${ic('plus', 18, 2.4)}</span><div class="t">${q && !list.length ? `Add “${esc(D.q)}”` : 'Add student'}</div></button>`}
      </div>
      ${D.file ? `<div class="filechip"><span class="fi">PDF</span><span class="nm">${esc(D.file.name)}</span><button class="icon" data-act="clearFile" aria-label="Remove file">${ic('close', 18)}</button></div>`
        : `<label class="dz2 ${D.studentId ? '' : 'off'}" id="dlgDrop"><input type="file" accept="application/pdf,.pdf" hidden id="dlgFile">${ic('upload', 28)}<b>Drop a PDF</b><span>or click to browse</span></label>`}
    </div>
    <div class="df"><span class="dim" style="font-size:13px;margin-right:auto">${!D.studentId ? 'Choose a student' : !D.file ? 'Add the worksheet' : ''}</span><button class="btn text" data-act="closeDlg">Cancel</button></div>`;
  const inp = $('dlgQ');
  inp.addEventListener('input', () => { D.q = inp.value; const pos = inp.selectionStart; drawNew(); const n = $('dlgQ'); n.focus(); n.setSelectionRange(pos, pos); });
  inp.addEventListener('keydown', e => { if (e.key === 'Enter') { const f = (S.students || []).filter(s => s.name.toLowerCase().includes(D.q.toLowerCase())); if (f.length === 1) pickStudent(f[0].id); else if (!f.length && D.q.trim()) { D.adding = true; drawNew(); } } });
  const nn = $('newName');
  if (nn) { nn.focus(); nn.addEventListener('keydown', e => { if (e.key === 'Enter') A.addStuInline(); }); }
  const dz = $('dlgDrop');
  if (dz) { bindDrop(dz, f => { D.file = f; drawNew(); maybeUpload(); }); $('dlgFile').addEventListener('change', e => { const f = e.target.files[0]; if (f && checkPdf(f)) { D.file = f; drawNew(); maybeUpload(); } }); }
  if (!D.studentId && !nn) setTimeout(() => inp.focus(), 60);
}
function pickStudent(id) { const D = S.dlg; D.studentId = id; D.adding = false; drawNew(); maybeUpload(); }
function checkPdf(f) {
  if (!f) return false;
  if (!/\.pdf$/i.test(f.name) && f.type !== 'application/pdf') { snack('Choose a PDF file', true); return false; }
  if (f.size > 60 * 1048576) { snack('That PDF is over 60 MB', true); return false; }
  return true;
}
function maybeUpload() {
  const D = S.dlg;
  if (!D || D.uploading || !D.file || !D.studentId) return;
  setTimeout(() => { if (S.dlg === D && !D.uploading) upload(D); }, 280);
}
function upload(D) {
  D.uploading = true; D.pct = 0; drawNew();
  const xhr = new XMLHttpRequest();
  xhr.upload.onprogress = e => { if (e.lengthComputable && S.dlg === D) { D.pct = Math.round(100 * e.loaded / e.total); drawNew(); } };
  xhr.onload = () => {
    let d = {}; try { d = JSON.parse(xhr.responseText); } catch (e) { }
    if (xhr.status !== 200) { D.uploading = false; D.file = null; drawNew(); return fail(new Error(d.error || 'Upload failed')); }
    closeOverlays(); S.students = null; go(`#/w/${d.id}`);
  };
  xhr.onerror = () => { D.uploading = false; drawNew(); fail(new Error('Upload failed. Is Kumark still running?')); };
  xhr.open('POST', `/api/submissions?student_id=${D.studentId}&filename=${encodeURIComponent(D.file.name)}`);
  xhr.setRequestHeader('Content-Type', 'application/pdf');
  xhr.send(D.file);
}
function bindDrop(el, onFile) {
  if (!el) return;
  const take = f => { if (!checkPdf(f)) return; if (onFile) return onFile(f); const m = S.route.match(/^#\/students\/(\d+)$/); openNew({ file: f, studentId: m ? +m[1] : null }); };
  ['dragenter', 'dragover'].forEach(t => el.addEventListener(t, e => { e.preventDefault(); e.stopPropagation(); el.classList.add('over'); }));
  el.addEventListener('dragleave', e => { if (!el.contains(e.relatedTarget)) el.classList.remove('over'); });
  el.addEventListener('drop', e => { e.preventDefault(); e.stopPropagation(); el.classList.remove('over'); hideDropAll(); take(e.dataTransfer.files[0]); });
}

/* ============================================================ worksheets */
async function pWorksheets() {
  shell('worksheets', 'Worksheets');
  const q = S.wq || '';
  const rows = (await api('/api/submissions?q=' + encodeURIComponent(q))).submissions;
  render(`<div class="search" style="margin-bottom:16px">${ic('search', 20)}<input id="wq" placeholder="Search by student, level or sheet" value="${esc(q)}" aria-label="Search worksheets"></div>
    <div id="wlist">${rows.length ? wsList(rows) : q ? emptyState('search', 'No matches', 'Try another name or level.') : emptyState('sheets', 'No worksheets yet', 'Upload a PDF to grade your first worksheet.', `<button class="btn filled" data-act="newWs">${ic('plus', 20, 2.2)}New worksheet</button>`)}</div>`);
  const inp = $('wq');
  let t;
  inp.addEventListener('input', () => {
    clearTimeout(t);
    t = setTimeout(async () => {
      S.wq = inp.value;
      try { const r = (await api('/api/submissions?q=' + encodeURIComponent(S.wq))).submissions; $('wlist').innerHTML = r.length ? wsList(r) : emptyState('search', 'No matches', 'Try another name or level.'); afterRender(); } catch (e) { fail(e); }
    }, 200);
  });
}

/* ============================================================ worksheet */
async function pWorksheet(id) {
  const sub = await api(`/api/submissions/${id}`);
  const prev = S.ws && S.ws.id === id ? S.ws : null;
  S.ws = { id, sub, page: prev ? prev.page : 0, sel: prev ? prev.sel : null, t0: Date.now() };
  drawWs(true);
}
function wsShell(sub) {
  shell('worksheets', esc(sub.student_name), { back: '#/worksheets', actions: wsActions(sub) });
}
function wsActions(sub) {
  if (busy(sub.status)) return '<span style="margin-left:auto"></span>';
  const done = sub.status === 'approved';
  return `<div class="row" style="margin-left:auto;gap:8px">
    ${sub.status === 'failed' ? '' : done ? `<a class="btn filled" href="/api/submissions/${sub.id}/corrections.pdf?download=1">${ic('download', 20)}Corrections PDF</a>`
      : `<a class="btn tonal" href="/api/submissions/${sub.id}/corrections.pdf" target="_blank">${ic('pdf', 20)}Preview</a><button class="btn filled" data-act="approve">${ic('check', 20, 2.4)}Approve</button>`}
    <div class="menu-wrap"><button class="icon" data-act="wsMenu" aria-label="More">${ic('more', 22)}</button>${S.menu === 'ws' ? wsMenu(sub) : ''}</div></div>`;
}
function wsMenu(sub) {
  return `<div class="menu" id="wsMenuEl">
    ${sub.status !== 'failed' ? `<a href="/api/submissions/${sub.id}/corrections.pdf" target="_blank">${ic('open', 20)}Open corrections PDF</a>` : ''}
    <a href="/api/submissions/${sub.id}/original.pdf" target="_blank">${ic('file', 20)}Original PDF</a>
    ${sub.status !== 'failed' ? `<button data-act="editDetails">${ic('edit', 20)}Edit details</button>` : ''}
    ${sub.status === 'approved' ? `<button data-act="reopen">${ic('undo', 20)}Reopen</button>` : ''}
    <button data-act="regrade">${ic('refresh', 20)}Grade again</button>
    <hr><button class="danger" data-act="delWs">${ic('trash', 20)}Delete</button></div>`;
}
function drawWs(first = false) {
  const W = S.ws; if (!W) return;
  const sub = W.sub;
  wsShell(sub);
  if (busy(sub.status)) return drawGrading(first);
  if (sub.status === 'failed') {
    render(`<div class="card empty"><div class="art" style="background:var(--bad-c);color:var(--bad)">${ic('alert', 32)}</div><h3>Grading stopped</h3><p style="max-width:520px;margin:0 auto 20px">${esc(sub.error || 'Something went wrong.')}</p>
      <div class="row" style="justify-content:center"><a class="btn text" href="#/settings">Settings</a><button class="btn filled" data-act="retry">${ic('refresh', 20)}Try again</button></div></div>`, first);
    return;
  }
  W.page = Math.max(0, Math.min(W.page, sub.pages.length - 1));
  render(`
    <div id="missingWrap">${missingBanner(sub)}</div>
    <div class="ws-top"><div class="meta" id="wsMeta">${metaChips(sub)}</div><span class="dim" style="margin-left:auto;font-size:13px">${new Date(sub.created_at * 1000).toLocaleString(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })}</span></div>
    <div class="card scorecard" id="scorecard">${scoreHtml(sub)}</div>
    <div class="ws-body">
      <div class="card viewer" id="viewer">${viewerHtml()}</div>
      <div class="card qs" id="qs">${questionsHtml()}</div>
    </div>`, first);
  bindMissing();
}
function metaChips(sub) {
  return [sub.level ? `<span class="chip prim">Level ${esc(sub.level)}</span>` : '',
    sub.first_sheet ? `<span class="chip">${sub.sheet_count > 1 ? 'Sheets' : 'Sheet'} ${sub.first_sheet}${sub.sheet_count > 1 ? '–' + (sub.first_sheet + sub.sheet_count - 1) : ''}</span>` : '',
    sub.minutes != null ? `<span class="chip">${ic('clock', 16)}${fm(sub.minutes)} min</span>` : '', chip(sub.status)].join('');
}
function scoreHtml(sub) {
  const p = pct(sub.score, sub.max_score);
  const all = sub.pages.flatMap(x => x.questions);
  const n1 = all.filter(q => q.mark >= 1).length, nh = all.filter(q => q.mark > 0 && q.mark < 1).length, n0 = all.filter(q => q.mark <= 0).length;
  const sm = sub.summary || {};
  return `${ring(p, 92, 9, `<b>${fm(sub.score)}<span style="font-size:13px;color:var(--on-s-v)">/${fm(sub.max_score)}</span></b>`, p == null ? '' : Math.round(p) + '%')}
    <div class="tally"><div><span class="mk good">✓</span><b>${n1}</b></div><div><span class="mk half">½</span><b>${nh}</b></div><div><span class="mk bad">✕</span><b>${n0}</b></div></div>
    ${sm.headline ? `<div class="sum"><b>${esc(sm.headline)}</b><span>${esc(sm.overall_comment || '')}</span></div>` : '<div style="flex:1"></div>'}`;
}
function updateWsParts() {
  const W = S.ws; if (!W) return;
  const sub = W.sub;
  wsShell(sub);
  const m = $('wsMeta'); if (m) m.innerHTML = metaChips(sub);
  const sc = $('scorecard');
  if (sc) {
    const old = sc.querySelector('.arc'), oldOff = old ? old.style.strokeDashoffset : '';
    sc.innerHTML = scoreHtml(sub);
    const arc = sc.querySelector('.arc');
    if (arc) { if (oldOff) arc.style.strokeDashoffset = oldOff; requestAnimationFrame(() => { arc.style.strokeDashoffset = arc.dataset.off; }); }
  }
  const vb = $('vbar'); if (vb) vb.outerHTML = vbarHtml();
  const ov = $('overlay'); if (ov) ov.innerHTML = boxesHtml(false);
  const q = $('qs'); if (q) { q.innerHTML = questionsHtml(false); }
}
function missingBanner(sub) {
  if (!sub.missing || !sub.missing.length) return '';
  const f = { level: ['Level', 'e.g. C', 'text'], sheet: ['Sheet no.', 'e.g. 131', 'number'], minutes: ['Minutes', 'e.g. 12', 'number'] };
  return `<div class="banner" id="missing">${ic('alert', 20)}<span class="lbl">Couldn’t read</span>
    ${sub.missing.map(k => `<input class="input" data-miss="${k === 'sheet' ? 'first_sheet' : k}" placeholder="${f[k][0]}" type="${f[k][2]}" min="1" aria-label="${f[k][0]}">`).join('')}
    <button class="btn filled" data-act="saveMissing" style="margin-left:auto">Save</button></div>`;
}
function bindMissing() {
  document.querySelectorAll('[data-miss]').forEach(i => i.addEventListener('keydown', e => { if (e.key === 'Enter') A.saveMissing(); }));
}
function vbarHtml() {
  const W = S.ws, sub = W.sub, pg = sub.pages[W.page];
  const pp = pct(pg.score, pg.max_score);
  return `<div class="vbar" id="vbar"><b>${esc(pg.sheet_label || 'Page ' + pg.page_no)}</b><span class="dim" style="font-size:13px;margin-left:4px">${pg.minutes ? fm(pg.minutes) + ' min' : ''}</span>
      <span style="margin-left:auto;font-weight:700;color:${colorFor(pp)}">${fm(pg.score)}/${fm(pg.max_score)}</span>
      ${sub.pages.length > 1 ? `<button class="icon" data-act="pg" data-arg="-1" ${W.page === 0 ? 'disabled' : ''} aria-label="Previous page">${ic('prev', 22)}</button><button class="icon" data-act="pg" data-arg="1" ${W.page >= sub.pages.length - 1 ? 'disabled' : ''} aria-label="Next page">${ic('next', 22)}</button>` : ''}</div>`;
}
function boxesHtml(animate = true) {
  const W = S.ws, pg = W.sub.pages[W.page];
  return pg.questions.map((q, i) => q.box && q.box.length === 4 ? `<div class="box ${markCls(q.mark)} ${W.sel === q.id ? 'sel' : ''}" data-act="selQ" data-arg="${q.id}" style="top:${q.box[0] / 10}%;left:${q.box[1] / 10}%;height:${(q.box[2] - q.box[0]) / 10}%;width:${(q.box[3] - q.box[1]) / 10}%"><span class="bd ${markCls(q.mark)} ${animate ? 'pop' : ''}" style="animation-delay:${120 + i * 45}ms">${glyph(q.mark)}</span></div>` : '').join('');
}
function viewerHtml() {
  const W = S.ws, sub = W.sub, pg = sub.pages[W.page];
  if (!pg) return '';
  return `${vbarHtml()}
    ${sub.pages.length > 1 ? `<div class="thumbs">${sub.pages.map((x, i) => `<div class="thumb ${i === W.page ? 'on' : ''}" data-act="pgTo" data-arg="${i}" title="${esc(x.sheet_label || 'Page ' + x.page_no)}"><img src="/api/pages/${x.id}/image.png?w=120" alt="" loading="lazy"></div>`).join('')}</div>` : ''}
    <div class="stage"><img src="/api/pages/${pg.id}/image.png" alt="${esc(pg.sheet_label || 'Page')}"><div id="overlay">${boxesHtml()}</div></div>`;
}
function questionsHtml(animate = true) {
  const W = S.ws, sub = W.sub, pg = sub.pages[W.page];
  if (!pg || !pg.questions.length) return `<div class="empty" style="padding:40px 20px"><p style="margin:0">No questions found on this page.</p></div>`;
  const locked = sub.status === 'approved';
  return `<div class="${animate ? 'stagger' : ''}">${pg.questions.map(q => {
    const flag = q.needs_review && !q.reviewed_at;
    return `<div class="q ${W.sel === q.id ? 'sel' : ''} ${flag ? 'flag' : ''}" data-q="${q.id}" id="q${q.id}">
      <div class="q-row"><span class="q-n">${esc(q.number)}</span>
        <div class="q-txt"><b>${esc(q.question_text || 'Question ' + q.number)}</b><span>${esc(q.student_answer || 'Blank')}${q.mark < 1 ? ` → <span class="right">${esc(q.correct_answer)}</span>` : ''}</span></div>
        <div class="mseg" role="group" aria-label="Mark">${[[0, 'v0', '0'], [0.5, 'v5', '½'], [1, 'v1', '1']].map(([v, c, l]) => `<button class="${c} ${q.mark === v ? 'on' : ''}" data-act="mark" data-arg="${q.id}|${v}" ${locked ? 'disabled' : ''} aria-label="${l} mark">${l}</button>`).join('')}</div></div>
      <div class="q-detail"><div>
        ${q.working ? `<p>${esc(q.working)}</p>` : ''}
        ${!locked && (q.mark < 1 || q.feedback) ? `<textarea class="input" data-fb="${q.id}" rows="2" placeholder="Feedback">${esc(q.feedback)}</textarea>` : q.feedback ? `<p>${esc(q.feedback)}</p>` : ''}
        <p style="margin-top:4px;font-size:12px">${flag ? `<span style="color:var(--half);font-weight:600">Check this · </span>` : ''}${Math.round((q.confidence || 0) * 100)}% sure${q.mark !== q.ai_mark ? ` · AI gave ${fm(q.ai_mark)}` : ''}${q.skill ? ` · ${esc(q.skill)}` : ''}</p>
      </div></div></div>`;
  }).join('')}</div>`;
}
function drawGrading(first) {
  const W = S.ws, sub = W.sub;
  const done = sub.pages.filter(p => p.status === 'graded').length;
  const v = Math.round(100 * (sub.progress || 0));
  const now = sub.status === 'grading' ? sub.pages.find(p => p.status !== 'graded') : null;
  const waiting = sub.status === 'queued';
  render(`<div class="grading">
    <div class="card gcard">${waiting ? `<div class="spinner" style="width:56px;height:56px;border-width:5px;margin:16px auto"></div>` : ring(v, 148, 10, `<b style="font-size:30px">${v}%</b>`, `${done}/${sub.pages.length} pages`)}
      <h3>${waiting ? 'Waiting' : 'Grading'}</h3><div class="dim">${waiting ? (sub.queue_position > 1 ? `${sub.queue_position - 1} ahead` : 'Starting…') : esc(sub.message || '')}</div></div>
    <div class="gpages">${sub.pages.map(p => `<div class="gp ${p.status === 'graded' ? 'done' : ''} ${now && now.id === p.id ? 'now' : ''}"><img src="/api/pages/${p.id}/image.png?w=300" alt="">${now && now.id === p.id ? '<div class="beam"></div>' : ''}${p.status === 'graded' ? `<span class="ok pop">${ic('check', 16, 3)}</span>` : ''}</div>`).join('')}</div>
  </div>`, first);
  S.poll = setTimeout(async () => {
    if (!S.ws || S.ws.id !== sub.id) return;
    try {
      const fresh = await api(`/api/submissions/${sub.id}`);
      if (!S.ws || S.ws.id !== sub.id) return;
      const sig = x => JSON.stringify([x.status, x.progress, x.queue_position, x.message, x.pages.map(p => p.status)]);
      const changed = sig(fresh) !== sig(sub);
      S.ws.sub = fresh;
      if (!busy(fresh.status)) {
        await meta();
        S.ws.t0 = Date.now();
        if (fresh.status !== 'failed') snack(`Graded · ${fm(fresh.score)}/${fm(fresh.max_score)}`);
        drawWs(true);
      } else if (changed) drawGrading(false); else drawGradingPoll();
    } catch (e) { S.poll = setTimeout(drawGradingPoll, 3000); }
  }, 1000);
}
function drawGradingPoll() {
  // keep polling without touching the DOM (keeps the scan animation smooth)
  const W = S.ws; if (!W) return;
  const keep = W.sub;
  S.poll = setTimeout(async () => {
    if (!S.ws || S.ws.id !== keep.id) return;
    try {
      const fresh = await api(`/api/submissions/${keep.id}`);
      if (!S.ws || S.ws.id !== keep.id) return;
      const sig = x => JSON.stringify([x.status, x.progress, x.queue_position, x.message, x.pages.map(p => p.status)]);
      S.ws.sub = fresh;
      if (!busy(fresh.status)) { await meta(); S.ws.t0 = Date.now(); if (fresh.status !== 'failed') snack(`Graded · ${fm(fresh.score)}/${fm(fresh.max_score)}`); drawWs(true); }
      else if (sig(fresh) !== sig(keep)) drawGrading(false); else drawGradingPoll();
    } catch (e) { S.poll = setTimeout(drawGradingPoll, 3000); }
  }, 1000);
}
function refreshPanels() {
  const v = $('viewer'), q = $('qs');
  if (v) v.innerHTML = viewerHtml();
  if (q) { q.innerHTML = questionsHtml(); }
}
function selectQ(id, scroll = true) {
  const W = S.ws; if (!W) return;
  W.sel = W.sel === id && !scroll ? null : id;
  document.querySelectorAll('.box').forEach(b => b.classList.toggle('sel', +b.dataset.arg === W.sel));
  document.querySelectorAll('.q').forEach(b => b.classList.toggle('sel', +b.dataset.q === W.sel));
  if (scroll && W.sel) { const el = $('q' + W.sel); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }
}
let marking = false;
async function setMark(qid, mark) {
  if (marking || !S.ws) return;
  marking = true;
  try {
    const sub = await post(`/api/questions/${qid}`, { mark });
    if (!S.ws) return;
    S.ws.sub = sub; S.ws.sel = qid;
    updateWsParts();
    meta().then(() => S.ws && wsShell(S.ws.sub));
  } catch (e) { fail(e); } finally { marking = false; }
}

/* ============================================================ review */
async function pReview() {
  shell('review', 'Review');
  const r = await api('/api/review');
  S.review = r.items;
  if (!r.items.length) return render(emptyState('check', 'All caught up', 'Answers the AI isn’t sure about show up here.'));
  render(`<div class="grid stagger" id="rvList">${r.items.map(rvCard).join('')}</div>`);
}
function crop(q) {
  if (!q.box || q.box.length !== 4) return `background-image:url(/api/pages/${q.page_id}/image.png?w=600);background-size:cover;background-position:top center`;
  const cw = 240;
  const [y0, x0, y1, x1] = q.box.map(v => v / 1000);
  const rx0 = Math.max(0, x0 - 0.14), rx1 = Math.min(1, x1 + 0.04), ry0 = Math.max(0, y0 - 0.03), ry1 = Math.min(1, y1 + 0.03);
  const pw = cw / Math.max(0.05, rx1 - rx0), ph = pw * ((q.height || 1650) / (q.width || 1275));
  return `background-image:url(/api/pages/${q.page_id}/image.png);background-size:${pw.toFixed(0)}px ${ph.toFixed(0)}px;background-position:${(-rx0 * pw).toFixed(0)}px ${(-ry0 * ph + Math.max(0, (120 - (ry1 - ry0) * ph) / 2)).toFixed(0)}px`;
}
function rvCard(q) {
  return `<div class="card rv" id="rv${q.id}">
    <div class="rv-crop" style="${crop(q)}"></div>
    <div class="rv-mid"><div class="who">${esc(q.student_name)} · ${esc(q.sheet_label || 'Page ' + q.page_no)} · Q${esc(q.number)}</div><b>${esc(q.question_text)}</b>
      <div class="rv-ans"><div><span>Wrote</span><b>${esc(q.student_answer || 'Blank')}</b></div><div><span>Answer</span><b style="color:var(--good)">${esc(q.correct_answer)}</b></div></div></div>
    <div class="rv-end"><div class="mseg">${[[0, 'v0', '0'], [0.5, 'v5', '½'], [1, 'v1', '1']].map(([v, c, l]) => `<button class="${c} ${q.mark === v ? 'on' : ''}" data-act="rvMark" data-arg="${q.id}|${v}" aria-label="${l} mark">${l}</button>`).join('')}</div>
      <a class="btn text" href="#/w/${q.submission_id}">Open</a></div></div>`;
}
async function rvDecide(qid, mark) {
  const el = $('rv' + qid);
  if (!el || el.dataset.busy) return;
  el.dataset.busy = '1';
  try {
    await post(`/api/questions/${qid}`, { mark });
    el.classList.add('leave');
    S.review = (S.review || []).filter(x => x.id !== qid);
    setTimeout(() => { el.remove(); if (!S.review.length) pReview(); }, 330);
    await meta(); shell('review', 'Review');
  } catch (e) { delete el.dataset.busy; fail(e); }
}

/* ============================================================ students */
async function pStudents() {
  shell('students', 'Students', { actions: `<button class="btn tonal" data-act="addStudent" style="margin-left:auto">${ic('plus', 20, 2.2)}Add student</button>` });
  const list = await loadStudents(true);
  const q = (S.sq || '').toLowerCase();
  const rows = list.filter(s => s.name.toLowerCase().includes(q) || (s.level || '').toLowerCase() === q);
  render(`${list.length > 6 ? `<div class="search" style="margin-bottom:16px">${ic('search', 20)}<input id="sq" placeholder="Search students" value="${esc(S.sq || '')}" aria-label="Search students"></div>` : ''}
    <div id="sgrid">${stuGrid(rows, list.length)}</div>`);
  const inp = $('sq');
  if (inp) inp.addEventListener('input', () => { S.sq = inp.value; const qq = inp.value.toLowerCase(); $('sgrid').innerHTML = stuGrid(list.filter(s => s.name.toLowerCase().includes(qq) || (s.level || '').toLowerCase() === qq), list.length); afterRender(); });
}
function stuGrid(rows, total) {
  if (!rows.length) return total ? emptyState('search', 'No matches', 'Try another name.') : emptyState('users', 'No students yet', 'Add a student to start grading.', `<button class="btn filled" data-act="addStudent">${ic('plus', 20, 2.2)}Add student</button>`);
  return `<div class="stu-grid stagger">${rows.map(s => `<a class="card stu click" href="#/students/${s.id}">
    <div class="top">${avatar(s.name, 'lg')}<div style="min-width:0"><div class="t">${esc(s.name)}</div><div class="s">${s.level ? `Level ${esc(s.level)}` : 'No level yet'}</div></div></div>
    <div class="bot"><div><div class="big" style="color:${colorFor(s.last_score)}">${s.last_score == null ? '–' : fm(s.last_score) + '%'}</div><div class="s">${s.worksheets} worksheet${s.worksheets === 1 ? '' : 's'}</div></div>${spark(s.trend)}</div></a>`).join('')}</div>`;
}
async function pStudent(id) {
  const s = await api(`/api/students/${id}`);
  shell('students', esc(s.name), { back: '#/students', actions: `<div class="row" style="margin-left:auto;gap:8px"><button class="btn filled" data-act="newWsFor" data-arg="${s.id}">${ic('plus', 20, 2.2)}New worksheet</button><div class="menu-wrap"><button class="icon" data-act="stuMenu" aria-label="More">${ic('more', 22)}</button></div></div>` });
  S.stu = s;
  const st = s.stats;
  render(`
    <div class="card prof" id="stuDrop">${avatar(s.name, 'xl')}<div style="flex:1;min-width:0"><h2>${esc(s.name)}</h2>
      <div class="row" style="gap:8px;margin-top:8px;flex-wrap:wrap">${s.level ? `<span class="chip prim">Level ${esc(s.level)}</span><span class="chip">Next sheet ${s.next_sheet}</span>` : '<span class="chip">Level is set from the first worksheet</span>'}${s.grade ? `<span class="chip">${esc(s.grade)}</span>` : ''}</div></div></div>
    <div class="grid g4 stagger">
      <div class="card stat"><div class="k">Worksheets</div><div class="v">${num(st.worksheets)}</div></div>
      <div class="card stat"><div class="k">Average</div><div class="v">${num(st.avg, 1)}${st.avg != null ? '<small>%</small>' : ''}</div></div>
      <div class="card stat"><div class="k">Time per sheet</div><div class="v">${num(st.min_per_sheet, 1)}${st.min_per_sheet != null ? '<small>min</small>' : ''}</div></div>
      <div class="card stat"><div class="k">Best</div><div class="v">${num(st.best, 1)}${st.best != null ? '<small>%</small>' : ''}</div></div>
    </div>
    ${s.trend.length > 1 ? `<div class="grid g2" style="margin-top:12px"><div class="card pad"><div class="ch">Score</div>${lineChart(s.trend.map(t => t.pct), s.trend.map(t => t.label), 100, '%')}</div>
      <div class="card pad"><div class="ch">Minutes per sheet</div>${s.trend.some(t => t.per_sheet != null) ? barChart(s.trend.map(t => t.per_sheet), s.trend.map(t => t.label)) : '<div class="dim" style="padding:40px 0;text-align:center">No times yet</div>'}</div></div>` : ''}
    ${s.skills.length ? `<div class="sec-h"><h2>Skills</h2></div><div class="card pad">${s.skills.slice(0, 6).map((k, i) => `<div class="hbar"><span>${esc(k.skill)}</span><div class="tr"><div class="fl" style="width:${k.pct}%;background:${colorFor(k.pct)};animation-delay:${i * 60}ms"></div></div><b style="text-align:right">${fm(k.pct)}%</b></div>`).join('')}</div>` : ''}
    <div class="sec-h"><h2>Worksheets</h2></div>
    ${s.submissions.length ? wsList(s.submissions.map(x => ({ ...x, student_name: s.name })), false) : emptyState('sheets', 'No worksheets yet', 'Drop a PDF here or use New worksheet.')}
    ${s.notes ? `<div class="sec-h"><h2>Notes</h2></div><div class="card pad" style="white-space:pre-wrap">${esc(s.notes)}</div>` : ''}`);
  bindDrop($('stuDrop'), f => openNew({ file: f, studentId: s.id }));
}
function lineChart(vals, labels, max = 100, unit = '') {
  const W = 520, H = 180, px = 34, n = vals.length, st = (W - px - 8) / Math.max(1, n - 1);
  const y = v => H - 22 - (v / max) * (H - 40);
  const pts = vals.map((v, i) => v == null ? null : [px + i * st, y(v)]);
  const ok = pts.filter(Boolean);
  const d = ok.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('');
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Score trend">
    ${[50, 100].map(v => `<line x1="${px}" x2="${W}" y1="${y(v)}" y2="${y(v)}" stroke="var(--outline-v)" stroke-dasharray="3 5"/><text x="0" y="${y(v) + 4}">${v}${unit}</text>`).join('')}
    ${ok.length > 1 ? `<path d="${d}L${ok.at(-1)[0]} ${H - 22}L${ok[0][0]} ${H - 22}Z" fill="var(--primary)" opacity=".08"/><path class="draw" d="${d}" fill="none" stroke="var(--primary)" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>` : ''}
    ${pts.map((p, i) => p ? `<circle class="pop" style="animation-delay:${300 + i * 40}ms" cx="${p[0]}" cy="${p[1]}" r="4.5" fill="var(--s-low)" stroke="${colorFor(vals[i])}" stroke-width="2.5"><title>${esc(labels[i] || '')} ${fm(vals[i])}${unit}</title></circle>` : '').join('')}</svg>`;
}
function barChart(vals, labels, unit = 'min') {
  const W = 520, H = 180, n = vals.length, bw = (W - 10) / n, max = Math.max(1, ...vals.filter(v => v != null));
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Minutes per sheet">${vals.map((v, i) => {
    const h = v == null ? 0 : (v / max) * (H - 44), x = 5 + i * bw + bw * 0.2;
    return `${v == null ? '' : `<rect class="barg" style="animation-delay:${i * 40}ms" x="${x}" y="${H - 22 - h}" width="${bw * 0.6}" height="${Math.max(2, h)}" rx="${Math.min(8, bw * 0.3)}" fill="var(--primary)" opacity=".85"><title>${esc(labels[i] || '')} ${fm(v)} ${unit}</title></rect><text x="${x + bw * 0.3}" y="${H - 28 - h}" text-anchor="middle">${fm(v)}</text>`}`;
  }).join('')}</svg>`;
}

/* ============================================================ insights */
async function pInsights() {
  shell('insights', 'Insights', { actions: `<div class="menu-wrap" style="margin-left:auto"><button class="btn tonal" data-act="exportMenu">${ic('download', 20)}Export</button></div>` });
  const o = S.ov;
  const W = 760, H = 200, weeks = o.weeks || [], bw = (W - 20) / Math.max(1, weeks.length), max = Math.max(3, ...weeks.map(w => w.count));
  const goal = (label, v, target, unit, dec = 1) => {
    const met = v != null && target != null && v >= target;
    return `<div class="card stat"><div class="k">${label}</div><div class="v" ${met ? 'style="color:var(--good)"' : ''}>${num(v, dec)}${v != null ? `<small>${unit}</small>` : ''}</div>
      ${target != null ? `<div class="progress" style="margin-top:12px"><i style="width:${Math.min(100, (v || 0) / target * 100)}%;${met ? 'background:var(--good-dot)' : ''}"></i></div><div class="dim" style="font-size:12px;margin-top:6px">Goal ${target}${unit}</div>` : ''}</div>`;
  };
  render(`
    <div class="grid g4 stagger">
      ${goal('AI agreement', o.agreement, 95, '%')}
      ${goal('Time saved', o.time_saved_pct, 50, '%')}
      ${goal('Average score', o.avg_score, null, '%')}
      ${goal('Time per sheet', o.min_per_sheet, null, ' min')}
    </div>
    <div class="card pad" style="margin-top:12px"><div class="ch">Worksheets per week</div>
      <svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Worksheets per week">${weeks.map((w, i) => {
        const h = (w.count / max) * (H - 50), x = 10 + i * bw + bw * 0.25;
        return `<rect class="barg" style="animation-delay:${i * 45}ms" x="${x}" y="${H - 24 - h}" width="${bw * 0.5}" height="${Math.max(3, h)}" rx="8" fill="${i === weeks.length - 1 ? 'var(--primary)' : 'var(--primary-c)'}"/>
          ${w.count ? `<text x="${x + bw * 0.25}" y="${H - 30 - h}" text-anchor="middle" style="font-weight:600;fill:var(--on-s)">${w.count}</text>` : ''}
          <text x="${x + bw * 0.25}" y="${H - 6}" text-anchor="middle">${new Date((w.start + 7 * 86400) * 1000).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}</text>`;
      }).join('')}</svg></div>
    <div class="grid g2" style="margin-top:12px">
      <div class="card pad"><div class="ch">By level</div>${(o.by_level || []).length ? o.by_level.map((l, i) => `<div class="hbar"><span><span class="chip prim" style="height:24px">${esc(l.level)}</span>${l.min_per_sheet != null ? `<span class="dim" style="font-size:12px;margin-left:8px">${fm(l.min_per_sheet)} min</span>` : ''}</span><div class="tr"><div class="fl" style="width:${l.avg}%;background:${colorFor(l.avg)};animation-delay:${i * 60}ms"></div></div><b style="text-align:right">${fm(l.avg)}%</b></div>`).join('') : '<div class="dim">No data yet</div>'}</div>
      <div class="card pad"><div class="ch">Where marks are lost</div>${(o.skills || []).length ? o.skills.map((k, i) => { const mx = o.skills[0].lost || 1; return `<div class="hbar"><span title="${esc(k.skill)}">${esc(k.skill)}</span><div class="tr"><div class="fl" style="width:${100 * k.lost / mx}%;background:var(--bad-dot);animation-delay:${i * 60}ms"></div></div><b style="text-align:right">${fm(k.lost)}</b></div>`; }).join('') : '<div class="dim">No data yet</div>'}</div>
    </div>`);
}

/* ============================================================ settings */
const MODELS = ['gemini-3.5-flash', 'gemini-3.8-flash', 'gemini-3.5-flash-lite', 'gemini-3.1-flash-lite', 'gemini-2.5-flash'];
async function pSettings() {
  shell('settings', 'Settings');
  const s = await api('/api/settings');
  S.settings = s;
  const sw = (k, on) => `<button class="switch ${on ? 'on' : ''}" data-act="toggle" data-arg="${k}" role="switch" aria-checked="${on}" aria-label="${k}"></button>`;
  render(`<div class="set">
    <div class="card grp"><h3>AI</h3>
      <div class="srow"><div class="lb"><b>Gemini API key</b><span>${s.gemini_key_set ? 'Saved ' + esc(s.gemini_key_hint) : 'Not set'}</span></div>
        <input class="input sm" id="keyIn" type="password" placeholder="Paste key" style="max-width:240px" autocomplete="off"><button class="btn tonal" data-act="saveKey">Save</button></div>
      <div class="srow"><div class="lb"><b>Model</b></div><select class="input sm" id="modelSel" data-set="gemini_model" style="max-width:240px">${[...new Set([s.gemini_model, ...MODELS])].map(m => `<option ${m === s.gemini_model ? 'selected' : ''}>${esc(m)}</option>`).join('')}</select></div>
      <div class="srow"><div class="lb"><b>Connection</b><span id="testOut">${s.ai_provider === 'demo' ? 'Demo mode is on' : ''}</span></div><button class="btn outlined" data-act="testAI">${ic('bolt', 18)}Test</button></div>
      <div class="srow"><div class="lb"><b>Demo mode</b><span>Grade sample worksheets without a key</span></div>${sw('demo', s.ai_provider === 'demo')}</div>
    </div>
    <div class="card grp"><h3>Grading</h3>
      <div class="srow"><div class="lb"><b>Send to review below</b><span>AI confidence</span></div><input type="range" min="50" max="99" value="${Math.round(s.review_threshold * 100)}" id="thr" aria-label="Review threshold"><b id="thrV" style="width:44px;text-align:right">${Math.round(s.review_threshold * 100)}%</b></div>
      <div class="srow" style="align-items:flex-start"><div class="lb"><b>Marking rules</b><span>Added to every grading</span></div><textarea class="input" data-set="extra_instructions" rows="3" style="max-width:320px" placeholder="e.g. Fractions must be simplified">${esc(s.extra_instructions)}</textarea></div>
    </div>
    <div class="card grp"><h3>Corrections PDF</h3>
      <div class="srow"><div class="lb"><b>Worked solutions</b></div>${sw('corrections_worked_solutions', s.corrections_worked_solutions)}</div>
      <div class="srow"><div class="lb"><b>Marked pages</b></div>${sw('corrections_include_pages', s.corrections_include_pages)}</div>
    </div>
    <div class="card grp"><h3>Centre</h3>
      <div class="srow"><div class="lb"><b>Centre name</b></div><input class="input sm" data-set="centre_name" value="${esc(s.centre_name)}" style="max-width:280px"></div>
      <div class="srow"><div class="lb"><b>Your name</b></div><input class="input sm" data-set="tutor_name" value="${esc(s.tutor_name)}" style="max-width:280px"></div>
      <div class="srow"><div class="lb"><b>Minutes to mark a page by hand</b><span>For time saved</span></div><input class="input sm" type="number" min="0.1" step="0.1" data-set="manual_minutes_per_page" value="${s.manual_minutes_per_page}" style="max-width:110px"></div>
    </div>
    <div class="card grp"><h3>Data</h3>
      <div class="srow"><div class="lb"><b>Export</b><span>Spreadsheets</span></div><a class="btn text" href="/api/export/submissions.csv">Worksheets</a><a class="btn text" href="/api/export/questions.csv">Questions</a></div>
      <div class="srow"><div class="lb"><b>Version</b><span>Kumark ${esc(s.version)} · PDF edition</span></div></div>
    </div></div>`);
  const thr = $('thr');
  thr.addEventListener('input', () => { $('thrV').textContent = thr.value + '%'; });
  thr.addEventListener('change', () => saveSetting('review_threshold', +thr.value / 100));
  document.querySelectorAll('[data-set]').forEach(el => el.addEventListener('change', () => {
    if (el.dataset.set === 'manual_minutes_per_page' && !(+el.value > 0)) { el.value = S.settings.manual_minutes_per_page; return snack('Enter a number above 0', true); }
    saveSetting(el.dataset.set, el.value);
  }));
  $('keyIn').addEventListener('keydown', e => { if (e.key === 'Enter') A.saveKey(); });
  if (s.ai_provider !== 'demo' && s.gemini_key_set) {
    api('/api/ai/models').then(r => {
      const sel = $('modelSel');
      if (sel && r.models.length) sel.innerHTML = [...new Set([s.gemini_model, ...r.models])].map(m => `<option ${m === s.gemini_model ? 'selected' : ''}>${esc(m)}</option>`).join('');
    }).catch(() => { });
  }
}
async function saveSetting(k, v) {
  try { S.settings = await post('/api/settings', { [k]: v }); snack('Saved'); } catch (e) { fail(e); }
}

/* ============================================================ dialogs */
function openDialog(html) { $('dialog').innerHTML = html; $('dialog').classList.add('show'); $('scrim').classList.add('show'); }
function closeOverlays(all) {
  $('dialog').classList.remove('show'); $('palette').classList.remove('show'); $('scrim').classList.remove('show');
  S.dlg = null;
  if (all) { S.menu = null; document.querySelectorAll('.menu').forEach(m => m.remove()); }
}
function confirmDlg(title, body, label, onYes) {
  S.dlg = { kind: 'confirm', onYes };
  openDialog(`<div class="dh"><h2>${title}</h2></div><div class="db"><p class="dim" style="margin:0">${body}</p></div>
    <div class="df"><button class="btn text" data-act="closeDlg">Cancel</button><button class="btn filled" style="background:var(--bad);color:#fff" data-act="confirmYes">${label}</button></div>`);
}
function studentDlg(s) {
  S.dlg = { kind: 'student', id: s ? s.id : null };
  openDialog(`<div class="dh"><h2>${s ? 'Edit student' : 'Add student'}</h2></div>
    <div class="db"><div class="grid" style="gap:16px">
      <div><label class="label" for="sName">Name</label><input class="input" id="sName" value="${esc(s ? s.name : '')}" placeholder="First name and last initial" autocomplete="off"></div>
      <div class="grid g2"><div><label class="label" for="sLevel">Level</label><input class="input" id="sLevel" value="${esc(s ? s.level : '')}" placeholder="Optional"></div>
      <div><label class="label" for="sGrade">Grade</label><input class="input" id="sGrade" value="${esc(s ? s.grade : '')}" placeholder="Optional"></div></div>
      ${s ? `<div><label class="label" for="sNext">Next sheet</label><input class="input" id="sNext" type="number" min="1" value="${s.next_sheet}"></div><div><label class="label" for="sNotes">Notes</label><textarea class="input" id="sNotes" rows="3">${esc(s.notes || '')}</textarea></div>` : ''}
    </div></div>
    <div class="df">${s ? `<button class="btn text danger" style="margin-right:auto" data-act="delStudent">Delete</button>` : ''}<button class="btn text" data-act="closeDlg">Cancel</button><button class="btn filled" data-act="saveStudent">${s ? 'Save' : 'Add'}</button></div>`);
  setTimeout(() => { const n = $('sName'); n.focus(); n.setSelectionRange(n.value.length, n.value.length); }, 80);
  $('dialog').querySelectorAll('input').forEach(i => i.addEventListener('keydown', e => { if (e.key === 'Enter') A.saveStudent(); }));
}
function detailsDlg(sub) {
  S.dlg = { kind: 'details' };
  openDialog(`<div class="dh"><h2>Worksheet details</h2></div>
    <div class="db"><div class="grid g2" style="gap:16px">
      <div><label class="label" for="dLevel">Level</label><input class="input" id="dLevel" value="${esc(sub.level || '')}"></div>
      <div><label class="label" for="dMin">Minutes</label><input class="input" id="dMin" type="number" min="1" value="${sub.minutes ?? ''}"></div>
      <div><label class="label" for="dFirst">First sheet</label><input class="input" id="dFirst" type="number" min="1" value="${sub.first_sheet ?? ''}"></div>
      <div><label class="label" for="dCount">Sheets</label><input class="input" id="dCount" type="number" min="1" max="50" value="${sub.sheet_count ?? ''}"></div>
    </div></div>
    <div class="df"><button class="btn text" data-act="closeDlg">Cancel</button><button class="btn filled" data-act="saveDetails">Save</button></div>`);
  $('dialog').querySelectorAll('input').forEach(i => i.addEventListener('keydown', e => { if (e.key === 'Enter') A.saveDetails(); }));
}

/* palette */
function palItems() {
  const q = $('palInput').value.toLowerCase().trim();
  const pages = [['Home', 'home', '#/'], ['Students', 'users', '#/students'], ['Worksheets', 'sheets', '#/worksheets'], ['Review', 'inbox', '#/review'], ['Insights', 'chart', '#/insights'], ['Settings', 'settings', '#/settings']].map(([l, i, h]) => ({ l, i, run: () => go(h) }));
  const acts = [{ l: 'New worksheet', i: 'plus', run: () => openNew() }, { l: 'Add student', i: 'users', run: () => studentDlg() }];
  const stu = (S.students || []).map(s => ({ l: s.name, i: 'users', sub: s.level ? 'Level ' + s.level : '', run: () => go(`#/students/${s.id}`) }));
  const rec = ((S.ov && S.ov.recent) || []).map(r => ({ l: r.student_name + (sheets(r) ? ' · ' + sheets(r) : ''), i: 'sheets', sub: ago(r.created_at), run: () => go(`#/w/${r.id}`) }));
  const all = [...acts, ...stu, ...rec, ...pages];
  return (q ? all.filter(x => x.l.toLowerCase().includes(q)) : [...acts, ...pages, ...rec.slice(0, 4)]).slice(0, 12);
}
function drawPal() {
  const it = palItems();
  S.palIdx = Math.max(0, Math.min(S.palIdx, it.length - 1));
  $('palList').innerHTML = it.map((x, i) => `<button class="pal-i ${i === S.palIdx ? 'on' : ''}" data-act="palRun" data-arg="${i}">${ic(x.i, 20)}<span>${esc(x.l)}</span>${x.sub ? `<small>${esc(x.sub)}</small>` : ''}</button>`).join('') || '<div class="empty" style="padding:24px">No results</div>';
}
async function openPal() {
  try { await loadStudents(); } catch (e) { }
  $('palette').classList.add('show'); $('scrim').classList.add('show');
  $('palInput').value = ''; S.palIdx = 0; drawPal();
  setTimeout(() => $('palInput').focus(), 40);
}
$('palIc').innerHTML = ic('search', 20);
$('dropIc').innerHTML = ic('upload', 48, 1.8);
$('palInput').addEventListener('input', () => { S.palIdx = 0; drawPal(); });
$('palInput').addEventListener('keydown', e => {
  const it = palItems();
  if (e.key === 'ArrowDown') { S.palIdx++; drawPal(); e.preventDefault(); }
  else if (e.key === 'ArrowUp') { S.palIdx--; drawPal(); e.preventDefault(); }
  else if (e.key === 'Enter' && it[S.palIdx]) { const r = it[S.palIdx].run; closeOverlays(); r(); }
});

/* ============================================================ actions */
const A = {
  theme: () => {
    const d = document.documentElement; d.dataset.theme = d.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('kumark-theme', d.dataset.theme); } catch (e) { }
    const b = document.querySelector('[data-act=theme]'); if (b) b.innerHTML = ic(d.dataset.theme === 'dark' ? 'sun' : 'moon', 20);
    $('rail')._html = null;
  },
  palette: () => openPal(),
  palRun: a => { const it = palItems()[+a]; closeOverlays(); if (it) it.run(); },
  closeDlg: () => closeOverlays(),
  confirmYes: () => { const f = S.dlg && S.dlg.onYes; closeOverlays(); if (f) f(); },
  newWs: () => openNew(),
  newWsFor: a => openNew({ studentId: +a }),
  pickStu: a => pickStudent(+a),
  addStuShow: () => { S.dlg.adding = true; drawNew(); },
  addStuInline: async () => {
    const n = $('newName'); const name = n ? n.value.trim() : '';
    if (!name) return snack('Enter a name', true);
    try { const s = await post('/api/students', { name }); await loadStudents(true); S.dlg.q = ''; pickStudent(s.id); snack(`${s.name} added`); } catch (e) { fail(e); }
  },
  clearFile: () => { S.dlg.file = null; drawNew(); },
  addStudent: () => studentDlg(),
  stuMenu: (a, el) => toggleMenu(el, 'stu', `<button data-act="editStudent">${ic('edit', 20)}Edit</button><hr><button class="danger" data-act="delStudent">${ic('trash', 20)}Delete</button>`),
  editStudent: () => { closeMenus(); studentDlg(S.stu); },
  saveStudent: async () => {
    const id = S.dlg && S.dlg.id;
    const body = { name: $('sName').value, level: $('sLevel').value.trim(), grade: $('sGrade').value };
    if (id) { body.next_sheet = $('sNext').value; body.notes = $('sNotes').value; }
    if (!body.name.trim()) return snack('Enter a name', true);
    try { const s = id ? await post(`/api/students/${id}`, body) : await post('/api/students', body); closeOverlays(); S.students = null; snack(id ? 'Saved' : `${s.name} added`); router(); } catch (e) { fail(e); }
  },
  delStudent: () => {
    closeMenus();
    const s = S.stu || {}, id = (S.dlg && S.dlg.id) || s.id;
    confirmDlg('Delete student?', 'Their worksheets and marks are deleted too.', 'Delete', async () => { try { await post(`/api/students/${id}/delete`); S.students = null; snack('Deleted'); go('#/students'); } catch (e) { fail(e); } });
  },
  pg: a => { const W = S.ws; W.page = Math.max(0, Math.min(W.sub.pages.length - 1, W.page + +a)); W.sel = null; refreshPanels(); },
  pgTo: a => { S.ws.page = +a; S.ws.sel = null; refreshPanels(); },
  selQ: a => selectQ(+a),
  mark: a => { const [id, v] = a.split('|'); setMark(+id, +v); },
  approve: async (a, el) => {
    if (el) { el.disabled = true; el.innerHTML = '<span class="spinner" style="width:18px;height:18px;border-width:2px;border-top-color:var(--on-primary)"></span>Approving'; }
    try { S.ws.sub = await post(`/api/submissions/${S.ws.id}/approve`, { tutor_seconds: (Date.now() - S.ws.t0) / 1000 }); await meta(); snack('Approved'); drawWs(false); }
    catch (e) { fail(e); drawWs(false); }
  },
  wsMenu: (a, el) => toggleMenu(el, 'ws', wsMenu(S.ws.sub).replace(/^<div class="menu" id="wsMenuEl">|<\/div>$/g, '')),
  exportMenu: (a, el) => toggleMenu(el, 'exp', `<a href="/api/export/submissions.csv">${ic('download', 20)}Worksheets (CSV)</a><a href="/api/export/questions.csv">${ic('download', 20)}Questions (CSV)</a>`),
  editDetails: () => { closeMenus(); detailsDlg(S.ws.sub); },
  saveDetails: async () => {
    const body = { level: $('dLevel').value, minutes: $('dMin').value, first_sheet: $('dFirst').value, sheet_count: $('dCount').value };
    try { S.ws.sub = await post(`/api/submissions/${S.ws.id}/details`, body); closeOverlays(); snack('Saved'); drawWs(false); } catch (e) { fail(e); }
  },
  saveMissing: async () => {
    const body = {};
    document.querySelectorAll('[data-miss]').forEach(i => { if (i.value.trim()) body[i.dataset.miss] = i.value.trim(); });
    if (!Object.keys(body).length) return snack('Fill in at least one field', true);
    try { S.ws.sub = await post(`/api/submissions/${S.ws.id}/details`, body); snack('Saved'); drawWs(false); } catch (e) { fail(e); }
  },
  reopen: async () => { closeMenus(); try { S.ws.sub = await post(`/api/submissions/${S.ws.id}/reopen`); snack('Reopened'); drawWs(false); } catch (e) { fail(e); } },
  regrade: () => { closeMenus(); confirmDlg('Grade again?', 'Your mark changes on this worksheet will be replaced.', 'Grade again', async () => { try { S.ws.sub = await post(`/api/submissions/${S.ws.id}/regrade`); drawWs(true); } catch (e) { fail(e); } }); },
  retry: async () => { try { S.ws.sub = await post(`/api/submissions/${S.ws.id}/retry`); drawWs(true); } catch (e) { fail(e); } },
  delWs: () => { closeMenus(); const id = S.ws.id; confirmDlg('Delete worksheet?', 'The PDF, marks and corrections are removed.', 'Delete', async () => { try { await post(`/api/submissions/${id}/delete`); snack('Deleted'); go('#/worksheets'); } catch (e) { fail(e); } }); },
  rvMark: a => { const [id, v] = a.split('|'); rvDecide(+id, +v); },
  toggle: (a, el) => {
    const on = !el.classList.contains('on');
    el.classList.toggle('on', on); el.setAttribute('aria-checked', on);
    if (a === 'demo') { saveSetting('ai_provider', on ? 'demo' : 'gemini').then(() => { const t = $('testOut'); if (t) t.textContent = on ? 'Demo mode is on' : ''; }); }
    else saveSetting(a, on);
  },
  saveKey: async () => {
    const v = $('keyIn').value.trim();
    if (!v) return snack('Paste a key first', true);
    try { await post('/api/settings', { gemini_api_key_new: v, ai_provider: 'gemini' }); snack('Key saved'); await meta(); pSettings(); } catch (e) { fail(e); }
  },
  testAI: async (a, el) => {
    const out = $('testOut'); el.disabled = true; out.innerHTML = '<span class="spinner" style="display:inline-block;width:14px;height:14px;border-width:2px;vertical-align:-2px"></span> Testing…';
    try { const r = await post('/api/ai/test'); out.innerHTML = `<span style="color:var(--good);font-weight:600">Connected</span> · ${esc(r.model)}${r.switched_from ? ' (switched automatically)' : ''}`; if (r.switched_from) { const sel = $('modelSel'); if (sel) { if (![...sel.options].some(o => o.value === r.model)) sel.add(new Option(r.model)); sel.value = r.model; } } }
    catch (e) { out.innerHTML = `<span style="color:var(--bad)">${esc(e.message)}</span>`; }
    finally { el.disabled = false; }
  },
};
function closeMenus() { S.menu = null; document.querySelectorAll('.menu').forEach(m => m.remove()); }
function toggleMenu(btn, key, html) {
  const open = S.menu === key;
  closeMenus();
  if (open) return;
  S.menu = key;
  const m = document.createElement('div');
  m.className = 'menu'; m.innerHTML = html;
  btn.closest('.menu-wrap').appendChild(m);
}

/* ============================================================ global events */
document.addEventListener('click', e => {
  const a = e.target.closest('[data-act]');
  const inMenu = e.target.closest('.menu');
  if (a && !a.disabled && A[a.dataset.act]) {
    if (a.tagName !== 'LABEL') e.preventDefault();
    A[a.dataset.act](a.dataset.arg, a, e);
    if (inMenu) closeMenus();
    return;
  }
  if (inMenu && e.target.closest('a')) { setTimeout(closeMenus, 0); return; }
  if (!e.target.closest('.menu-wrap')) closeMenus();
  const q = e.target.closest('[data-q]');
  if (q && !e.target.closest('button,textarea,a')) selectQ(+q.dataset.q, false);
});
$('scrim').addEventListener('click', () => { if (!(S.dlg && S.dlg.uploading)) closeOverlays(); });
document.addEventListener('focusout', async e => {
  const t = e.target;
  if (!t.dataset || !t.dataset.fb || !S.ws) return;
  const q = S.ws.sub.pages.flatMap(p => p.questions).find(x => x.id === +t.dataset.fb);
  if (!q || (q.feedback || '') === t.value) return;
  try { const sub = await post(`/api/questions/${q.id}`, { feedback: t.value }); if (S.ws) S.ws.sub = sub; snack('Feedback saved'); } catch (err) { fail(err); }
});
document.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openPal(); return; }
  if (e.key === 'Escape') { if (S.menu) return closeMenus(); if (!(S.dlg && S.dlg.uploading)) closeOverlays(); return; }
  const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName);
  if (typing || $('dialog').classList.contains('show') || $('palette').classList.contains('show')) return;
  if (e.key.toLowerCase() === 'n' && !e.ctrlKey && !e.metaKey) { openNew(); return; }
  const W = S.ws;
  if (W && W.sub && !busy(W.sub.status) && W.sub.pages.length) {
    const qs = W.sub.pages[W.page].questions, i = qs.findIndex(q => q.id === W.sel);
    if (e.key === 'ArrowRight') A.pg(1);
    else if (e.key === 'ArrowLeft') A.pg(-1);
    else if (e.key === 'ArrowDown' && qs.length) { e.preventDefault(); selectQ(qs[Math.min(qs.length - 1, i + 1)].id); }
    else if (e.key === 'ArrowUp' && qs.length) { e.preventDefault(); selectQ(qs[Math.max(0, i - 1)].id); }
    else if (W.sel && W.sub.status !== 'approved' && ['1', 'h', '0'].includes(e.key.toLowerCase())) setMark(W.sel, e.key === '1' ? 1 : e.key === '0' ? 0 : 0.5);
  }
  if (S.route === '#/review' && S.review && S.review.length) {
    const m = { '1': 1, h: 0.5, '0': 0 }[e.key.toLowerCase()];
    if (m !== undefined) rvDecide(S.review[0].id, m);
  }
});
let dragDepth = 0;
const hideDropAll = () => { dragDepth = 0; $('dropall').classList.remove('show'); };
window.addEventListener('dragenter', e => { if (e.dataTransfer && [...e.dataTransfer.types].includes('Files') && !$('dialog').classList.contains('show')) { dragDepth++; $('dropall').classList.add('show'); } });
window.addEventListener('dragleave', () => { dragDepth = Math.max(0, dragDepth - 1); if (!dragDepth) $('dropall').classList.remove('show'); });
window.addEventListener('dragover', e => e.preventDefault());
window.addEventListener('drop', e => {
  e.preventDefault(); hideDropAll();
  const f = e.dataTransfer && e.dataTransfer.files[0];
  if (!f || !checkPdf(f)) return;
  if (S.dlg && S.dlg.kind === 'new' && !S.dlg.uploading) { S.dlg.file = f; drawNew(); maybeUpload(); return; }
  const m = S.route.match(/^#\/students\/(\d+)$/);
  openNew({ file: f, studentId: m ? +m[1] : null });
});
window.addEventListener('error', e => { if (e.message && !/ResizeObserver|Script error/.test(e.message)) snack('Something went wrong. Refresh the page.', true); });
window.addEventListener('unhandledrejection', e => { fail(e.reason || 'Something went wrong'); });

router();
