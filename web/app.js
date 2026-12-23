/* Kumark 2 — web app */
'use strict';

/* ================================================================ icons */
const IC = {
  home: '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/>',
  grade: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="m9 14 2 2 4-4"/>',
  stack: '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
  inbox: '<path d="M4 13h4l2 3h4l2-3h4"/><path d="M5.5 5h13L21 13v6a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-6z"/>',
  users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.5 3.4-5.5 6.5-5.5s5.7 2 6.5 5.5"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18.5 14.8c1.6.8 2.7 2.6 3 5.2"/>',
  chart: '<path d="M4 20V11M10 20V5M16 20v-6M21 20H3"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  upload: '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/>',
  download: '<path d="M12 4v12M7 11l5 5 5-5"/><path d="M4 20h16"/>',
  check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
  x: '<path d="M6 6l12 12M18 6 6 18"/>',
  chevR: '<path d="m9 6 6 6-6 6"/>', chevL: '<path d="m15 6-6 6 6 6"/>', chevD: '<path d="m6 9 6 6 6-6"/>',
  left: '<path d="M19 12H5M11 6l-6 6 6 6"/>', right: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  sparkle: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.7 1.8 1.8.7-1.8.7L19 20l-.7-1.8-1.8-.7 1.8-.7z"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
  file: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>',
  trash: '<path d="M4 7h16M10 11v6M14 11v6"/><path d="M6 7l1 13h10l1-13M9 7V4h6v3"/>',
  refresh: '<path d="M20 11a8 8 0 0 0-14.9-3.5M4 4v4h4"/><path d="M4 13a8 8 0 0 0 14.9 3.5M20 20v-4h-4"/>',
  more: '<circle cx="5" cy="12" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="19" cy="12" r="1.3"/>',
  moon: '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  key: '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M17 6l3 3M15 8l2 2"/>',
  bolt: '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
  menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
  eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  edit: '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13.5 6.5 4 4"/>',
  ext: '<path d="M14 4h6v6M20 4l-9 9"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
  alert: '<path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9 2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>',
  book: '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19a2 2 0 0 1 2-2h13"/>',
  cmd: '<path d="M9 6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3z"/>',
  printer: '<path d="M7 9V3.5h10V9"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v6.5H7z"/>',
};
const ic = (n, s = 18, w = 1.8) => `<svg class="ic" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n] || ''}</svg>`;
const LOGO = `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>`;

/* ================================================================ helpers */
const $ = id => document.getElementById(id);
const view = $('view');
const S = { ov: null, settings: null, students: [], route: '', poll: null, pending: null, ws: null, palIdx: 0 };
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fm = v => v == null ? '–' : (Number.isInteger(+v) ? String(+v) : String(+(+v).toFixed(1)));
const pctOf = (s, m) => m ? Math.round(1000 * s / m) / 10 : null;
const hue = n => [...String(n || '?')].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 360, 7);
const ini = n => String(n || '?').trim().split(/\s+/).map(w => w[0]).join('').slice(0, 2).toUpperCase();
const avatar = (name, cls = '') => `<span class="av ${cls}" style="--h:${hue(name)}">${esc(ini(name))}</span>`;
const ago = t => { if (!t) return ''; const m = (Date.now() / 1000 - t) / 60; return m < 1 ? 'just now' : m < 60 ? `${Math.round(m)}m ago` : m < 1440 ? `${Math.round(m / 60)}h ago` : m < 10080 ? `${Math.round(m / 1440)}d ago` : new Date(t * 1000).toLocaleDateString(); };
const dateShort = t => new Date(t * 1000).toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
const scoreColor = p => p == null ? 'var(--faint)' : p >= 90 ? 'var(--good)' : p >= 70 ? 'var(--half)' : 'var(--bad)';
const markCls = m => m >= 1 ? 'good' : m > 0 ? 'half' : 'bad';
const markGlyph = m => m >= 1 ? '✓' : m > 0 ? '½' : '✕';
const sheetsLabel = s => s.level ? `Level ${esc(s.level)}${s.first_sheet ? ` · ${s.first_sheet}${s.sheet_count > 1 ? '–' + (s.first_sheet + s.sheet_count - 1) : ''}` : ''}` : 'Worksheets';
const STATUS = {
  uploaded: ['Queued', 'info live'], grading: ['Grading', 'accent live'], needs_review: ['Needs review', 'half'],
  graded: ['Graded', 'info'], approved: ['Approved', 'good'], failed: ['Failed', 'bad'],
};
const status = s => { const [t, c] = STATUS[s] || [s, '']; return `<span class="chip ${c}"><i></i>${t}</span>`; };

async function api(path, body, opts = {}) {
  const init = body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) };
  const r = await fetch(path, { ...init, ...opts });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.error || `${r.status} ${r.statusText}`);
  return d;
}
const post = (p, b = {}) => api(p, b);

function toast(msg, kind = '') {
  const t = document.createElement('div');
  t.className = `toast ${kind}`;
  t.innerHTML = ic(kind === 'bad' ? 'alert' : 'check', 16, 2.2) + `<span>${esc(msg)}</span>`;
  $('toasts').appendChild(t);
  setTimeout(() => { t.classList.add('out'); setTimeout(() => t.remove(), 260); }, kind === 'bad' ? 6500 : 2800);
}
const fail = e => toast(e.message || String(e), 'bad');

function ring(pct, size = 84, stroke = 8, label = null, sub = '') {
  const r = (size - stroke) / 2, c = 2 * Math.PI * r, p = pct == null ? 0 : Math.max(0, Math.min(100, pct));
  const id = 'g' + Math.random().toString(36).slice(2, 8);
  return `<div class="ring" style="width:${size}px;height:${size}px"><svg width="${size}" height="${size}"><defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5146E5"/><stop offset="1" stop-color="#C05CFF"/></linearGradient></defs>
  <circle cx="${size / 2}" cy="${size / 2}" r="${r}" fill="none" stroke="var(--surface-3)" stroke-width="${stroke}"/>
  <circle class="arc" cx="${size / 2}" cy="${size / 2}" r="${r}" fill="none" stroke="${pct == null ? 'transparent' : `url(#${id})`}" stroke-width="${stroke}" stroke-linecap="round" stroke-dasharray="${c}" stroke-dashoffset="${c}" data-off="${c * (1 - p / 100)}"/></svg>
  <div class="lab">${label ?? `<b>${pct == null ? '–' : Math.round(p) + '%'}</b>`}${sub ? `<span>${sub}</span>` : ''}</div></div>`;
}
function spark(vals, w = 90, h = 30, color = 'var(--accent)') {
  const v = vals.filter(x => x != null);
  if (v.length < 2) return '';
  const lo = Math.min(...v, 50), hi = Math.max(...v, 100), st = w / (v.length - 1);
  const pts = v.map((x, i) => [i * st, h - 3 - (x - lo) / Math.max(1, hi - lo) * (h - 6)]);
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('');
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none"><path class="line-draw" d="${d}" stroke="${color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="${pts.at(-1)[0]}" cy="${pts.at(-1)[1]}" r="2.6" fill="${color}"/></svg>`;
}
function animate() {
  requestAnimationFrame(() => {
    document.querySelectorAll('.ring .arc[data-off]').forEach(a => { a.style.strokeDashoffset = a.dataset.off; });
    document.querySelectorAll('[data-count]').forEach(el => {
      const to = parseFloat(el.dataset.count), dec = +(el.dataset.dec || 0), t0 = performance.now(), dur = 900;
      if (isNaN(to)) return;
      const step = now => { const k = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - k, 3); el.textContent = (to * e).toFixed(dec); if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    });
  });
}
const enter = html => `<div class="enter">${html}</div>`;
function stagger(root = view) { root.querySelectorAll('.enter > *').forEach((el, i) => el.style.setProperty('--i', Math.min(i, 12))); }
function render(html) { view.innerHTML = html; stagger(); animate(); }

/* ================================================================ shell */
const NAV = [
  ['Workspace', [['overview', 'Overview', 'home', '#/'], ['grade', 'Grade', 'grade', '#/grade'], ['worksheets', 'Worksheets', 'stack', '#/worksheets'], ['review', 'Review', 'inbox', '#/review'], ['students', 'Students', 'users', '#/students']]],
  ['Analyze', [['insights', 'Insights', 'chart', '#/insights']]],
];
function shell(active, crumbs) {
  const o = S.ov || {}, st = S.settings || {};
  const aiOk = st.ai_provider === 'demo' || st.gemini_key_set;
  $('side').innerHTML = `
  <div class="brand"><div class="mark">${LOGO}</div><b>Kumark</b><span class="ver">v${esc(st.version || '2')}</span></div>
  <div class="ws"><span class="dot">${esc(ini(st.centre_name || 'K'))}</span><b>${esc(st.centre_name || 'Kumark')}</b></div>
  ${NAV.map(([h, items]) => `<div class="nav-h">${h}</div><nav class="nav">${items.map(([k, l, i, href]) => `<a href="${href}" class="${active === k ? 'on' : ''}">${ic(i, 17)}${l}${k === 'review' && o.pending_review ? `<span class="count">${o.pending_review}</span>` : ''}${k === 'worksheets' && o.in_progress ? `<span class="count soft">${o.in_progress}</span>` : ''}</a>`).join('')}</nav>`).join('')}
  <div class="side-foot">
    <a class="ai-pill" href="#/settings"><span class="pulse ${aiOk ? '' : 'off'}"></span><div><b style="font-weight:550">${st.ai_provider === 'demo' ? 'Demo AI' : 'Gemini'}</b><small>${st.ai_provider === 'demo' ? 'Sample worksheets only' : aiOk ? esc(st.gemini_model) : 'Add your API key'}</small></div></a>
    <div class="side-row"><a class="btn btn-ghost btn-sm" style="flex:1;justify-content:flex-start" href="#/settings">${ic('settings', 16)} Settings</a><button class="icon-btn" data-act="theme" title="Theme">${ic(document.documentElement.dataset.theme === 'dark' ? 'sun' : 'moon', 17)}</button></div>
  </div>`;
  $('top').innerHTML = `
    <button class="icon-btn menu-btn" data-act="menu">${ic('menu')}</button>
    <div class="crumbs">${crumbs}</div>
    <button class="search" data-act="palette">${ic('search', 16)}<span>Search or jump to…</span><kbd>Ctrl K</kbd></button>
    <a class="btn btn-primary" href="#/grade">${ic('plus', 16, 2.2)} Grade worksheets</a>`;
}
async function refreshMeta() {
  try { const o = await api('/api/overview'); S.ov = o; S.settings = o.settings; } catch (e) { fail(e); }
}

/* ================================================================ router */
const ROUTES = [
  [/^#?\/?$/, () => pOverview()],
  [/^#\/grade(?:\?s=(\d+))?$/, m => pGrade(m[1] ? +m[1] : null)],
  [/^#\/w\/(\d+)$/, m => pWorkspace(+m[1])],
  [/^#\/worksheets(?:\?f=(\w+))?$/, m => pWorksheets(m[1] || '')],
  [/^#\/review$/, () => pReview()],
  [/^#\/students$/, () => pStudents()],
  [/^#\/students\/(\d+)$/, m => pStudent(+m[1])],
  [/^#\/insights$/, () => pInsights()],
  [/^#\/settings$/, () => pSettings()],
];
async function router() {
  clearTimeout(S.poll); S.poll = null; S.ws = null;
  closeAll();
  const h = location.hash || '#/';
  S.route = h;
  await refreshMeta();
  for (const [rx, fn] of ROUTES) {
    const m = h.match(rx);
    if (m) {
      try { await fn(m); } catch (e) { render(`<div class="err">${ic('alert', 16)}<span>${esc(e.message)}</span></div>`); }
      window.scrollTo({ top: 0 });
      return;
    }
  }
  location.hash = '#/';
}
window.addEventListener('hashchange', router);
const go = h => { if (location.hash === h) router(); else location.hash = h; };

/* ================================================================ overview */
async function pOverview() {
  const o = S.ov, st = S.settings;
  shell('overview', `Overview`);
  const needsSetup = !(st.ai_provider === 'demo' || st.gemini_key_set) || !o.students || !o.worksheets;
  const weeks = o.weeks || [];
  const hour = new Date().getHours();
  render(enter(`
  <section class="hero">
    <div class="hero-grid">
      <div>
        <div class="eyebrow">${ic('sparkle', 14)} ${new Date().toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' })}</div>
        <h1>Good ${hour < 12 ? 'morning' : hour < 18 ? 'afternoon' : 'evening'}${st.tutor_name ? ', ' + esc(st.tutor_name.split(' ')[0]) : ''}.<br><em>${o.pending_review ? `${o.pending_review} answer${o.pending_review > 1 ? 's' : ''} to check.` : o.in_progress ? `${o.in_progress} worksheet${o.in_progress > 1 ? 's' : ''} grading now.` : 'Ready to grade.'}</em></h1>
        <p>Upload a student's completed worksheets as a PDF. Kumark solves every question, awards full, half or zero marks, and writes the corrections.</p>
        <div class="row" style="flex-wrap:wrap"><a class="btn btn-primary btn-lg" href="#/grade">${ic('upload', 17)} Grade worksheets</a>${o.pending_review ? `<a class="btn btn-line btn-lg" href="#/review">${ic('inbox', 17)} Review queue</a>` : `<a class="btn btn-line btn-lg" href="#/students">${ic('users', 17)} Students</a>`}</div>
      </div>
      <label class="drop" id="heroDrop"><input type="file" accept="application/pdf,.pdf" hidden id="heroFile"><div class="dz-ic">${ic('upload', 22)}</div><b>Drop a worksheet PDF here</b><span>or click to choose a file · you'll pick the student next</span></label>
    </div>
  </section>
  ${needsSetup ? onboarding(o, st) : ''}
  <div class="grid g4" style="margin-bottom:16px">
    ${kpi('stack', 'Worksheets graded', o.worksheets, '', `<span class="${o.worksheets_week ? 'up' : ''}">+${o.worksheets_week}</span> this week`, spark(weeks.map(w => w.count)))}
    ${kpi('target', 'Average score', o.avg_score, '%', 'across all graded worksheets', spark(weeks.map(w => w.avg), 90, 30, 'var(--good)'), 1)}
    ${kpi('sparkle', 'AI agreement', o.agreement, '%', o.questions_checked ? `${o.questions_checked} questions checked · target 95%` : 'approve worksheets to measure', '', 1)}
    ${kpi('clock', 'Time saved', o.minutes_saved != null ? o.minutes_saved / 60 : null, 'h', o.time_saved_pct != null ? `${fm(o.time_saved_pct)}% less marking time` : 'vs marking by hand', '', 1)}
  </div>
  <div class="grid g-main" style="margin-bottom:16px">
    <div class="card"><div class="card-h"><h3>Grading activity</h3><span class="sub">Last 8 weeks</span></div><div class="card-b">${weekChart(weeks)}</div></div>
    <div class="card"><div class="card-h"><h3>Needs your review</h3><a class="btn btn-ghost btn-sm" href="#/review">Open ${ic('chevR', 14)}</a></div>
      <div style="padding:14px 18px 6px;display:flex;align-items:baseline;gap:8px"><span style="font-size:34px;font-weight:700;letter-spacing:-.03em" data-count="${o.pending_review}">0</span><span class="muted">questions the AI flagged</span></div>
      <div style="padding:0 18px 18px">${o.pending_review ? `<div class="note">${ic('inbox', 16)}<span>Low-confidence answers wait here so a tutor can confirm the mark in one click.</span></div>` : `<div class="note" style="background:var(--good-soft);color:var(--good)">${ic('check', 16)}<span>All caught up. Nothing waiting for review.</span></div>`}</div>
    </div>
  </div>
  <div class="grid g-main">
    <div class="card"><div class="card-h"><h3>Recent worksheets</h3><a class="btn btn-ghost btn-sm" href="#/worksheets">View all ${ic('chevR', 14)}</a></div>
      <div style="margin-top:8px">${o.recent.length ? subTable(o.recent) : `<div class="empty"><div class="glyph">${ic('stack', 24)}</div><h3>No worksheets yet</h3><p>Graded worksheets will show up here.</p></div>`}</div></div>
    <div class="card"><div class="card-h"><h3>Students to watch</h3><span class="sub">avg under 75% lately</span></div>
      <div style="margin-top:8px">${o.attention.length ? o.attention.map(a => `<a class="list-item" href="#/students/${a.id}">${avatar(a.name, 'sm')}<span style="flex:1;font-weight:550">${esc(a.name)}</span><span class="lvl">${esc(a.level)}</span><b style="color:${scoreColor(a.avg)}">${fm(a.avg)}%</b></a>`).join('') : `<div class="empty" style="padding:30px 18px"><p style="margin:0">Everyone is on track.</p></div>`}</div></div>
  </div>`));
  bindFileInput('heroFile', 'heroDrop');
}
function onboarding(o, st) {
  const steps = [
    [st.ai_provider === 'demo' || st.gemini_key_set, 'Connect Gemini', 'Paste your API key in Settings', '#/settings'],
    [o.students > 0, 'Add your students', 'First name and last initial', '#/students'],
    [o.worksheets > 0, 'Grade your first worksheet', 'Upload a PDF, or try a sample', '#/grade'],
  ];
  return `<div class="card" style="margin-bottom:16px"><div class="card-h"><h3>Get set up</h3><span class="sub">${steps.filter(s => s[0]).length} of 3 done</span></div><div class="card-b" style="padding-top:6px">
    ${steps.map(([done, t, d, h], i) => `<a class="check-step ${done ? 'done' : ''}" href="${h}"><span class="n">${done ? ic('check', 14, 2.6) : i + 1}</span><div style="flex:1"><b>${t}</b><div class="faint" style="font-size:12.5px">${d}</div></div>${done ? '' : ic('chevR', 16)}</a>`).join('')}
  </div></div>`;
}
function kpi(icon, label, val, unit, foot, sparkSvg = '', dec = 0) {
  return `<div class="card kpi"><div class="lbl"><span class="ico">${ic(icon, 15)}</span>${label}</div>
    <div class="val num">${val == null ? '–' : `<span data-count="${val}" data-dec="${dec}">0</span>`}${val == null ? '' : `<small>${unit}</small>`}</div>
    <div class="foot">${foot}</div>${sparkSvg ? `<div class="spark">${sparkSvg}</div>` : ''}</div>`;
}
function weekChart(weeks) {
  if (!weeks.length) return '';
  const W = 640, H = 190, pad = 26, bw = (W - pad) / weeks.length;
  const max = Math.max(4, ...weeks.map(w => w.count));
  const bars = weeks.map((w, i) => {
    const h = (w.count / max) * (H - 50), x = pad + i * bw + bw * 0.22, y = H - 24 - h;
    return `<rect class="bar" style="animation-delay:${i * 50}ms" x="${x}" y="${y}" width="${bw * 0.56}" height="${Math.max(h, 2)}" rx="6" fill="url(#bg)"/>
      ${w.count ? `<text x="${x + bw * 0.28}" y="${y - 6}" text-anchor="middle" style="fill:var(--muted);font-weight:600">${w.count}</text>` : ''}
      <text x="${x + bw * 0.28}" y="${H - 6}" text-anchor="middle">${dateShort(w.start + 7 * 86400)}</text>`;
  }).join('');
  const pts = weeks.map((w, i) => w.avg == null ? null : [pad + i * bw + bw / 2, H - 24 - (w.avg / 100) * (H - 50)]).filter(Boolean);
  const line = pts.length > 1 ? `<path class="line-draw" d="${pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]} ${p[1]}`).join('')}" fill="none" stroke="var(--good)" stroke-width="2.2" stroke-linecap="round"/>${pts.map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="3.2" fill="var(--surface)" stroke="var(--good)" stroke-width="2"/>`).join('')}` : '';
  return `<svg class="chart" viewBox="0 0 ${W} ${H}"><defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7C5CFF"/><stop offset="1" stop-color="#5146E5" stop-opacity=".75"/></linearGradient></defs>
    ${[0.25, 0.5, 0.75, 1].map(f => `<line x1="${pad}" x2="${W}" y1="${H - 24 - f * (H - 50)}" y2="${H - 24 - f * (H - 50)}" stroke="var(--border)"/>`).join('')}${bars}${line}</svg>
    <div class="row" style="gap:16px;font-size:12px;color:var(--muted);margin-top:6px"><span class="row" style="gap:6px"><i style="width:10px;height:10px;border-radius:3px;background:var(--grad)"></i>Worksheets</span><span class="row" style="gap:6px"><i style="width:10px;height:2px;background:var(--good)"></i>Average score</span></div>`;
}
function subTable(rows) {
  return `<table class="tbl"><thead><tr><th>Student</th><th>Worksheets</th><th>Score</th><th>Status</th><th style="text-align:right">When</th></tr></thead><tbody>
  ${rows.map(r => { const p = pctOf(r.score, r.max_score); return `<tr data-href="#/w/${r.id}"><td><div class="who">${avatar(r.student_name, 'sm')}<div>${esc(r.student_name)}</div></div></td>
    <td><span class="muted">${sheetsLabel(r)}</span> <span class="faint">· ${r.page_count}p</span></td>
    <td>${p == null ? '<span class="faint">–</span>' : `<div class="scorebar"><div class="track"><div class="fill" style="width:${p}%;background:${scoreColor(p)}"></div></div><b class="num">${fm(r.score)}/${fm(r.max_score)}</b></div>`}</td>
    <td>${status(r.status)}${r.pending_review ? ` <span class="faint" style="font-size:12px">${r.pending_review} to check</span>` : ''}</td><td style="text-align:right" class="faint">${ago(r.created_at)}</td></tr>`; }).join('')}
  </tbody></table>`;
}

/* ================================================================ grade (upload) */
async function pGrade(preStudent) {
  shell('grade', `<span>Workspace</span><span class="sep">/</span>Grade`);
  S.students = (await api('/api/students')).students;
  const g = S.grade = S.grade && S.grade.keep ? S.grade : { studentId: preStudent || (S.students[0] && S.students[0].id) || null, count: 1, file: null };
  g.keep = false;
  if (preStudent) g.studentId = preStudent;
  if (S.pending) { g.file = S.pending; S.pending = null; }
  const st = S.students.find(s => s.id === g.studentId);
  if (st && g._sid !== st.id) { g.level = st.level; g.first = st.next_sheet; g._sid = st.id; }
  const ai = S.settings;
  const aiReady = ai.ai_provider === 'demo' || ai.gemini_key_set;
  render(enter(`
  <div class="page-h"><div><div class="eyebrow">${ic('sparkle', 14)} AI grading</div><h1>Grade worksheets</h1><p>Pick the student and the worksheets, then upload the completed pages as one PDF.</p></div></div>
  ${aiReady ? '' : `<div class="err" style="margin-bottom:16px">${ic('key', 16)}<span>Gemini isn't connected yet. <a href="#/settings" style="text-decoration:underline">Add your API key in Settings</a>, or switch to Demo AI to try a sample.</span></div>`}
  <div class="steps">
    <div class="grid" style="gap:16px">
      <div class="card step-card">
        <div class="step-title ${st ? 'done' : ''}"><span class="n">${st ? ic('check', 13, 2.8) : 1}</span><h3>Student</h3><div style="margin-left:auto"><button class="btn btn-ghost btn-sm" data-act="addStudent">${ic('plus', 14)} New student</button></div></div>
        ${S.students.length ? `<input class="input" id="stuFilter" placeholder="Search students…" style="margin-bottom:10px">
        <div class="picker" id="picker">${pickerHtml(g.studentId, '')}</div>` : `<div class="empty" style="padding:24px"><p style="margin:0 0 12px">Add a student to start.</p><button class="btn btn-primary" data-act="addStudent">${ic('plus', 15)} Add student</button></div>`}
      </div>
      <div class="card step-card">
        <div class="step-title done"><span class="n">${ic('check', 13, 2.8)}</span><h3>Worksheets</h3><span class="faint" style="font-size:12.5px;margin-left:auto">helps the AI read the sheets; optional</span></div>
        <div class="grid g3">
          <div class="field"><label>Level</label><input class="input" id="gLevel" value="${esc(g.level || '')}" placeholder="e.g. C"></div>
          <div class="field"><label>First sheet</label><input class="input" id="gFirst" type="number" min="1" value="${g.first || ''}" placeholder="e.g. 131"></div>
          <div class="field"><label>Number of sheets</label><div class="stepper"><button data-act="cnt" data-arg="-1">−</button><input id="gCount" value="${g.count}" inputmode="numeric"><button data-act="cnt" data-arg="1">+</button></div></div>
        </div>
      </div>
      <div class="card step-card">
        <div class="step-title ${g.file ? 'done' : ''}"><span class="n">${g.file ? ic('check', 13, 2.8) : 3}</span><h3>Completed worksheets (PDF)</h3></div>
        <div id="fileSlot">${fileSlot(g.file)}</div>
        <div class="row" style="margin-top:12px;font-size:12.5px"><span class="faint">No PDF handy?</span><button class="btn btn-ghost btn-sm" data-act="sample">${ic('file', 14)} Use a sample worksheet</button></div>
      </div>
    </div>
    <aside class="card summary-card"><div class="card-b">
      <div class="row" style="gap:12px;margin-bottom:14px">${st ? avatar(st.name, 'lg') : `<span class="av lg" style="background:var(--surface-3);color:var(--faint)">?</span>`}<div><b style="font-size:16px">${st ? esc(st.name) : 'No student selected'}</b><div class="faint" style="font-size:12.5px">${st ? `Level ${esc(st.level)} · next sheet ${st.next_sheet}` : 'Pick one on the left'}</div></div></div>
      <div class="sum-row"><span>Worksheets</span><span id="sumSheets">${esc(g.level || '–')} ${g.first || ''}${g.count > 1 && g.first ? '–' + (+g.first + g.count - 1) : ''}</span></div>
      <div class="sum-row"><span>File</span><span>${g.file ? esc(g.file.name) : '–'}</span></div>
      <div class="sum-row"><span>AI</span><span>${ai.ai_provider === 'demo' ? 'Demo' : esc(ai.gemini_model)}</span></div>
      <div class="sum-row"><span>Marks</span><span>1 · ½ · 0 per question</span></div>
      <div id="upProg" class="hidden" style="margin-top:14px"><div class="row between" style="font-size:12.5px;margin-bottom:6px"><span class="muted" id="upMsg">Uploading…</span><span class="num" id="upPct">0%</span></div><div class="progress"><i id="upBar" style="width:0"></i></div></div>
      <button class="btn btn-primary btn-lg" style="width:100%;margin-top:16px" data-act="startGrade" ${st && g.file ? '' : 'disabled'}>${ic('sparkle', 17)} Grade with AI</button>
      <p class="faint" style="font-size:12px;margin:10px 0 0;text-align:center">Takes a few seconds per page.</p>
    </div></aside>
  </div>`));
  const f = $('stuFilter');
  if (f) f.addEventListener('input', () => { $('picker').innerHTML = pickerHtml(g.studentId, f.value); });
  bindFileInput('gFile', 'gDrop');
}
function pickerHtml(sel, q) {
  const list = S.students.filter(s => s.name.toLowerCase().includes(q.toLowerCase()));
  return list.map(s => `<button class="pick ${s.id === sel ? 'on' : ''}" data-act="pickStu" data-arg="${s.id}">${avatar(s.name, 'sm')}<div style="min-width:0"><b>${esc(s.name)}</b><small>Level ${esc(s.level)} · next ${s.next_sheet}</small></div></button>`).join('') || '<div class="faint" style="padding:10px">No match</div>';
}
function fileSlot(file) {
  if (file) return `<div class="file-chip pop"><span class="fi">PDF</span><div style="flex:1;min-width:0"><b style="display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(file.name)}</b><span class="faint" style="font-size:12px">${(file.size / 1048576).toFixed(2)} MB</span></div><button class="btn btn-ghost btn-sm" data-act="clearFile">Replace</button></div>`;
  return `<label class="drop" id="gDrop"><input type="file" accept="application/pdf,.pdf" hidden id="gFile"><div class="dz-ic">${ic('upload', 22)}</div><b>Drop the PDF here, or click to browse</b><span>All the student's completed pages in one PDF · up to 40 pages</span></label>`;
}
function bindFileInput(inputId, dropId) {
  const inp = $(inputId), dz = $(dropId);
  if (!inp || !dz) return;
  inp.addEventListener('change', () => inp.files[0] && takeFile(inp.files[0]));
  ['dragenter', 'dragover'].forEach(e => dz.addEventListener(e, ev => { ev.preventDefault(); ev.stopPropagation(); dz.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(e => dz.addEventListener(e, ev => { ev.preventDefault(); dz.classList.remove('over'); }));
  dz.addEventListener('drop', ev => { ev.stopPropagation(); hideDropAll(); const f = ev.dataTransfer.files[0]; if (f) takeFile(f); });
}
function takeFile(f) {
  if (!/\.pdf$/i.test(f.name) && f.type !== 'application/pdf') return toast('Please choose a PDF file', 'bad');
  if (S.route.startsWith('#/grade') && S.grade) { readGradeInputs(); S.grade.file = f; S.grade.keep = true; pGrade(); }
  else { S.pending = f; go('#/grade'); }
}
function readGradeInputs() {
  const g = S.grade; if (!g) return;
  const l = $('gLevel'), fi = $('gFirst'), c = $('gCount');
  if (l) g.level = l.value.trim().toUpperCase();
  if (fi) g.first = fi.value ? +fi.value : '';
  if (c) g.count = Math.max(1, Math.min(40, +c.value || 1));
}
function startUpload() {
  readGradeInputs();
  const g = S.grade;
  const qs = new URLSearchParams({ student_id: g.studentId, level: g.level || '', first_sheet: g.first || '', sheet_count: g.count || '', filename: g.file.name });
  const xhr = new XMLHttpRequest();
  $('upProg').classList.remove('hidden');
  document.querySelector('[data-act=startGrade]').disabled = true;
  xhr.upload.onprogress = e => { if (e.lengthComputable) { const p = Math.round(100 * e.loaded / e.total); $('upBar').style.width = p + '%'; $('upPct').textContent = p + '%'; if (p >= 100) { $('upMsg').textContent = 'Reading pages…'; $('upBar').parentElement.classList.add('indet'); } } };
  xhr.onload = () => {
    let d = {}; try { d = JSON.parse(xhr.responseText); } catch (e) {}
    if (xhr.status !== 200) { fail(new Error(d.error || 'Upload failed')); $('upProg').classList.add('hidden'); document.querySelector('[data-act=startGrade]').disabled = false; return; }
    S.grade = null; go(`#/w/${d.id}`);
  };
  xhr.onerror = () => { fail(new Error('Upload failed. Is Kumark still running?')); };
  xhr.open('POST', '/api/submissions?' + qs.toString());
  xhr.setRequestHeader('Content-Type', 'application/pdf');
  xhr.send(g.file);
}

/* ================================================================ workspace */
async function pWorkspace(id) {
  const sub = await api(`/api/submissions/${id}`);
  const prev = S.ws && S.ws.id === id ? S.ws : null;
  S.ws = { id, sub, page: prev ? prev.page : 0, sel: prev ? prev.sel : null, t0: prev ? prev.t0 : Date.now(), menu: false };
  shell('worksheets', `<a href="#/worksheets"><span>Worksheets</span></a><span class="sep">/</span>${esc(sub.student_name)}`);
  drawWorkspace(true);
}
function wsHead(sub) {
  const p = pctOf(sub.score, sub.max_score);
  const busy = ['uploaded', 'grading'].includes(sub.status);
  return `<div class="ws-head">
    <a class="icon-btn" href="#/worksheets" title="Back">${ic('left', 18)}</a>
    <a href="#/students/${sub.student_id}">${avatar(sub.student_name, 'lg')}</a>
    <div><h1>${esc(sub.student_name)}</h1><div class="meta">${sheetsLabel(sub)} <span class="faint">·</span> ${sub.page_count} page${sub.page_count !== 1 ? 's' : ''} <span class="faint">·</span> ${ago(sub.created_at)} ${status(sub.status)}</div></div>
    <div class="ws-actions">
      ${!busy && sub.status !== 'failed' ? `<a class="btn btn-line" href="/api/submissions/${sub.id}/corrections.pdf" target="_blank">${ic('eye', 16)} Corrections PDF</a><a class="btn btn-line" href="/api/submissions/${sub.id}/corrections.pdf?download=1">${ic('download', 16)}</a>` : ''}
      <div style="position:relative"><button class="btn btn-ghost" data-act="wsMenu">${ic('more', 18)}</button>
        <div id="wsMenu" class="card hidden" style="position:absolute;right:0;top:42px;z-index:30;min-width:210px;padding:6px">
          <a class="btn btn-ghost" style="width:100%;justify-content:flex-start" href="/api/submissions/${sub.id}/original.pdf" target="_blank">${ic('file', 16)} Original PDF</a>
          ${!busy ? `<button class="btn btn-ghost" style="width:100%;justify-content:flex-start" data-act="regrade">${ic('refresh', 16)} Grade again with AI</button>` : ''}
          ${sub.status === 'approved' ? `<button class="btn btn-ghost" style="width:100%;justify-content:flex-start" data-act="reopen">${ic('edit', 16)} Reopen for edits</button>` : ''}
          <button class="btn btn-ghost btn-danger" style="width:100%;justify-content:flex-start" data-act="delSub">${ic('trash', 16)} Delete worksheet</button>
        </div></div>
    </div></div>`;
}
function drawWorkspace(first = false) {
  const W = S.ws, sub = W.sub;
  if (['uploaded', 'grading'].includes(sub.status)) return drawGrading(first);
  if (sub.status === 'failed') {
    render(enter(`${wsHead(sub)}<div class="card"><div class="empty"><div class="glyph" style="background:var(--bad-soft);color:var(--bad)">${ic('alert', 24)}</div><h3>Grading stopped</h3><p style="max-width:520px;margin:6px auto 16px">${esc(sub.error || sub.message)}</p>
      <div class="row" style="justify-content:center"><a class="btn btn-line" href="#/settings">${ic('settings', 16)} Settings</a><button class="btn btn-primary" data-act="retry">${ic('refresh', 16)} Retry</button></div></div></div>`));
    return;
  }
  W.page = Math.min(W.page, sub.pages.length - 1);
  const p = pctOf(sub.score, sub.max_score);
  const allq = sub.pages.flatMap(pg => pg.questions);
  const nFull = allq.filter(q => q.mark >= 1).length, nHalf = allq.filter(q => q.mark > 0 && q.mark < 1).length, nZero = allq.filter(q => q.mark <= 0).length;
  const sm = sub.summary || {};
  const html = `${wsHead(sub)}
  <div class="ws-grid">
    <div class="card viewer" id="viewer">${viewerHtml()}</div>
    <div class="panel">
      <div class="card score-card">${ring(p, 96, 9, `<b class="num">${fm(sub.score)}<span style="font-size:13px;color:var(--faint);font-weight:550">/${fm(sub.max_score)}</span></b>`, p == null ? '' : `${Math.round(p)}%`)}
        <div class="counts"><div><span class="mk good">✓</span><b>${nFull}</b><span class="muted">correct</span></div><div><span class="mk half">½</span><b>${nHalf}</b><span class="muted">half marks</span></div><div><span class="mk bad">✕</span><b>${nZero}</b><span class="muted">wrong or blank</span></div></div></div>
      ${sm.headline ? `<div class="card ai-sum"><div class="tag">${ic('sparkle', 13)} AI summary</div><h4>${esc(sm.headline)}</h4><p>${esc(sm.overall_comment || '')}</p>${(sm.focus_areas || []).length ? `<div class="row" style="flex-wrap:wrap;gap:6px;margin-top:10px">${sm.focus_areas.map(f => `<span class="chip accent">${esc(f)}</span>`).join('')}</div>` : ''}</div>` : ''}
      <div class="card" id="qpanel">${qPanelHtml()}</div>
      <div class="sticky-foot">
        ${sub.status === 'approved' ? `<span class="chip good"><i></i>Approved</span><span class="faint" style="font-size:12.5px">Corrections PDF is final.</span><a class="btn btn-primary" style="margin-left:auto" href="/api/submissions/${sub.id}/corrections.pdf?download=1">${ic('download', 16)} Download PDF</a>`
          : `<div style="font-size:12.5px"><b>${sub.pending_review ? `${sub.pending_review} to check` : 'All checked'}</b><div class="faint">${sub.changed ? `${sub.changed} mark${sub.changed > 1 ? 's' : ''} changed by you` : 'Marks as graded by AI'}</div></div>
             <button class="btn btn-primary" style="margin-left:auto" data-act="approve">${ic('check', 16, 2.4)} Approve & finish</button>`}
      </div>
    </div>
  </div>`;
  if (first) render(enter(html)); else { view.innerHTML = html; animate(); }
}
function viewerHtml() {
  const W = S.ws, sub = W.sub, pg = sub.pages[W.page];
  return `<div class="row between" style="margin-bottom:10px"><div class="row" style="gap:8px"><b>${esc(pg.sheet_label || 'Page ' + pg.page_no)}</b><span class="faint" style="font-size:12.5px">${esc(pg.topic || '')}</span></div>
    <div class="row" style="gap:4px"><span class="num" style="font-weight:650;color:${scoreColor(pctOf(pg.score, pg.max_score))}">${fm(pg.score)}/${fm(pg.max_score)}</span>
    <button class="icon-btn" data-act="pg" data-arg="-1" ${W.page === 0 ? 'disabled' : ''}>${ic('chevL')}</button><span class="faint num" style="font-size:12.5px">${W.page + 1} / ${sub.pages.length}</span><button class="icon-btn" data-act="pg" data-arg="1" ${W.page >= sub.pages.length - 1 ? 'disabled' : ''}>${ic('chevR')}</button></div></div>
  ${sub.pages.length > 1 ? `<div class="thumbs">${sub.pages.map((p, i) => `<div class="thumb ${i === W.page ? 'on' : ''}" data-act="pgTo" data-arg="${i}"><img src="/api/pages/${p.id}/image.png?w=140" alt="" loading="lazy"><span class="sc" style="color:${scoreColor(pctOf(p.score, p.max_score))}">${fm(p.score)}/${fm(p.max_score)}</span></div>`).join('')}</div>` : ''}
  <div class="stage" id="stage"><img src="/api/pages/${pg.id}/image.png" alt="Page ${pg.page_no}">
    ${pg.questions.map((q, i) => q.box && q.box.length === 4 ? `<div class="box ${markCls(q.mark)} ${W.sel === q.id ? 'sel' : ''}" data-act="selQ" data-arg="${q.id}" style="top:${q.box[0] / 10}%;left:${q.box[1] / 10}%;height:${(q.box[2] - q.box[0]) / 10}%;width:${(q.box[3] - q.box[1]) / 10}%"><span class="bd ${markCls(q.mark)} pop" style="animation-delay:${150 + i * 55}ms">${markGlyph(q.mark)}</span></div>` : '').join('')}
  </div>`;
}
function qPanelHtml() {
  const W = S.ws, sub = W.sub, pg = sub.pages[W.page];
  const locked = sub.status === 'approved';
  if (!pg.questions.length) return `<div class="empty">No questions were found on this page.</div>`;
  return `<div class="card-h" style="padding-bottom:10px"><h3>Questions · ${esc(pg.sheet_label || 'Page ' + pg.page_no)}</h3><span class="sub">${pg.questions.length} found</span></div>
  ${pg.questions.map(q => {
    const flag = q.needs_review && !q.reviewed_at;
    return `<div class="q ${W.sel === q.id ? 'sel' : ''} ${flag ? 'flag' : ''}" id="q${q.id}" data-qsel="${q.id}">
      <div class="q-top"><span class="q-num">${esc(q.number)}</span><span class="q-text" title="${esc(q.question_text)}">${esc(q.question_text || 'Question ' + q.number)}</span>
        <div class="marks">${[[0, 'v0', '0'], [0.5, 'v5', '½'], [1, 'v1', '1']].map(([v, c, l]) => `<button class="${c} ${q.mark === v ? 'on' : ''}" data-act="setMark" data-arg="${q.id}|${v}" ${locked ? 'disabled' : ''}>${l}</button>`).join('')}</div></div>
      <div class="q-ans"><div><small>Student wrote</small><b>${esc(q.student_answer || '(blank)')}</b></div><div><small>Correct answer</small><b style="color:var(--good)">${esc(q.correct_answer)}</b></div></div>
      <div class="row" style="margin-top:8px;gap:8px">${flag ? `<span class="chip half">${ic('alert', 12)} Check this · AI ${Math.round(q.confidence * 100)}% sure</span>` : `<span class="conf">${ic('sparkle', 12)} ${Math.round(q.confidence * 100)}% sure</span>`}${q.mark !== q.ai_mark ? `<span class="chip accent">You changed it (AI gave ${fm(q.ai_mark)})</span>` : ''}${q.skill ? `<span class="faint" style="font-size:11.5px;margin-left:auto">${esc(q.skill)}</span>` : ''}</div>
      <details class="q-more"><summary>${ic('chevD', 13)} Working${q.mark < 1 ? ' & feedback' : ''}</summary>
        <p>${esc(q.working || '—')}</p>
        ${q.mark < 1 || q.feedback ? `<textarea class="textarea" rows="2" data-fb="${q.id}" placeholder="Feedback for the student" ${locked ? 'disabled' : ''}>${esc(q.feedback)}</textarea>` : ''}
      </details>
    </div>`;
  }).join('')}`;
}
function drawGrading(first) {
  const W = S.ws, sub = W.sub;
  const done = sub.pages.filter(p => p.status === 'graded').length;
  const pct = Math.round(100 * (sub.progress || 0));
  const active = sub.pages.find(p => p.status !== 'graded');
  const html = `${wsHead(sub)}
  <div class="grading-view">
    <div class="card"><div class="card-b" style="text-align:center;padding:26px 20px">
      ${ring(pct, 150, 10, `<b class="num" style="font-size:30px">${pct}%</b>`, `${done} of ${sub.pages.length} pages`)}
      <h3 style="margin:18px 0 4px;font-size:16px">Grading with AI</h3>
      <p class="muted" style="margin:0 0 14px;font-size:13px">${esc(sub.message || 'Starting…')}</p>
      <div class="note" style="text-align:left">${ic('sparkle', 16)}<span>The AI reads each question, solves it, and awards 1, ½ or 0. You can leave this page; grading continues.</span></div>
    </div></div>
    <div class="grading-pages">${sub.pages.map(p => `<div class="gp ${p.status === 'graded' ? 'done' : ''} ${active && active.id === p.id ? 'active' : ''}"><img src="/api/pages/${p.id}/image.png?w=320" alt="">
      ${active && active.id === p.id ? '<div class="scan-veil"></div><div class="scan-beam"></div>' : ''}
      <div class="st">${p.status === 'graded' ? `<span class="ok pop">${ic('check', 14, 3)}</span>` : active && active.id === p.id ? '<span class="chip accent live"><i></i>Reading</span>' : ''}</div></div>`).join('')}</div>
  </div>`;
  if (first) render(enter(html)); else { view.innerHTML = html; animate(); }
  S.poll = setTimeout(async () => {
    if (!S.ws || S.ws.id !== sub.id) return;
    try {
      const fresh = await api(`/api/submissions/${sub.id}`);
      const changed = fresh.status !== sub.status || fresh.progress !== sub.progress || fresh.message !== sub.message;
      S.ws.sub = fresh;
      if (!['uploaded', 'grading'].includes(fresh.status)) {
        await refreshMeta(); shell('worksheets', `<a href="#/worksheets"><span>Worksheets</span></a><span class="sep">/</span>${esc(fresh.student_name)}`);
        if (fresh.status !== 'failed') toast(`Graded: ${fm(fresh.score)}/${fm(fresh.max_score)}`);
        S.ws.t0 = Date.now();
        drawWorkspace(true);
      } else { changed ? drawGrading(false) : drawGrading(false); }
    } catch (e) { fail(e); }
  }, 1000);
}
async function setMark(qid, mark) {
  try {
    await post(`/api/questions/${qid}`, { mark });
    const keepScroll = window.scrollY;
    S.ws.sub = await api(`/api/submissions/${S.ws.id}`);
    S.ws.sel = qid;
    await refreshMeta(); shellKeep();
    drawWorkspace(false);
    window.scrollTo({ top: keepScroll });
  } catch (e) { fail(e); }
}
function shellKeep() { const sub = S.ws && S.ws.sub; if (sub) shell('worksheets', `<a href="#/worksheets"><span>Worksheets</span></a><span class="sep">/</span>${esc(sub.student_name)}`); }
function selectQ(qid, scroll = true) {
  S.ws.sel = qid;
  document.querySelectorAll('.box').forEach(b => b.classList.toggle('sel', +b.dataset.arg === qid));
  document.querySelectorAll('.q').forEach(b => b.classList.toggle('sel', +b.dataset.qsel === qid));
  const el = $('q' + qid);
  if (el && scroll) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

/* ================================================================ worksheets list */
async function pWorksheets(f) {
  shell('worksheets', `<span>Workspace</span><span class="sep">/</span>Worksheets`);
  const qs = new URLSearchParams({ status: f || '', q: S.wsq || '' });
  const rows = (await api('/api/submissions?' + qs)).submissions;
  const tabs = [['', 'All'], ['grading', 'Grading'], ['needs_review', 'Needs review'], ['graded', 'Graded'], ['approved', 'Approved'], ['failed', 'Failed']];
  render(enter(`
  <div class="page-h"><div><h1>Worksheets</h1><p>Every upload, its score and where it is in the process.</p></div><a class="btn btn-primary" href="#/grade">${ic('upload', 16)} Grade worksheets</a></div>
  <div class="card">
    <div class="row between" style="padding:14px 18px;flex-wrap:wrap;gap:10px;border-bottom:1px solid var(--border)">
      <div class="seg">${tabs.map(([k, l]) => `<button class="${f === k ? 'on' : ''}" data-act="wsTab" data-arg="${k}">${l}</button>`).join('')}</div>
      <div class="row" style="gap:8px"><input class="input" id="wsSearch" placeholder="Search student…" style="width:220px" value="${esc(S.wsq || '')}"></div>
    </div>
    ${rows.length ? subTable(rows) : `<div class="empty"><div class="glyph">${ic('stack', 24)}</div><h3>Nothing here</h3><p>${f ? 'No worksheets with this status.' : 'Upload a PDF to grade your first worksheet.'}</p></div>`}
  </div>`));
  const s = $('wsSearch');
  let t; s.addEventListener('input', () => { clearTimeout(t); t = setTimeout(() => { S.wsq = s.value; pWorksheets(f).then(() => { const n = $('wsSearch'); n.focus(); n.setSelectionRange(n.value.length, n.value.length); }); }, 250); });
}

/* ================================================================ review */
async function pReview() {
  shell('review', `<span>Workspace</span><span class="sep">/</span>Review`);
  const r = await api('/api/review');
  S.review = r.items;
  if (!r.items.length) {
    return render(enter(`<div class="page-h"><div><h1>Review</h1><p>Answers the AI is less sure about wait here for a quick check.</p></div></div>
    <div class="card"><div class="empty" style="padding:70px 20px"><div class="glyph" style="background:var(--good-soft);color:var(--good)">${ic('check', 26, 2.4)}</div><h3>All caught up</h3><p>Nothing waiting. New flags appear after each grading.</p><a class="btn btn-primary" href="#/grade" style="margin-top:8px">${ic('upload', 16)} Grade worksheets</a></div></div>`));
  }
  render(enter(`<div class="page-h"><div><h1>Review</h1><p>${r.items.length} answer${r.items.length > 1 ? 's' : ''} below ${Math.round(r.threshold * 100)}% AI confidence. Keep the AI's mark or change it. Keys: <kbd>1</kbd> <kbd>H</kbd> <kbd>0</kbd> set the mark, <kbd>Enter</kbd> keeps it.</p></div></div>
  <div class="grid" id="rvList" style="gap:12px">${r.items.map((q, i) => reviewCard(q, i === 0)).join('')}</div>`));
}
function cropStyle(q, cw = 240) {
  if (!q.box || q.box.length !== 4) return `background-image:url(/api/pages/${q.page_id}/image.png);background-size:cover;background-position:top`;
  const [y0, x0, y1, x1] = q.box.map(v => v / 1000);
  const padX = 0.12, padY = 0.05;
  const rx0 = Math.max(0, x0 - padX), rx1 = Math.min(1, x1 + padX * 0.6), ry0 = Math.max(0, y0 - padY), ry1 = Math.min(1, y1 + padY);
  const rw = rx1 - rx0, pw = cw / rw, ph = pw * ((q.height || 1650) / (q.width || 1275));
  return `background-image:url(/api/pages/${q.page_id}/image.png);background-size:${pw}px ${ph}px;background-position:${-rx0 * pw}px ${-ry0 * ph}px;height:${Math.max(120, Math.min(220, (ry1 - ry0) * ph))}px`;
}
function reviewCard(q, focus) {
  return `<div class="card rv" id="rv${q.id}" data-rv="${q.id}" style="${focus ? 'box-shadow:0 0 0 2px var(--accent),var(--shadow)' : ''}">
    <div class="rv-crop" style="${cropStyle(q)}"></div>
    <div class="rv-body">
      <div class="row" style="gap:8px;margin-bottom:6px">${avatar(q.student_name, 'sm')}<b>${esc(q.student_name)}</b><span class="faint">· ${esc(q.sheet_label || 'Page ' + q.page_no)} · Q${esc(q.number)}</span><a class="btn btn-ghost btn-sm" style="margin-left:auto" href="#/w/${q.submission_id}">Open ${ic('ext', 13)}</a></div>
      <div style="font-weight:600;margin-bottom:8px">${esc(q.question_text)}</div>
      <div class="q-ans" style="margin:0"><div><small>Student wrote</small><b>${esc(q.student_answer || '(blank)')}</b></div><div><small>Correct answer</small><b style="color:var(--good)">${esc(q.correct_answer)}</b></div></div>
      <p class="muted" style="font-size:12.5px;margin:10px 0 0">${esc(q.working)}</p>
    </div>
    <div class="rv-side">
      <span class="chip half" style="align-self:flex-start">${ic('alert', 12)} AI ${Math.round(q.confidence * 100)}% sure</span>
      <div class="faint" style="font-size:12px">AI gave <b style="color:var(--text)">${fm(q.ai_mark)}</b> mark${q.ai_mark === 1 ? '' : 's'}</div>
      <div class="marks" style="align-self:flex-start">${[[0, 'v0', '0'], [0.5, 'v5', '½'], [1, 'v1', '1']].map(([v, c, l]) => `<button class="${c} ${q.mark === v ? 'on' : ''}" data-act="rvMark" data-arg="${q.id}|${v}">${l}</button>`).join('')}</div>
      <button class="btn btn-dark btn-sm" data-act="rvKeep" data-arg="${q.id}|${q.mark}">${ic('check', 14, 2.4)} Keep ${fm(q.mark)}</button>
    </div></div>`;
}
async function rvDecide(qid, mark) {
  try {
    await post(`/api/questions/${qid}`, { mark });
    const el = $('rv' + qid);
    if (el) { el.classList.add('rv-leave'); setTimeout(() => { el.remove(); const nxt = document.querySelector('[data-rv]'); if (nxt) nxt.style.boxShadow = '0 0 0 2px var(--accent),var(--shadow)'; else pReview(); }, 330); }
    S.review = S.review.filter(x => x.id !== qid);
    await refreshMeta(); shell('review', `<span>Workspace</span><span class="sep">/</span>Review`);
  } catch (e) { fail(e); }
}

/* ================================================================ students */
async function pStudents() {
  shell('students', `<span>Workspace</span><span class="sep">/</span>Students`);
  S.students = (await api('/api/students')).students;
  const q = (S.stuq || '').toLowerCase();
  const list = S.students.filter(s => s.name.toLowerCase().includes(q) || s.level.toLowerCase() === q);
  render(enter(`
  <div class="page-h"><div><h1>Students</h1><p>${S.students.length} active student${S.students.length !== 1 ? 's' : ''}. First name and last initial only.</p></div>
    <div class="row"><input class="input" id="stuSearch" placeholder="Search by name or level…" style="width:240px" value="${esc(S.stuq || '')}"><button class="btn btn-primary" data-act="addStudent">${ic('plus', 16)} Add student</button></div></div>
  ${list.length ? `<div class="stu-grid">${list.map(s => `<div class="card stu" data-href="#/students/${s.id}">
      <div class="stu-top">${avatar(s.name, 'lg')}<div style="flex:1;min-width:0"><b>${esc(s.name)}</b><small>${esc(s.grade || 'Math')} · next sheet ${s.next_sheet}</small></div><span class="lvl">${esc(s.level)}</span></div>
      <div class="stu-stats"><div><span class="big num" style="color:${scoreColor(s.last_score)}">${s.last_score == null ? '–' : fm(s.last_score) + '%'}</span><small>last score · ${s.worksheets} worksheet${s.worksheets !== 1 ? 's' : ''}</small></div>${spark(s.trend, 96, 34, scoreColor(s.avg_score))}</div>
    </div>`).join('')}</div>`
    : `<div class="card"><div class="empty" style="padding:60px 20px"><div class="glyph">${ic('users', 24)}</div><h3>${S.students.length ? 'No match' : 'No students yet'}</h3><p>${S.students.length ? 'Try another search.' : 'Add your first student to start grading.'}</p>${S.students.length ? '' : `<button class="btn btn-primary" data-act="addStudent" style="margin-top:8px">${ic('plus', 16)} Add student</button>`}</div></div>`}`));
  const s = $('stuSearch');
  s.addEventListener('input', () => { S.stuq = s.value; clearTimeout(S._st); S._st = setTimeout(() => pStudents().then(() => { const n = $('stuSearch'); n.focus(); n.setSelectionRange(n.value.length, n.value.length); }), 200); });
}
async function pStudent(id) {
  const s = await api(`/api/students/${id}`);
  shell('students', `<a href="#/students"><span>Students</span></a><span class="sep">/</span>${esc(s.name)}`);
  const st = s.stats;
  render(enter(`
  <div class="card profile-head">${avatar(s.name, 'xl')}
    <div style="flex:1;min-width:0"><div class="eyebrow">Math · Level ${esc(s.level)}</div><h1>${esc(s.name)}</h1><div class="muted" style="font-size:13px">${esc(s.grade || '')}${s.grade ? ' · ' : ''}next sheet ${esc(s.level)} ${s.next_sheet} · joined ${new Date(s.created_at * 1000).toLocaleDateString()}</div></div>
    <div class="row"><button class="btn btn-line" data-act="editStudent" data-arg="${s.id}">${ic('edit', 16)} Edit</button><a class="btn btn-primary" href="#/grade?s=${s.id}">${ic('upload', 16)} Grade worksheets</a></div>
  </div>
  <div class="grid g4" style="margin:16px 0">
    ${kpi('stack', 'Worksheets', st.worksheets, '', `${st.pages} pages graded`)}
    ${kpi('target', 'Average score', st.avg, '%', 'all graded worksheets', '', 1)}
    ${kpi('sparkle', 'Best score', st.best, '%', 'personal best', '', 1)}
    ${kpi('bolt', 'Last score', s.trend.length ? s.trend.at(-1).pct : null, '%', s.trend.length > 1 ? `${(s.trend.at(-1).pct - s.trend.at(-2).pct) >= 0 ? '<span class="up">▲' : '<span class="down">▼'} ${fm(Math.abs(s.trend.at(-1).pct - s.trend.at(-2).pct))} pts</span> vs previous` : 'most recent', '', 1)}
  </div>
  <div class="grid g-main" style="margin-bottom:16px">
    <div class="card"><div class="card-h"><h3>Score trend</h3><span class="sub">last ${s.trend.length} worksheets</span></div><div class="card-b">${trendChart(s.trend)}</div></div>
    <div class="card"><div class="card-h"><h3>Skills</h3><span class="sub">share of marks earned</span></div><div class="card-b">${s.skills.length ? s.skills.map((k, i) => `<div class="skill"><span title="${esc(k.skill)}" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(k.skill)}</span><div class="track"><div class="fill" style="width:${k.pct}%;background:${scoreColor(k.pct)};animation-delay:${i * 70}ms"></div></div><b class="num" style="text-align:right">${fm(k.pct)}%</b></div>`).join('') : '<div class="faint">Skills appear after grading.</div>'}</div></div>
  </div>
  <div class="grid g-main">
    <div class="card"><div class="card-h"><h3>Worksheets</h3></div><div style="margin-top:8px">${s.submissions.length ? subTable(s.submissions.map(x => ({ ...x, student_name: s.name }))) : `<div class="empty">No worksheets yet.</div>`}</div></div>
    <div class="card"><div class="card-h"><h3>Recent mistakes</h3></div><div style="margin-top:6px">${s.recent_mistakes.length ? s.recent_mistakes.map(m => `<a class="list-item" href="#/w/${m.submission_id}"><span class="mk ${markCls(m.mark)}">${markGlyph(m.mark)}</span><div style="flex:1;min-width:0"><div style="font-weight:550;font-size:13px">${esc(m.question_text)}</div><div class="faint" style="font-size:12px">${esc(m.sheet_label)} · wrote <b>${esc(m.student_answer || 'blank')}</b>, answer <b style="color:var(--good)">${esc(m.correct_answer)}</b></div></div></a>`).join('') : `<div class="empty" style="padding:28px">No mistakes recorded.</div>`}</div>
      ${s.notes ? `<div class="card-b" style="border-top:1px solid var(--border)"><div class="faint" style="font-size:12px;margin-bottom:4px">Notes</div>${esc(s.notes)}</div>` : ''}</div>
  </div>`));
}
function trendChart(t) {
  if (t.length < 2) return `<div class="faint" style="padding:30px 0;text-align:center">${t.length ? `One worksheet so far: ${fm(t[0].pct)}%` : 'Grade a worksheet to start the trend.'}</div>`;
  const W = 640, H = 200, px = 30, n = t.length, st = (W - px - 10) / (n - 1);
  const y = v => H - 26 - (v / 100) * (H - 46);
  const pts = t.map((d, i) => [px + i * st, y(d.pct)]);
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]} ${p[1]}`).join('');
  return `<svg class="chart" viewBox="0 0 ${W} ${H}"><defs><linearGradient id="ta" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7C5CFF" stop-opacity=".25"/><stop offset="1" stop-color="#7C5CFF" stop-opacity="0"/></linearGradient></defs>
    ${[50, 75, 100].map(v => `<line x1="${px}" x2="${W}" y1="${y(v)}" y2="${y(v)}" stroke="var(--border)" ${v === 75 ? 'stroke-dasharray="4 4"' : ''}/><text x="0" y="${y(v) + 4}">${v}%</text>`).join('')}
    <path d="${d}L${pts.at(-1)[0]} ${H - 26}L${px} ${H - 26}Z" fill="url(#ta)" class="fade"/>
    <path class="line-draw" d="${d}" fill="none" stroke="#6D5CF6" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
    ${pts.map((p, i) => `<circle class="pop" style="animation-delay:${400 + i * 40}ms" cx="${p[0]}" cy="${p[1]}" r="4" fill="var(--surface)" stroke="${scoreColor(t[i].pct)}" stroke-width="2.4"><title>${esc(t[i].label)}: ${t[i].pct}%</title></circle>`).join('')}
  </svg>`;
}
function studentModal(s) {
  const e = s || { name: '', level: '', next_sheet: 1, grade: '', notes: '' };
  openModal(`<h2>${s ? 'Edit student' : 'Add a student'}</h2><p class="muted" style="margin:0 0 16px;font-size:13px">Use first name and last initial only.</p>
    <div class="grid" style="gap:12px">
      <div class="field"><label>Name</label><input class="input" id="mName" value="${esc(e.name)}" placeholder="Maya P."></div>
      <div class="grid g3" style="gap:12px"><div class="field"><label>Level</label><input class="input" id="mLevel" value="${esc(e.level)}" placeholder="C"></div><div class="field"><label>Next sheet</label><input class="input" id="mNext" type="number" value="${e.next_sheet}"></div><div class="field"><label>Grade</label><input class="input" id="mGrade" value="${esc(e.grade)}" placeholder="Grade 3"></div></div>
      <div class="field"><label>Notes</label><textarea class="textarea" id="mNotes" rows="3" placeholder="Anything tutors should know">${esc(e.notes)}</textarea></div>
    </div>
    <div class="actions">${s ? `<button class="btn btn-ghost btn-danger" style="margin-right:auto" data-act="delStudent" data-arg="${s.id}">${ic('trash', 15)} Delete</button>` : ''}<button class="btn btn-ghost" data-act="closeAll">Cancel</button><button class="btn btn-primary" data-act="saveStudent" data-arg="${s ? s.id : ''}">${s ? 'Save' : 'Add student'}</button></div>`);
  setTimeout(() => $('mName').focus(), 60);
}

/* ================================================================ insights */
async function pInsights() {
  shell('insights', `<span>Analyze</span><span class="sep">/</span>Insights`);
  const o = S.ov;
  const maxD = Math.max(1, ...o.distribution.map(d => d.count));
  render(enter(`
  <div class="page-h"><div><h1>Insights</h1><p>How Kumark is doing against the project goals, and where students lose marks.</p></div>
    <div class="row"><a class="btn btn-line" href="/api/export/submissions.csv">${ic('download', 16)} Worksheets CSV</a><a class="btn btn-line" href="/api/export/questions.csv">${ic('download', 16)} Questions CSV</a></div></div>
  <div class="grid g3" style="margin-bottom:16px">
    ${goal('AI grading accuracy', o.agreement, 95, '%', o.questions_checked ? `Share of AI marks kept by tutors across ${o.questions_checked} approved questions.` : 'Approve worksheets to measure how often tutors keep the AI mark.')}
    ${goal('Marking time saved', o.time_saved_pct, 50, '%', o.tutor_min_per_page != null ? `${fm(o.tutor_min_per_page)} min of tutor time per page vs ${fm(o.manual_minutes_per_page)} min by hand.` : `Compared with ${fm(o.manual_minutes_per_page)} min per page by hand (set in Settings).`)}
    ${goal('Worksheets graded', o.worksheets, null, '', `${o.pages} pages · ${o.approved} approved · ${o.students} students`)}
  </div>
  <div class="grid g-main" style="margin-bottom:16px">
    <div class="card"><div class="card-h"><h3>Volume and average score</h3><span class="sub">by week</span></div><div class="card-b">${weekChart(o.weeks)}</div></div>
    <div class="card"><div class="card-h"><h3>Score distribution</h3><span class="sub">worksheets</span></div><div class="card-b">
      ${o.distribution.map((d, i) => `<div class="skill" style="grid-template-columns:60px 1fr 30px"><span class="faint">${d.label}%</span><div class="track" style="height:12px"><div class="fill" style="width:${100 * d.count / maxD}%;background:var(--grad);animation-delay:${i * 80}ms"></div></div><b class="num" style="text-align:right">${d.count}</b></div>`).join('')}
    </div></div>
  </div>
  <div class="grid g2">
    <div class="card"><div class="card-h"><h3>Average by level</h3></div><div class="card-b">${o.by_level.length ? o.by_level.map((l, i) => `<div class="skill" style="grid-template-columns:70px 1fr 54px"><span class="lvl" style="justify-self:start">${esc(l.level || '–')}</span><div class="track"><div class="fill" style="width:${l.avg}%;background:${scoreColor(l.avg)};animation-delay:${i * 70}ms"></div></div><b class="num" style="text-align:right">${fm(l.avg)}%</b></div>`).join('') : '<div class="faint">No data yet.</div>'}</div></div>
    <div class="card"><div class="card-h"><h3>Skills losing the most marks</h3><span class="sub">centre-wide</span></div><div class="card-b">${o.skills.length ? o.skills.map(k => `<div class="row between" style="padding:8px 0;border-top:1px solid var(--border)"><span>${esc(k.skill)}</span><span class="faint num">${fm(k.lost)} marks lost · ${k.n} questions</span></div>`).join('') : '<div class="faint">No data yet.</div>'}</div></div>
  </div>`));
}
function goal(label, val, target, unit, note) {
  const met = target != null && val != null && val >= target;
  return `<div class="card kpi"><div class="row between"><span class="lbl">${label}</span>${target != null ? `<span class="chip ${val == null ? '' : met ? 'good' : 'half'}">${val == null ? 'Not measured' : met ? 'On target' : 'Below target'} · ${target}${unit}</span>` : ''}</div>
    <div class="val num">${val == null ? '–' : `<span data-count="${val}" data-dec="${unit === '%' ? 1 : 0}">0</span><small>${unit}</small>`}</div>
    ${target != null ? `<div class="progress" style="margin:10px 0 8px"><i style="width:${Math.min(100, (val || 0) / target * 100)}%;${met ? 'background:var(--good)' : ''}"></i></div>` : '<div style="height:16px"></div>'}
    <div class="foot" style="line-height:1.4">${note}</div></div>`;
}

/* ================================================================ settings */
const MODELS = ['gemini-3.5-flash', 'gemini-3.8-flash', 'gemini-3.5-flash-lite', 'gemini-3.1-flash-lite', 'gemini-2.5-flash'];
async function pSettings() {
  shell('settings', `Settings`);
  const s = await api('/api/settings');
  S.settings = s;
  const sw = (k, on) => `<button class="switch ${on ? 'on' : ''}" data-act="setBool" data-arg="${k}"></button>`;
  render(enter(`
  <div class="page-h"><div><h1>Settings</h1><p>Changes save automatically.</p></div></div>
  <div class="set-grid">
    <nav class="set-nav"><a href="#" data-scroll="sAI">AI grading</a><a href="#" data-scroll="sCentre">Centre</a><a href="#" data-scroll="sPdf">Corrections PDF</a><a href="#" data-scroll="sTime">Time study</a><a href="#" data-scroll="sData">Data</a><a href="#" data-scroll="sAbout">About</a></nav>
    <div class="grid" style="gap:16px">
      <div class="card set-sec" id="sAI"><div class="card-h"><h3>AI grading</h3>${s.ai_provider === 'gemini' ? `<span class="chip ${s.gemini_key_set ? 'good' : 'bad'}"><i></i>${s.gemini_key_set ? 'Key saved ' + esc(s.gemini_key_hint) : 'No key'}</span>` : '<span class="chip info"><i></i>Demo</span>'}</div><div class="card-b">
        <div class="set-row"><div><b>Provider</b><small>Gemini grades any worksheet. Demo only grades Kumark's sample PDFs, for trying the app.</small></div><div class="seg"><button class="${s.ai_provider === 'gemini' ? 'on' : ''}" data-act="setVal" data-arg="ai_provider|gemini">Gemini</button><button class="${s.ai_provider === 'demo' ? 'on' : ''}" data-act="setVal" data-arg="ai_provider|demo">Demo</button></div></div>
        <div class="set-row" style="align-items:flex-start"><div style="max-width:300px"><b>Gemini API key</b><small>Create one at aistudio.google.com (the account holder must be 18+). Stored only in the .env file on this computer.</small></div>
          <div style="flex:1;max-width:420px"><div class="key-wrap"><input class="input mono" id="keyIn" type="password" placeholder="${s.gemini_key_set ? 'Saved. Paste a new key to replace it' : 'AIza…'}" autocomplete="off"><button class="btn btn-dark" data-act="saveKey">Save</button></div>
          <div class="row" style="margin-top:8px"><button class="btn btn-line btn-sm" data-act="testAI">${ic('bolt', 14)} Test connection</button><span id="testOut" class="faint" style="font-size:12.5px"></span></div></div></div>
        <div class="set-row"><div><b>Model</b><small>Kumark lists the models your key can use and switches automatically if one is unavailable. Flash models are fast and have a free tier.</small></div><select class="select" style="width:240px" data-set="gemini_model" id="modelSel">${[...new Set([s.gemini_model, ...MODELS])].map(m => `<option ${m === s.gemini_model ? 'selected' : ''}>${m}</option>`).join('')}</select></div>
        <div class="set-row"><div><b>Review threshold</b><small>Answers the AI is less sure about than this go to Review.</small></div><div class="row"><input type="range" min="50" max="99" value="${Math.round(s.review_threshold * 100)}" id="thr"><b class="num" id="thrV" style="width:40px">${Math.round(s.review_threshold * 100)}%</b></div></div>
        <div class="set-row" style="align-items:flex-start"><div style="max-width:300px"><b>Centre marking rules</b><small>Added to every grading request, e.g. "Accept 4r2 for 4 R2" or "Fractions must be simplified".</small></div><textarea class="textarea" style="max-width:420px" rows="3" data-set="extra_instructions" placeholder="Optional">${esc(s.extra_instructions)}</textarea></div>
      </div></div>
      <div class="card set-sec" id="sCentre"><div class="card-h"><h3>Centre</h3></div><div class="card-b">
        <div class="set-row"><div><b>Centre name</b><small>Shown on corrections documents.</small></div><input class="input" style="max-width:300px" data-set="centre_name" value="${esc(s.centre_name)}"></div>
        <div class="set-row"><div><b>Your name</b><small>Used for the greeting.</small></div><input class="input" style="max-width:300px" data-set="tutor_name" value="${esc(s.tutor_name)}"></div>
      </div></div>
      <div class="card set-sec" id="sPdf"><div class="card-h"><h3>Corrections PDF</h3></div><div class="card-b">
        <div class="set-row"><div><b>Worked solutions</b><small>Show how to solve each question that lost marks.</small></div>${sw('corrections_worked_solutions', s.corrections_worked_solutions)}</div>
        <div class="set-row"><div><b>Marked pages</b><small>Include every page with its marks drawn on it.</small></div>${sw('corrections_include_pages', s.corrections_include_pages)}</div>
      </div></div>
      <div class="card set-sec" id="sTime"><div class="card-h"><h3>Time study</h3></div><div class="card-b">
        <div class="set-row"><div><b>Minutes to mark one page by hand</b><small>From your time study at the centre. Used for "time saved".</small></div><input class="input num" type="number" step="0.1" min="0" style="width:120px" data-set="manual_minutes_per_page" value="${s.manual_minutes_per_page}"></div>
        <div class="set-row"><div><b>Page resolution</b><small>How sharp uploaded pages are rendered for the AI.</small></div><select class="select" style="width:160px" data-set="page_dpi">${[120, 150, 200].map(d => `<option value="${d}" ${d === s.page_dpi ? 'selected' : ''}>${d} dpi${d === 150 ? ' (default)' : ''}</option>`).join('')}</select></div>
      </div></div>
      <div class="card set-sec" id="sData"><div class="card-h"><h3>Data</h3></div><div class="card-b">
        <div class="set-row"><div><b>Export</b><small>Spreadsheets of every worksheet and every graded question.</small></div><div class="row"><a class="btn btn-line" href="/api/export/submissions.csv">${ic('download', 15)} Worksheets</a><a class="btn btn-line" href="/api/export/questions.csv">${ic('download', 15)} Questions</a></div></div>
        <div class="set-row"><div><b>Where data lives</b><small>Everything stays in the <span class="mono">data</span> folder next to Kumark on this computer. Back it up by copying that folder.</small></div></div>
      </div></div>
      <div class="card set-sec" id="sAbout"><div class="card-h"><h3>About</h3></div><div class="card-b">
        <div class="set-row"><div><b>Kumark ${esc(s.version)}</b><small>PDF upload edition. Printer scanning and printing come in the next version.</small></div><span class="chip">${ic('printer', 12)} Printer: coming next</span></div>
      </div></div>
    </div>
  </div>`));
  if (s.ai_provider === 'gemini' && s.gemini_key_set) {
    api('/api/ai/models').then(r => {
      const sel = $('modelSel');
      if (!sel || !r.models.length) return;
      const list = [...new Set([s.gemini_model, ...r.models])];
      sel.innerHTML = list.map(m => `<option ${m === s.gemini_model ? 'selected' : ''}>${esc(m)}</option>`).join('');
    }).catch(() => {});
  }
  const thr = $('thr');
  thr.addEventListener('input', () => { $('thrV').textContent = thr.value + '%'; });
  thr.addEventListener('change', () => saveSetting('review_threshold', +thr.value / 100));
  document.querySelectorAll('[data-set]').forEach(el => el.addEventListener('change', () => saveSetting(el.dataset.set, el.value)));
}
async function saveSetting(k, v, rerender = false) {
  try { S.settings = await post('/api/settings', { [k]: v }); toast('Saved'); await refreshMeta(); shell('settings', 'Settings'); if (rerender) pSettings(); } catch (e) { fail(e); }
}

/* ================================================================ overlays */
function openModal(html) { $('modal').innerHTML = html; $('modal').classList.add('show'); $('scrim').classList.add('show'); }
function closeAll() { ['modal', 'palette'].forEach(i => $(i).classList.remove('show')); $('scrim').classList.remove('show'); $('side').classList.remove('open'); const m = $('wsMenu'); if (m) m.classList.add('hidden'); }
function confirmModal(title, body, label, act, arg) {
  openModal(`<h2>${title}</h2><p class="muted" style="margin:6px 0 0">${body}</p><div class="actions"><button class="btn btn-ghost" data-act="closeAll">Cancel</button><button class="btn btn-dark" style="background:var(--bad);color:#fff" data-act="${act}" data-arg="${arg}">${label}</button></div>`);
}
/* command palette */
function palItems() {
  const q = $('palInput').value.toLowerCase().trim();
  const nav = [['Overview', 'home', '#/'], ['Grade worksheets', 'upload', '#/grade'], ['Worksheets', 'stack', '#/worksheets'], ['Review queue', 'inbox', '#/review'], ['Students', 'users', '#/students'], ['Insights', 'chart', '#/insights'], ['Settings', 'settings', '#/settings']]
    .map(([l, i, h]) => ({ g: 'Go to', l, i, run: () => go(h) }));
  const acts = [{ g: 'Actions', l: 'Add a student', i: 'plus', run: () => studentModal() }, { g: 'Actions', l: 'Toggle dark mode', i: 'moon', run: () => A.theme() }];
  const stu = (S.students || []).map(s => ({ g: 'Students', l: s.name, i: 'users', sub: `Level ${s.level}`, run: () => go(`#/students/${s.id}`) }));
  const rec = ((S.ov && S.ov.recent) || []).map(r => ({ g: 'Recent worksheets', l: `${r.student_name} · ${r.level || ''} ${r.first_sheet || ''}`, i: 'file', sub: STATUS[r.status]?.[0], run: () => go(`#/w/${r.id}`) }));
  return [...nav, ...acts, ...stu, ...rec].filter(x => !q || x.l.toLowerCase().includes(q) || (x.sub || '').toLowerCase().includes(q)).slice(0, 30);
}
function drawPal() {
  const items = palItems();
  S.palIdx = Math.max(0, Math.min(S.palIdx, items.length - 1));
  let g = '';
  $('palList').innerHTML = items.map((x, i) => { const h = x.g !== g ? `<div class="pal-h">${x.g}</div>` : ''; g = x.g; return `${h}<button class="pal-item ${i === S.palIdx ? 'on' : ''}" data-act="palRun" data-arg="${i}">${ic(x.i, 16)}<span>${esc(x.l)}</span>${x.sub ? `<small>${esc(x.sub)}</small>` : ''}</button>`; }).join('') || '<div class="empty" style="padding:24px">No results</div>';
}
async function openPalette() {
  if (!S.students.length) { try { S.students = (await api('/api/students')).students; } catch (e) {} }
  $('palette').classList.add('show'); $('scrim').classList.add('show');
  $('palInput').value = ''; S.palIdx = 0; drawPal(); setTimeout(() => $('palInput').focus(), 30);
}
$('palIcon').innerHTML = ic('search', 18);
$('dropIcon').innerHTML = `<span style="display:inline-grid;place-items:center;width:52px;height:52px;border-radius:16px;background:var(--grad);color:#fff">${ic('upload', 24)}</span>`;
$('palInput').addEventListener('input', () => { S.palIdx = 0; drawPal(); });
$('palInput').addEventListener('keydown', e => {
  const items = palItems();
  if (e.key === 'ArrowDown') { S.palIdx++; drawPal(); e.preventDefault(); }
  else if (e.key === 'ArrowUp') { S.palIdx--; drawPal(); e.preventDefault(); }
  else if (e.key === 'Enter' && items[S.palIdx]) { const r = items[S.palIdx].run; closeAll(); r(); }
});

/* ================================================================ actions */
const A = {
  theme: () => { const d = document.documentElement; d.dataset.theme = d.dataset.theme === 'dark' ? 'light' : 'dark'; try { localStorage.setItem('kumark-theme', d.dataset.theme); } catch (e) {} const m = document.querySelector('[data-act=theme]'); if (m) m.innerHTML = ic(d.dataset.theme === 'dark' ? 'sun' : 'moon', 17); },
  menu: () => { $('side').classList.toggle('open'); $('scrim').classList.toggle('show'); },
  palette: () => openPalette(),
  palRun: a => { const it = palItems()[+a]; closeAll(); it && it.run(); },
  closeAll: () => closeAll(),
  addStudent: () => studentModal(),
  editStudent: async a => { try { studentModal(await api(`/api/students/${a}`)); } catch (e) { fail(e); } },
  saveStudent: async a => {
    const body = { name: $('mName').value, level: $('mLevel').value || 'A', next_sheet: +$('mNext').value || 1, grade: $('mGrade').value, notes: $('mNotes').value };
    try {
      const s = a ? await post(`/api/students/${a}`, body) : await post('/api/students', body);
      closeAll(); toast(a ? 'Saved' : `${s.name} added`);
      if (S.route.startsWith('#/grade')) { readGradeInputs(); S.grade.studentId = s.id; S.grade.keep = true; S.grade._sid = null; pGrade(); }
      else router();
    } catch (e) { fail(e); }
  },
  delStudent: a => confirmModal('Delete this student?', 'Their worksheets, marks and corrections are deleted too. This cannot be undone.', 'Delete student', 'delStudentYes', a),
  delStudentYes: async a => { try { await post(`/api/students/${a}/delete`); closeAll(); toast('Student deleted'); go('#/students'); } catch (e) { fail(e); } },
  pickStu: a => { readGradeInputs(); S.grade.studentId = +a; S.grade.keep = true; pGrade(); },
  cnt: a => { readGradeInputs(); S.grade.count = Math.max(1, Math.min(40, S.grade.count + +a)); $('gCount').value = S.grade.count; },
  clearFile: () => { readGradeInputs(); S.grade.file = null; S.grade.keep = true; pGrade(); },
  sample: async () => {
    readGradeInputs();
    const g = S.grade, st = S.students.find(s => s.id === g.studentId);
    try {
      toast('Making a sample worksheet…');
      const qs = new URLSearchParams({ name: st ? st.name : 'Maya P.', level: g.level || 'C', first: g.first || 131, count: Math.min(g.count || 1, 4) });
      const r = await fetch('/api/sample.pdf?' + qs);
      if (!r.ok) throw new Error('Could not make a sample');
      const blob = await r.blob();
      g.file = new File([blob], `sample_${qs.get('level')}${qs.get('first')}.pdf`, { type: 'application/pdf' });
      g.keep = true; pGrade();
    } catch (e) { fail(e); }
  },
  startGrade: () => startUpload(),
  pg: a => { S.ws.page = Math.max(0, Math.min(S.ws.sub.pages.length - 1, S.ws.page + +a)); S.ws.sel = null; drawWorkspace(false); },
  pgTo: a => { S.ws.page = +a; S.ws.sel = null; drawWorkspace(false); },
  selQ: a => selectQ(+a),
  setMark: a => { const [id, v] = a.split('|'); setMark(+id, +v); },
  approve: async () => {
    try {
      const btn = document.querySelector('[data-act=approve]'); if (btn) { btn.disabled = true; btn.innerHTML = '<span class="spin"></span> Finishing…'; }
      S.ws.sub = await post(`/api/submissions/${S.ws.id}/approve`, { tutor_seconds: (Date.now() - S.ws.t0) / 1000 });
      toast('Approved. Corrections PDF is ready.');
      await refreshMeta(); shellKeep(); drawWorkspace(false);
    } catch (e) { fail(e); drawWorkspace(false); }
  },
  wsMenu: () => $('wsMenu').classList.toggle('hidden'),
  regrade: () => confirmModal('Grade again with AI?', 'All marks and any changes you made on this worksheet are replaced by a fresh AI grading.', 'Grade again', 'regradeYes', ''),
  regradeYes: async () => { try { closeAll(); S.ws.sub = await post(`/api/submissions/${S.ws.id}/regrade`); drawWorkspace(true); } catch (e) { fail(e); } },
  retry: async () => { try { S.ws.sub = await post(`/api/submissions/${S.ws.id}/retry`, { only_failed: true }); drawWorkspace(true); } catch (e) { fail(e); } },
  reopen: async () => { try { S.ws.sub = await post(`/api/submissions/${S.ws.id}/reopen`); closeAll(); toast('Reopened for edits'); drawWorkspace(false); } catch (e) { fail(e); } },
  delSub: () => confirmModal('Delete this worksheet?', 'The PDF, page images, marks and corrections document are deleted. This cannot be undone.', 'Delete', 'delSubYes', ''),
  delSubYes: async () => { try { await post(`/api/submissions/${S.ws.id}/delete`); closeAll(); toast('Worksheet deleted'); go('#/worksheets'); } catch (e) { fail(e); } },
  wsTab: a => go(a ? `#/worksheets?f=${a}` : '#/worksheets'),
  rvMark: a => { const [id, v] = a.split('|'); rvDecide(+id, +v); },
  rvKeep: a => { const [id, v] = a.split('|'); rvDecide(+id, +v); },
  setVal: a => { const [k, v] = a.split('|'); saveSetting(k, v, true); },
  setBool: (a, el) => { el.classList.toggle('on'); saveSetting(a, el.classList.contains('on')); },
  saveKey: async () => {
    const v = $('keyIn').value.trim();
    if (!v) return toast('Paste a key first', 'bad');
    try { await post('/api/settings', { gemini_api_key_new: v, ai_provider: 'gemini' }); toast('API key saved'); await refreshMeta(); pSettings(); } catch (e) { fail(e); }
  },
  testAI: async () => {
    const out = $('testOut'); out.innerHTML = '<span class="spin" style="vertical-align:middle"></span> Asking Gemini…';
    try { const r = await post('/api/ai/test'); out.innerHTML = `<span style="color:var(--good);font-weight:600">${ic('check', 13, 2.6).replace('class="ic"', 'class="ic" style="display:inline;vertical-align:-2px"')} Connected</span> · ${esc(r.model)} answered 17×3 = ${esc(r.answer)} in ${r.seconds}s${r.switched_from ? ` · switched from ${esc(r.switched_from)}, which this key can't use` : ''}`; if (r.switched_from) { await refreshMeta(); setTimeout(pSettings, 2500); } }
    catch (e) { out.innerHTML = `<span style="color:var(--bad)">${esc(e.message)}</span>`; }
  },
};

document.addEventListener('click', e => {
  const a = e.target.closest('[data-act]');
  if (a && !a.disabled) { const fn = A[a.dataset.act]; if (fn) { e.preventDefault(); fn(a.dataset.arg, a, e); return; } }
  const sc = e.target.closest('[data-scroll]');
  if (sc) { e.preventDefault(); $(sc.dataset.scroll).scrollIntoView({ behavior: 'smooth' }); return; }
  const qsel = e.target.closest('[data-qsel]');
  if (qsel && !e.target.closest('button,textarea,summary,details')) selectQ(+qsel.dataset.qsel, false);
  const row = e.target.closest('[data-href]');
  if (row && !e.target.closest('a,button')) go(row.dataset.href);
  if (!e.target.closest('[data-act=wsMenu]') && !e.target.closest('#wsMenu')) { const m = $('wsMenu'); if (m) m.classList.add('hidden'); }
});
$('scrim').addEventListener('click', closeAll);
document.addEventListener('focusout', async e => {
  const t = e.target;
  if (t.dataset && t.dataset.fb) {
    const q = S.ws && S.ws.sub.pages.flatMap(p => p.questions).find(x => x.id === +t.dataset.fb);
    if (!q || q.feedback === t.value) return;
    try { await post(`/api/questions/${t.dataset.fb}`, { feedback: t.value }); q.feedback = t.value; toast('Feedback saved'); } catch (err) { fail(err); }
  }
});
document.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openPalette(); return; }
  if (e.key === 'Escape') return closeAll();
  const typing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName);
  if (typing || $('modal').classList.contains('show') || $('palette').classList.contains('show')) return;
  if (S.route.startsWith('#/w/') && S.ws && S.ws.sub && S.ws.sub.pages.length && S.ws.sub.status !== 'grading') {
    const qs = S.ws.sub.pages[S.ws.page]?.questions || [];
    const i = qs.findIndex(q => q.id === S.ws.sel);
    if (e.key === 'ArrowRight') A.pg(1);
    else if (e.key === 'ArrowLeft') A.pg(-1);
    else if (e.key === 'j' || e.key === 'ArrowDown') { const n = qs[Math.min(qs.length - 1, i + 1)]; if (n) { selectQ(n.id); e.preventDefault(); } }
    else if (e.key === 'k' || e.key === 'ArrowUp') { const n = qs[Math.max(0, i - 1)]; if (n) { selectQ(n.id); e.preventDefault(); } }
    else if (S.ws.sel && S.ws.sub.status !== 'approved' && ['1', 'h', '0'].includes(e.key.toLowerCase())) setMark(S.ws.sel, e.key === '1' ? 1 : e.key === '0' ? 0 : 0.5);
  }
  if (S.route === '#/review' && S.review && S.review.length) {
    const q = S.review[0];
    const m = { '1': 1, h: 0.5, '0': 0 }[e.key.toLowerCase()];
    if (m !== undefined) rvDecide(q.id, m);
    else if (e.key === 'Enter') rvDecide(q.id, q.mark);
  }
});
/* drop a PDF anywhere */
let dragDepth = 0;
const hideDropAll = () => { dragDepth = 0; $('dropall').classList.remove('show'); };
window.addEventListener('dragenter', e => { if (e.dataTransfer && [...e.dataTransfer.types].includes('Files')) { dragDepth++; $('dropall').classList.add('show'); } });
window.addEventListener('dragleave', () => { dragDepth = Math.max(0, dragDepth - 1); if (!dragDepth) $('dropall').classList.remove('show'); });
window.addEventListener('dragover', e => e.preventDefault());
window.addEventListener('drop', e => { e.preventDefault(); hideDropAll(); const f = e.dataTransfer && e.dataTransfer.files[0]; if (f) takeFile(f); });

router();
