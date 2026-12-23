/* Kumark 2.3 · Office and Modern looks */
'use strict';

/* ============================================================ icons */
const P = {
  home: '<path d="M4 10.5 12 4l8 6.5V20a1 1 0 0 1-1 1h-4.5v-6h-5v6H5a1 1 0 0 1-1-1z"/>',
  sheets: '<path d="M6 2.8h8.5L19 7.3V21H6z"/><path d="M14 3v5h5"/>',
  review: '<circle cx="12" cy="12" r="8.2"/><path d="m8.5 12.3 2.4 2.4 4.7-5"/>',
  users: '<circle cx="9" cy="8" r="3.6"/><path d="M2.5 20.5c.6-3.6 3.3-5.8 6.5-5.8s5.9 2.2 6.5 5.8"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18.4 14.9c1.8.9 2.8 2.8 3.1 5.6"/>',
  chart: '<path d="M5 20V12M12 20V5M19 20v-8"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v2.2M12 19.3v2.2M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  search: '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4-4"/>',
  up: '<path d="M12 18V6M6.5 11.5 12 6l5.5 5.5"/>',
  check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
  tick: '<path d="M4.6 12.4 9.4 17.2 19.6 6.8"/>',
  cross: '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
  tri: '<path d="M12 4.6 20 18.6H4z"/>',
  close: '<path d="M6 6l12 12M18 6 6 18"/>',
  back: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
  more: '<circle cx="12" cy="5.5" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="12" cy="18.5" r="1.5"/>',
  pdf: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
  print: '<path d="M7 9V3.5h10V9M7 17H5a1.5 1.5 0 0 1-1.5-1.5v-5A1.5 1.5 0 0 1 5 9h14a1.5 1.5 0 0 1 1.5 1.5v5A1.5 1.5 0 0 1 19 17h-2"/><path d="M7 14h10v6.5H7z"/>',
  trash: '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>',
  refresh: '<path d="M20 11a8 8 0 0 0-14.9-3.5M4 4v4h4M4 13a8 8 0 0 0 14.9 3.5M20 20v-4h-4"/>',
  edit: '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13.5 6.5 4 4"/>',
  open: '<path d="M14 4h6v6M20 4l-9 9"/><path d="M18 14v4.5a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 4 18.5v-11A1.5 1.5 0 0 1 5.5 6H10"/>',
  undo: '<path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
  chev: '<path d="m6 9 6 6 6-6"/>',
  next: '<path d="m9 6 6 6-6 6"/>',
  eye: '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
  eyeoff: '<path d="M3 3l18 18M10.6 5.6A9.6 9.6 0 0 1 12 5.5c6 0 9.5 6.5 9.5 6.5a17 17 0 0 1-3 3.8M6.6 6.6C4 8.3 2.5 12 2.5 12S6 18.5 12 18.5a9.3 9.3 0 0 0 4.4-1.1"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
  out: '<path d="M15 4h3.5A1.5 1.5 0 0 1 20 5.5v13a1.5 1.5 0 0 1-1.5 1.5H15M10 16l-4-4 4-4M6 12h10"/>',
  download: '<path d="M12 4v11M7.5 10.5 12 15l4.5-4.5"/><path d="M4 15v3.5A1.5 1.5 0 0 0 5.5 20h13a1.5 1.5 0 0 0 1.5-1.5V15"/>',
  menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
  alert: '<path d="M12 8.5v4.5M12 16.5h.01"/><circle cx="12" cy="12" r="9"/>',
  clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
  stack: '<path d="M12 3.5 21 8l-9 4.5L3 8z"/><path d="m3 12 9 4.5 9-4.5"/><path d="m3 16 9 4.5 9-4.5"/>',
  scan: '<path d="M4 8V5.5A1.5 1.5 0 0 1 5.5 4H8M16 4h2.5A1.5 1.5 0 0 1 20 5.5V8M20 16v2.5a1.5 1.5 0 0 1-1.5 1.5H16M8 20H5.5A1.5 1.5 0 0 1 4 18.5V16"/><path d="M4 12h16"/>',
  split: '<path d="M4 12h16"/><path d="M8 7l-4 5 4 5M16 7l4 5-4 5"/>',
  join: '<path d="M4 12h16"/><path d="M8 7l4 5-4 5M16 7l-4 5 4 5"/>',
  person: '<circle cx="12" cy="8" r="3.8"/><path d="M4.5 20.5c.8-4 3.8-6.3 7.5-6.3s6.7 2.3 7.5 6.3"/>',
  flip: '<path d="M12 4v16"/><path d="M8 8 4 12l4 4M16 8l4 4-4 4"/>',
};
const ic = (n, s = 20, w = 2) => `<svg class="ic" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${P[n] || ''}</svg>`;
const MARK_IC = { 1: 'tick', 0.5: 'tri', 0: 'cross' };

/* ============================================================ helpers */
const $ = id => document.getElementById(id);
const root = $('root');
const S = { me: null, ov: null, students: [], subs: null, ws: null, pi: 0, sel: null, open: new Set(), timer: null, dlg: null, upl: null, route: '', settings: {} };
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fm = v => v == null || v === '' || isNaN(+v) ? '–' : (Number.isInteger(+v) ? String(+v) : String(+(+v).toFixed(1)).replace(/\.5$/, '½').replace(/^0½$/, '½'));
const num1 = v => v == null ? '–' : String(+(+v).toFixed(1));
const pct = (s, m) => m ? Math.round(1000 * s / m) / 10 : null;
const ini = n => String(n || '?').trim().split(/\s+/).map(w => w[0] || '').join('').slice(0, 2).toUpperCase() || '?';
const first = n => String(n || '').trim().split(/\s+/)[0] || '';
const ago = t => {
  if (!t) return '';
  const m = (Date.now() / 1000 - t) / 60;
  return m < 1 ? 'just now' : m < 60 ? `${Math.round(m)} min ago` : m < 1440 ? `${Math.round(m / 60)} h ago` : m < 10080 ? `${Math.round(m / 1440)} d ago` : new Date(t * 1000).toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
};
const sheetsOf = s => {
  if (!s.level && !s.first_sheet) return '';
  const r = s.first_sheet ? (s.sheet_count > 1 ? `${s.first_sheet}–${s.first_sheet + s.sheet_count - 1}` : `${s.first_sheet}`) : '';
  return `${s.level || ''} ${r}`.trim();
};
const nextOf = st => st && st.level ? `${st.level} ${st.next_sheet || 1}` : '';
const busy = st => st === 'queued' || st === 'grading';
const STATE = { queued: ['Waiting', 'live'], grading: ['Marking', 'live'], needs_review: ['To review', 'red'], graded: ['To review', 'red'], approved: ['Approved', 'ok'], failed: ['Failed', 'red'] };
const stateHtml = st => { const [t, c] = STATE[st] || [st, '']; return `<span class="state ${c}"><i></i>${t}</span>`; };
const KSTATE = { uploading: ['Not started', ''], reading: ['Reading', 'live'], sorting: ['Sorting', 'live'], sort: ['Sort out', 'red'], blocked: ['Rescan needed', 'red'], review: ['To review', 'red'], ready: ['Ready to print', 'ok'], printed: ['Printed', 'ok'], failed: ['Failed', 'red'] };
const kstateHtml = st => { const [t, c] = KSTATE[st] || [st, '']; return `<span class="state ${c}"><i></i>${t}</span>`; };
const kbusy = st => st === 'reading' || st === 'sorting';
const stackName = k => { const d = new Date(k.created_at * 1000), today = new Date().toDateString() === d.toDateString(); return `Stack from ${today ? '' : d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) + ', '}${d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })}`; };
// what each tag on a package or sheet means, in a few words
const TAG = { part_set: 'Part set', missing: 'Sheets missing', corrected: 'Number corrected', upside_down: 'Upside down', turned: 'Turned over',
  name_later: 'Name on a later sheet', no_name: 'No name written', repeat: 'Repeat', same_name: 'Same short name', reordered: 'Pile was out of order',
  gap: 'Sheets skipped', name_unclear: 'Name hard to read', merged: 'Joined', split: 'Split', blank: 'Blank', not_worksheet: 'Not a worksheet', left_out: 'Left out' };
const TAG_TIP = { part_set: 'Fewer sheets than this student’s workload set. Join it to the package before if they belong together.',
  missing: 'There is a gap in the sheet numbers.', corrected: 'One sheet number was misread and put right from the sheets around it.',
  upside_down: 'A sheet sat upside down in the stack. Its marks print upside down too, so they land on its questions.',
  turned: 'A sheet was turned over in the stack. Each side still gets its own marks.', name_later: 'The name was written on a later sheet than the first.',
  no_name: 'No name was written. Kumark placed it from the sheet numbers.', repeat: 'These sheets come before where the student had got to.',
  same_name: 'Two students share this short name; the sheet numbers decided.', reordered: 'The pile was out of order; Kumark put it back in sheet order.',
  gap: 'A sheet or two is missing between this pile and the one before.', name_unclear: 'The first name matched but the initial was hard to read.' };
const tagsHtml = (tags, cls = '') => (tags || []).filter(t => !String(t).startsWith('missing:')).map(t => `<span class="tagp ${cls}" title="${esc(TAG_TIP[t] || '')}">${esc(TAG[t] || t)}</span>`).join('')
  + ((tags || []).filter(t => String(t).startsWith('missing:')).length ? `<span class="tagp" title="Missing sheet numbers">Missing ${esc((tags || []).filter(t => String(t).startsWith('missing:')).map(t => t.slice(8)).join(', '))}</span>` : '');
// Short form (10, 9, 8 ... or a letter) where space is tight; the printed label (80%, A) where there's room. Never both.
const gradeShort = g => !g ? '' : g.points ? String(g.points) : String(g.grade).replace(/^~\s*/, '');
const gradeLong = g => !g ? '' : String(g.grade).replace(/^~\s*/, '');
const gradeCls = g => g && g.points === 10 ? 'top' : g && g.points != null && g.points <= 6 ? 'low' : '';
const gradePills = (gs, max = 3) => `<span class="gpills">${gs.slice(0, max).map(g => `<span class="gp ${gradeCls(g)}" title="${esc(g.label)}: ${esc(gradeLong(g))}, ${g.mistakes} mistake${g.mistakes === 1 ? '' : 's'}">${esc(gradeShort(g))}</span>`).join('')}${gs.length > max ? `<span class="gp more">+${gs.length - max}</span>` : ''}</span>`;
const scoreHtml = s => (s.grades || []).length ? gradePills(s.grades)
  : s.max_score ? `<span class="sc ${s.status === 'needs_review' || s.status === 'graded' ? 'red' : ''}">${fm(s.score)}/${fm(s.max_score)}</span>` : '<span class="sc mu">—</span>';
const typing = e => { const t = e.target; return t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable); };
const debounce = (fn, ms) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };

/* ---- looks: "office" (the default) or "modern" ---- */
const THEMES = { office: 'Office', modern: 'Modern' };
function getTheme() { try { const t = localStorage.getItem('kumark-theme'); return t === 'modern' || t === 'sun' ? 'modern' : 'office'; } catch (e) { return 'office'; } }
function setTheme(t, animate = false) {
  const apply = () => { try { localStorage.setItem('kumark-theme', t); } catch (e) { /* private window: this session only */ } document.documentElement.dataset.theme = t; };
  if (animate && document.startViewTransition && !matchMedia('(prefers-reduced-motion: reduce)').matches) document.startViewTransition(apply);
  else apply();
}
setTheme(getTheme());

class SignedOut extends Error {}
async function api(path, body) {
  const init = body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) };
  let r;
  try { r = await fetch(path, init); } catch (e) { throw new Error('Kumark isn’t running. Start it with run.bat, then refresh.'); }
  const d = await r.json().catch(() => ({}));
  if (r.status === 401 && d.signed_out) { signedOut(); throw new SignedOut('Signed out'); }
  if (!r.ok) throw new Error(d.error || `Something went wrong (${r.status})`);
  return d;
}
const post = (p, b = {}) => api(p, b);

function snack(msg, err = false) {
  const box = $('snacks'), el = document.createElement('div');
  el.className = 'snack' + (err ? ' err' : '');
  el.innerHTML = (err ? ic('alert', 18) : ic('check', 18, 2.4)) + `<span>${esc(msg)}</span>`;
  box.appendChild(el);
  while (box.children.length > 3) box.firstChild.remove();
  setTimeout(() => { el.classList.add('out'); setTimeout(() => el.remove(), 220); }, err ? 6000 : 2800);
}
const fail = e => { if (!(e instanceof SignedOut)) snack(e && e.message ? e.message : String(e), true); };
function withBusy(btn, fn) {
  return async (...a) => {
    if (btn) { if (btn.classList.contains('busy')) return; btn.classList.add('busy'); btn.disabled = true; }
    try { return await fn(...a); } catch (e) { fail(e); } finally { if (btn && btn.isConnected) { btn.classList.remove('busy'); btn.disabled = false; } }
  };
}
function stagger(el) { el.querySelectorAll('.stagger').forEach(g => [...g.children].forEach((c, i) => c.style.setProperty('--i', Math.min(i, 12)))); }
function chips(n, total, cls) {
  const out = [];
  for (let i = 0; i < total; i++) out.push(`<i class="${i < n ? cls : ''}" style="--i:${i}"></i>`);
  return out.join('');
}

/* ============================================================ boot & auth */
async function boot() {
  root.innerHTML = '<div class="loading"><span class="seal">K</span></div>';
  let st;
  try { st = await api('/api/auth/status'); } catch (e) { root.innerHTML = `<div class="loading"><div class="empty"><span class="seal">K</span><b>Kumark isn’t running</b>Start it with run.bat, then refresh this page.</div></div>`; return; }
  S.centre = st.centre_name;
  if (!st.signed_in) return renderAuth(st.has_accounts ? 'signin' : 'signup', !st.has_accounts);
  S.me = st.account;
  await enterApp();
}

function signedOut() {
  if (!S.me) return;
  S.me = null;
  clearTimer();
  closeAll();
  renderAuth('signin', false, 'You were signed out. Sign in again to continue.');
}

function renderAuth(mode, firstRun, note = '') {
  clearTimer();
  closeAll();
  S.me = null;
  document.title = 'Sign in · Kumark';
  root.innerHTML = `<div class="auth">
    <div class="art"><div class="ring2"></div><div class="bigsun"></div>
      <div class="brand"><span class="seal">K</span><b>Kumark</b></div>
      <h1>Marking, streamlined.</h1><p>Drop in a scanned worksheet, check the marks in seconds, and print the corrections straight onto the page.</p></div>
    <div class="formside"><div class="box" id="authbox"></div></div></div>`;
  drawAuthForm(mode, firstRun, note);
}

function drawAuthForm(mode, firstRun, note = '') {
  const up = mode === 'signup';
  $('authbox').innerHTML = `
    <h2>${up ? (firstRun ? 'Set up Kumark' : 'Create an account') : 'Welcome back'}</h2>
    <div class="sub">${up ? (firstRun ? 'Name your centre and create the first instructor account.' : 'Each instructor at your centre gets their own sign-in.') : esc(note || 'Sign in to keep marking.')}</div>
    <div class="seg2 ${up ? 'right' : ''}"><span class="knob"></span><button type="button" class="${up ? '' : 'on'}" data-mode="signin">Sign in</button><button type="button" class="${up ? 'on' : ''}" data-mode="signup">Create account</button></div>
    <form class="form" id="authform" novalidate>
      ${up && firstRun ? '<label class="field"><span>Centre name</span><input class="inp" name="centre_name" autocomplete="organization" maxlength="80"></label>' : ''}
      ${up ? '<label class="field"><span>Your name</span><input class="inp" name="name" autocomplete="name" maxlength="60"></label>' : ''}
      <label class="field"><span>Email</span><input class="inp" name="email" type="email" autocomplete="${up ? 'email' : 'username'}"></label>
      <label class="field"><span>Password</span><div class="pw"><input class="inp" name="password" type="password" autocomplete="${up ? 'new-password' : 'current-password'}" placeholder="${up ? 'At least 8 characters' : ''}"><button type="button" data-act="pw" aria-label="Show password">${ic('eye', 18)}</button></div></label>
      <div class="ferr" id="autherr"></div>
      <button class="btn p" type="submit">${up ? 'Create account' : 'Sign in'}</button>
    </form>
    <div class="fine">You stay signed in on this computer for 30 days.</div>`;
  const form = $('authform');
  setTimeout(() => form.querySelector('input').focus(), 60);
  $('authbox').querySelectorAll('[data-mode]').forEach(b => b.onclick = () => { if (b.dataset.mode !== mode) drawAuthForm(b.dataset.mode, firstRun); });
  form.querySelector('[data-act=pw]').onclick = e => {
    const i = form.password, show = i.type === 'password';
    i.type = show ? 'text' : 'password';
    e.currentTarget.innerHTML = ic(show ? 'eyeoff' : 'eye', 18);
  };
  form.onsubmit = async e => {
    e.preventDefault();
    const btn = form.querySelector('button[type=submit]'), err = $('autherr');
    const data = Object.fromEntries(new FormData(form));
    form.querySelectorAll('.inp').forEach(i => i.classList.remove('err'));
    const bad = (name, msg) => { err.textContent = msg; const i = form[name]; if (i) { i.classList.add('err'); i.focus(); } };
    if (up && firstRun && !String(data.centre_name || '').trim()) return bad('centre_name', 'Enter your centre’s name');
    if (up && !String(data.name || '').trim()) return bad('name', 'Enter your name');
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(String(data.email || '').trim())) return bad('email', 'Enter a valid email address');
    if (up && String(data.password || '').length < 8) return bad('password', 'Use a password of at least 8 characters');
    if (!data.password) return bad('password', 'Enter your password');
    err.textContent = '';
    btn.classList.add('busy'); btn.disabled = true;
    try {
      const r = await post(up ? '/api/auth/signup' : '/api/auth/signin', data);
      S.me = r.account;
      await enterApp();
      snack(up ? `Welcome to Kumark, ${first(r.account.name)}` : `Signed in as ${r.account.name}`);
    } catch (ex) {
      err.textContent = ex.message;
      btn.classList.remove('busy'); btn.disabled = false;
    }
  };
}

async function signOut() {
  try { await post('/api/auth/signout'); } catch (e) { /* signing out anyway */ }
  S.me = null;
  renderAuth('signin', false, 'You’re signed out.');
}

/* ============================================================ shell */
async function enterApp() {
  root.innerHTML = `<div class="app" id="app">
    <header class="topbar" id="topbar"></header>
    <aside class="side" id="side"></aside><div class="scrim2" id="scrim2"></div>
    <div class="main" id="main"><div class="mtop"><button class="icb" data-act="menu" aria-label="Menu">${ic('menu', 20)}</button><span class="seal">K</span><b>Kumark</b><button class="icb" data-act="newStack" aria-label="Scan a stack">${ic('plus', 20, 2.4)}</button></div><div id="view"></div></div></div>`;
  $('scrim2').onclick = () => $('app').classList.remove('menu-open');
  await Promise.all([loadMeta(), loadStudents()]);
  route();
}
async function loadMeta() { try { S.ov = await api('/api/overview'); S.settings = S.ov.settings || {}; } catch (e) { fail(e); S.ov = S.ov || {}; } }
async function loadStudents() { try { S.students = (await api('/api/students')).students; } catch (e) { fail(e); } }

function drawSide(active) {
  const side = $('side');
  if (!side) return;
  const o = S.ov || {};
  const recent = [...S.students].sort((a, b) => (b.last_at || b.created_at || 0) - (a.last_at || a.created_at || 0)).slice(0, 6);
  const nav = [['today', 'Today', 'home', '#/'], ['stacks', 'Stacks', 'stack', '#/stacks'], ['worksheets', 'Worksheets', 'sheets', '#/worksheets'], ['review', 'Review', 'review', '#/review'], ['students', 'Students', 'users', '#/students'], ['insights', 'Insights', 'chart', '#/insights']];
  const html = `
    <div class="brand"><span class="seal">K</span><b>Kumark</b></div>
    <button class="newbtn" data-act="newStack">${ic('plus', 18, 2.6)}Scan a stack<kbd>N</kbd></button>
    <nav class="nav">${nav.map(([k, l, i, h]) => `<a class="ni ${active === k ? 'on' : ''}" href="${h}">${ic(i, 19)}${l}${k === 'review' && o.to_review ? `<span class="badge">${o.to_review > 99 ? '99+' : o.to_review}</span>` : ''}</a>`).join('')}</nav>
    <div class="slab"><span>Students</span><a href="#/students">All</a></div>
    <div>${recent.length ? recent.map(s => `<a class="stu" href="#/students/${s.id}"><span class="av">${esc(ini(s.name))}</span><span class="nm">${esc(s.name)}</span><span class="nx">${s.level ? 'Next ' + esc(nextOf(s)) : 'New'}</span></a>`).join('') : '<a class="stu" href="#/students" data-act="addStudent">Add your first student</a>'}</div>
    <div class="foot"><a class="ni ${active === 'settings' ? 'on' : ''}" href="#/settings">${ic('settings', 19)}Settings</a>
      <button class="acct" data-act="acct" aria-label="Account"><span class="av">${esc(S.me ? S.me.initials : '?')}</span><div><b>${esc(S.me ? S.me.name : '')}</b><small>${esc((S.ov && S.ov.settings && S.ov.settings.centre_name) || S.centre || (S.me ? S.me.email : ''))}</small></div></button></div>`;
  if (side._h !== html) { side.innerHTML = html; side._h = html; }
  const top = $('topbar');
  if (top) {
    const centre = (S.ov && S.ov.settings && S.ov.settings.centre_name) || S.centre || '';
    const th = `<button class="tb-ic tb-menu" data-act="menu" aria-label="Menu">${ic('menu', 18)}</button>
      <a class="tb-brand" href="#/"><span class="seal">K</span><b>Kumark</b>${centre ? `<span class="tb-centre">${esc(centre)}</span>` : ''}</a>
      <button class="tb-search" data-act="palette">${ic('search', 16)}<span>Search students, worksheets and pages</span><kbd>Ctrl K</kbd></button>
      <div class="tb-r"><button class="tb-ic" data-act="newStack" title="Scan a stack (N)" aria-label="Scan a stack">${ic('plus', 18, 2.2)}</button>
        <a class="tb-ic" href="#/review" title="To review" aria-label="To review">${ic('review', 18)}${o.to_review ? `<span class="tb-badge">${o.to_review > 99 ? '99+' : o.to_review}</span>` : ''}</a>
        <a class="tb-ic" href="#/settings" title="Settings" aria-label="Settings">${ic('settings', 18)}</a>
        <button class="tb-acct" data-act="acct" aria-label="Account"><span class="av">${esc(S.me ? S.me.initials : '?')}</span><span class="tb-name">${esc(S.me ? S.me.name : '')}</span>${ic('chev', 14)}</button></div>`;
    if (top._h !== th) { top.innerHTML = th; top._h = th; }
  }
}
function crumbs(list) { return `<nav class="crumbs" aria-label="Breadcrumb"><a href="#/">Home</a>${list.map(([t, h]) => `${ic('next', 12)}${h ? `<a href="${h}">${esc(t)}</a>` : `<span>${esc(t)}</span>`}`).join('')}</nav>`; }
const WHEAD = `<div class="wr whead" aria-hidden="true"><span>Student</span><span>Sheets</span><span>Status</span><span>Grades</span></div>`;

function render(html) {
  const v = $('view');
  if (!v) return;
  v.innerHTML = `<div class="page">${html}</div>`;
  stagger(v);
}

/* ============================================================ router */
const ROUTES = [
  [/^#?\/?$/, () => pToday(), 'today'],
  [/^#\/stacks$/, () => pStacks(), 'stacks'],
  [/^#\/stacks\/(\d+)$/, m => pStack(+m[1]), 'stacks'],
  [/^#\/worksheets$/, () => pWorksheets(), 'worksheets'],
  [/^#\/w\/(\d+)$/, m => pWorksheet(+m[1]), 'worksheets'],
  [/^#\/review$/, () => pReview(), 'review'],
  [/^#\/students$/, () => pStudents(), 'students'],
  [/^#\/students\/(\d+)$/, m => pStudent(+m[1]), 'students'],
  [/^#\/insights$/, () => pInsights(), 'insights'],
  [/^#\/settings$/, () => pSettings(), 'settings'],
];
function clearTimer() { if (S.timer) { clearTimeout(S.timer); S.timer = null; } }
async function route() {
  if (!S.me || !$('view')) return;
  clearTimer();
  closeMenu();
  const h = location.hash || '#/';
  const app = $('app');
  if (app) app.classList.remove('menu-open');
  for (const [rx, fn, nav] of ROUTES) {
    const m = h.match(rx);
    if (m) {
      S.route = h;
      drawSide(nav);
      const main = $('main');
      if (main) main.scrollTop = 0;
      try { await fn(m); } catch (e) { fail(e); }
      return;
    }
  }
  location.hash = '#/';
}
window.addEventListener('hashchange', route);

/* ============================================================ TODAY */
async function pToday() {
  document.title = 'Today · Kumark';
  await Promise.all([loadMeta(), loadSubs()]);
  if (!/^#?\/?$/.test(location.hash || '#/')) return;
  drawSide('today');
  const d = new Date();
  render(crumbs([['Today']]) + `
    <div class="phead"><div class="t"><div class="eyebrow">${esc([d.toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' }), S.settings.centre_name].filter(Boolean).join(' · '))}</div><h1>Today</h1></div>
      <div class="r only-search"><button class="search-pill" data-act="palette">${ic('search', 18)}<span>Search students and sheets</span><kbd>Ctrl K</kbd></button></div></div>
    <div class="grid stagger">
      <div class="card tray" data-act="newStack" role="button" tabindex="0" aria-label="Scan a stack"><div class="sun"><span>${ic('up', 26, 2.6)}</span></div>
        <div style="min-width:0"><h2>Scan a stack</h2><p>Write each student’s name on the first sheet of their pile, then scan the whole stack. Kumark marks it and sorts it into each student’s packages.</p>
          <div class="picks"><button class="btn p sm" data-act="newStack">${ic('scan', 16)}Scan a stack</button><button class="btn s sm" data-act="new">${ic('person', 16)}One student</button></div></div></div>
      <div class="card stats" id="stats"></div>
    </div>
    <div class="row2 stagger">
      <div class="col"><div class="card" id="recentStacks"></div><div class="card"><div class="lh"><h2>Recent worksheets</h2><a href="#/worksheets">All worksheets</a></div><div id="recent"></div></div></div>
      <div class="card rvcard" id="tor"></div>
    </div>`);
  drawToday();
  pollToday();
}
async function loadSubs() { try { S.subs = (await api('/api/submissions')).submissions; } catch (e) { fail(e); S.subs = S.subs || []; } }
function drawToday() {
  const o = S.ov || {}, subs = S.subs || [];
  const ks = $('recentStacks');
  if (ks) {
    const list = o.stacks || [];
    ks.innerHTML = `<div class="lh"><h2>Recent stacks</h2><a href="#/stacks">All stacks</a></div>` + (list.length ? KHEAD + list.map(krow).join('')
      : `<div class="empty"><span class="seal">K</span><b>No stacks yet</b>Scan a stack of worksheets from several students to have it marked and sorted.</div>`);
  }
  const wk = o.worksheets_week || 0, tr = o.to_review || 0;
  const st = $('stats');
  if (st) st.innerHTML = `
    <div class="st"><small>Marked this week</small><b>${wk}</b><div class="chips">${wk ? chips(Math.min(wk, 20), Math.min(wk, 20), 'f') + (wk > 20 ? `<em>+${wk - 20}</em>` : '') : '<span class="none">None yet</span>'}</div></div>
    <div class="st"><small>Average score</small><b>${o.avg_score == null ? '–' : Math.round(o.avg_score)}<sub>${o.avg_score == null ? '' : '%'}</sub></b><div class="chips">${o.avg_score == null ? '<span class="none">After the first worksheet</span>' : chips(Math.round(o.avg_score / 10), 10, 'f')}</div></div>
    <div class="st"><small>AI grading accuracy</small><b>${o.agreement == null ? '–' : num1(o.agreement)}<sub>${o.agreement == null ? '' : '%'}</sub></b><div class="chips">${o.agreement == null ? '<span class="none">After your first approval</span>' : chips(Math.round(o.agreement / 10), 10, 'f')}</div></div>
    <div class="st"><small>To review</small><b class="${tr ? 'red' : ''}">${tr}</b><div class="chips">${tr ? chips(Math.min(tr, 20), Math.min(tr, 20), 'r') + (tr > 20 ? `<em>+${tr - 20}</em>` : '') : '<span class="none">All caught up</span>'}</div></div>`;
  const rc = $('recent');
  if (rc) rc.innerHTML = (o.recent || []).length ? WHEAD + (o.recent || []).map(wrow).join('') : `<div class="empty"><span class="seal">K</span><b>No worksheets yet</b>Packages from your stacks and one-student uploads appear here.</div>`;
  const todo = subs.filter(s => s.status === 'needs_review' || s.status === 'graded');
  const tor = $('tor');
  if (tor) tor.innerHTML = `<h2>To review ${todo.length ? `<span>${todo.length}</span>` : ''}</h2>` + (todo.length
    ? todo.slice(0, 5).map(s => `<div class="rv" data-href="#/w/${s.id}" role="link" tabindex="0"><span class="av">${esc(ini(s.student_name))}</span><div style="min-width:0"><b>${esc(s.student_name)}${s.pending_review ? `<span class="flag">${s.pending_review} unsure</span>` : ''}</b><small>${esc(sheetsOf(s) || s.page_count + ' pages')} · ${esc(ago(s.graded_at || s.created_at))}</small></div>${scoreHtml(s)}</div>`).join('')
      + (todo.length > 5 ? `<a class="link" href="#/review" style="display:block;text-align:center;padding:6px">See all ${todo.length}</a>` : '')
    : `<div class="empty" style="padding:20px 10px 24px"><span class="seal">✓</span><b>All caught up</b>Nothing is waiting for you.</div>`);
}
function wrow(s) {
  return `<div class="wr" data-href="#/w/${s.id}" role="link" tabindex="0"><span class="nm"><span class="av">${esc(ini(s.student_name))}</span><span>${esc(s.student_name)}</span></span>
    <span class="mu">${esc(sheetsOf(s) || (s.page_count ? s.page_count + ' pages' : ''))}${s.minutes ? ' · ' + num1(s.minutes) + ' min' : ''}</span>${stateHtml(s.status)}${busy(s.status) || s.status === 'failed' ? '<span class="sc mu">—</span>' : scoreHtml(s)}</div>`;
}
const KHEAD = `<div class="wr whead krow" aria-hidden="true"><span>Stack</span><span>Students</span><span>Status</span><span>Packages</span></div>`;
function krow(k) {
  const names = (k.names || []).map(first).join(', ') + (k.students > (k.names || []).length ? ` +${k.students - k.names.length}` : '');
  return `<div class="wr krow" data-href="#/stacks/${k.id}" role="link" tabindex="0"><span class="nm"><span class="av">${ic('stack', 15)}</span><span>${esc(stackName(k))}</span></span>
    <span class="mu">${esc(names || (k.sheet_count ? k.sheet_count + ' sheets' : k.page_count + ' pages'))}</span>${kstateHtml(k.status)}<span class="sc">${k.packages ? `${k.approved}/${k.packages}` : '—'}</span></div>`;
}
function pollToday() {
  const live = (S.ov && S.ov.in_progress) || (S.subs || []).some(s => busy(s.status)) || ((S.ov && S.ov.stacks) || []).some(k => kbusy(k.status));
  if (!live) return;
  S.timer = setTimeout(async () => {
    if (!/^#?\/?$/.test(location.hash || '#/')) return;
    const before = JSON.stringify([S.ov && S.ov.recent, S.ov && S.ov.stacks, S.subs]);
    await Promise.all([loadMeta(), loadSubs()]);
    if (!/^#?\/?$/.test(location.hash || '#/')) return;
    if (JSON.stringify([S.ov && S.ov.recent, S.ov && S.ov.stacks, S.subs]) !== before) { drawToday(); drawSide('today'); }
    pollToday();
  }, 2500);
}

/* ============================================================ WORKSHEETS */
async function pWorksheets() {
  document.title = 'Worksheets · Kumark';
  render(crumbs([['Worksheets']]) + `<div class="phead"><div class="t"><div class="eyebrow">Every package from a stack, and every one-student upload</div><h1>Worksheets</h1></div>
    <div class="r"><button class="btn p" data-act="newStack">${ic('scan', 18)}Scan a stack</button><button class="btn s" data-act="new">${ic('person', 18)}One student</button><div class="search-pill" style="cursor:text">${ic('search', 18)}<input id="wq" placeholder="Search by student, level or sheet" style="border:0;background:none;outline:none;flex:1;min-width:0;height:100%" aria-label="Search worksheets"></div></div></div>
    <div class="card" id="wlist"><div class="empty">Loading…</div></div>`);
  const draw = async () => {
    const q = $('wq') ? $('wq').value.trim() : '';
    try {
      const r = await api('/api/submissions?q=' + encodeURIComponent(q));
      if (!$('wlist')) return;
      $('wlist').innerHTML = r.submissions.length ? WHEAD + `<div class="stagger">${r.submissions.map(wrow).join('')}</div>` : `<div class="empty"><span class="seal">K</span><b>${q ? 'Nothing matches' : 'No worksheets yet'}</b>${q ? 'Try a student’s name, a level like C, or a sheet number.' : 'Scan a stack, or upload one student’s worksheet, to see it here.'}</div>`;
      stagger($('wlist'));
      if (r.submissions.some(s => busy(s.status))) { clearTimer(); S.timer = setTimeout(() => { if (location.hash === '#/worksheets') draw(); }, 3000); }
    } catch (e) { fail(e); }
  };
  $('wq').addEventListener('input', debounce(draw, 220));
  draw();
}

/* ============================================================ WORKSHEET */
async function pWorksheet(id) {
  S.ws = null; S.pi = 0; S.sel = null; S.open = new Set();
  render(`<div class="phead"><div class="t"><div class="eyebrow">Worksheet</div><h1 class="sm">&nbsp;</h1></div></div><div class="card grading"><div class="sun"><span>${ic('up', 26, 2.6)}</span></div></div>`);
  let s;
  try { s = await api('/api/submissions/' + id); } catch (e) {
    if (e instanceof SignedOut) return;
    render(`<div class="card empty"><span class="seal">K</span><b>Worksheet not found</b><a class="link" href="#/worksheets">Back to worksheets</a></div>`);
    return;
  }
  if (location.hash !== '#/w/' + id) return;
  S.ws = s;
  S.wsOpened = Date.now();
  const firstWrong = s.pages.findIndex(p => p.questions.some(q => q.mark < 1));
  S.pi = firstWrong >= 0 ? firstWrong : 0;
  drawWorksheet();
  if (busy(s.status)) pollWs(id);
}
function pollWs(id) {
  clearTimer();
  S.timer = setTimeout(async () => {
    if (location.hash !== '#/w/' + id) return;
    let s;
    try { s = await api('/api/submissions/' + id); } catch (e) { fail(e); return; }
    if (location.hash !== '#/w/' + id) return;
    const was = S.ws.status;
    S.ws = s;
    if (busy(s.status)) { drawGradingProgress(); pollWs(id); }
    else {
      const firstWrong = s.pages.findIndex(p => p.questions.some(q => q.mark < 1));
      S.pi = firstWrong >= 0 ? firstWrong : 0;
      drawWorksheet();
      Promise.all([loadMeta(), loadStudents()]).then(() => drawSide('worksheets'));
      if (busy(was) && s.status !== 'failed') snack(`Marked: ${fm(s.score)} of ${fm(s.max_score)}`);
    }
  }, 1400);
}

function wsHeader(s) {
  const t0 = s.pages.find(p => p.time_start), t1 = s.pages.slice().reverse().find(p => p.time_end);
  const range = (s.sheet_count || 1) === 1 && t0 && t1 ? ` · ${esc(t0.time_start)}–${esc(t1.time_end)}` : '';
  const minutes = s.minutes != null ? `<span class="mc">Worked <b>${num1(s.minutes)} min</b>${range}</span>` : '';
  const done = !busy(s.status) && s.status !== 'failed';
  const trail = s.stack_id ? [['Stacks', '#/stacks'], [stackName({ created_at: s.stack_created_at }), `#/stacks/${s.stack_id}`]] : [['Worksheets', '#/worksheets']];
  return crumbs([...trail, [s.student_name + (sheetsOf(s) ? ' · ' + sheetsOf(s) : '')]]) + `<div class="phead">
    <div class="t"><div class="eyebrow">${s.stack_id ? `Package from a stack · scanned ${esc(ago(s.stack_created_at))}` : `One-student upload · ${esc(ago(s.created_at))}`}</div><h1 class="sm">${esc(s.student_name)}</h1>
      <div class="meta" id="metachips">${metaChips(s, minutes, done)}</div></div>
    <div class="r" id="wsacts">${wsActions(s)}</div></div>`;
}
function metaChips(s, minutes, done) {
  return [
    s.level ? `<span class="mc">Level <b>${esc(s.level)}</b></span>` : (done ? '<span class="mc miss" data-act="details">Level?</span>' : ''),
    s.first_sheet ? `<span class="mc">Sheets <b>${esc(sheetsOf(s).replace(/^\S+\s/, '') || s.first_sheet)}</b></span>` : (done ? '<span class="mc miss" data-act="details">Sheet?</span>' : ''),
    `<span class="mc">${s.page_count} page${s.page_count === 1 ? '' : 's'}</span>`,
    minutes || (done ? '<span class="mc miss" data-act="details">Minutes?</span>' : ''),
    s.student_level ? `<span class="mc">Next <b>${esc(s.student_level)} ${s.student_next || 1}</b></span>` : '',
    tagsHtml(s.tags, 'mc'),
  ].join('');
}
function wsActions(s) {
  const more = `<button class="icb" data-act="wsmenu" aria-label="More">${ic('more', 20)}</button>`;
  if (busy(s.status)) return more;
  if (s.status === 'failed') return more;
  const corr = s.stack_id ? `<button class="btn s" data-act="printPkg">${ic('print', 18)}Print this package</button>`
    : `<button class="btn s" data-act="corr">${ic('print', 18)}Corrections PDF</button>`;
  if (s.status === 'approved') return `${corr}<span class="mc approved-chip">${ic('check', 16, 2.6)}Approved${s.approved_by_name ? ' by ' + esc(first(s.approved_by_name)) : ''}</span>${more}`;
  return `${corr}<button class="btn p" data-act="approve">${ic('check', 18, 2.6)}Approve marking</button>${more}`;
}

function drawWorksheet() {
  const s = S.ws;
  document.title = `${s.student_name} · Kumark`;
  if (busy(s.status)) {
    render(wsHeader(s) + `<div class="card grading" id="grading"></div>`);
    drawGradingProgress();
    return;
  }
  if (s.status === 'failed') {
    render(wsHeader(s) + `<div class="card failbox"><span class="seal">!</span><div><h2>Marking stopped</h2><p>${esc(s.error || 'Something went wrong.')}</p><button class="btn p" data-act="retry">${ic('refresh', 18)}Try again</button> <a class="btn g" href="#/settings">Check settings</a></div></div>`);
    return;
  }
  const miss = s.missing || [];
  render(wsHeader(s) + (miss.length ? missingBanner(miss) : '') + `
    <div class="wg">
      <div class="desk"><div class="tabs" id="tabs"></div><div class="sheet" id="sheet"></div>
        <div class="legend"><span>${ic('cross', 15, 2.6).replace('class="ic"', 'class="ic" style="color:var(--red)"')}Wrong</span><span>${ic('tri', 15, 2.4).replace('class="ic"', 'class="ic" style="color:var(--red)"')}Half</span><span>${ic('tick', 15, 2.6).replace('class="ic"', 'class="ic" style="color:var(--red)"')}${S.settings.overlay_correct ? 'Correct' : 'Whole page correct'}</span><span><svg class="ic" width="18" height="13" viewBox="0 0 18 13" aria-hidden="true"><ellipse cx="9" cy="6.5" rx="7.6" ry="5.2" fill="none" stroke="var(--red)" stroke-width="2"/></svg>Sheet grade</span><span class="mu">What you see is what prints</span></div></div>
      <div class="panel"><div class="card scorecard" id="scorecard"></div><div class="card qcard" id="qcard"></div></div>
    </div>`);
  drawTabs(); drawSheet(true); drawScore(false); drawQuestions();
}
function missingBanner(miss) {
  const lab = { level: 'Level', sheet: 'First sheet', minutes: 'Minutes' };
  return `<form class="banner" id="missform">${ic('alert', 20)}<div class="grow"><b>Kumark couldn’t read ${miss.map(m => lab[m].toLowerCase()).join(', ').replace(/, ([^,]*)$/, ' or $1')}.</b> Add ${miss.length > 1 ? 'them' : 'it'} to keep the student’s progress right.</div>
    ${miss.map(m => `<input class="inp" name="${m === 'sheet' ? 'first_sheet' : m}" placeholder="${lab[m]}" ${m === 'level' ? 'maxlength="3"' : 'inputmode="decimal"'} aria-label="${lab[m]}">`).join('')}<button class="btn p sm" type="submit">Save</button></form>`;
}
function drawGradingProgress() {
  const s = S.ws, g = $('grading');
  if (!g) return;
  const doneN = s.pages.filter(p => p.status === 'graded').length;
  const k = s.status === 'queued' ? 0 : Math.max(s.progress || 0, doneN / Math.max(1, s.pages.length));
  const html = `<div class="sun"><span>${ic('up', 26, 2.6)}</span></div>
    <div><h2>${s.status === 'queued' ? (s.queue_position > 1 ? `Waiting in line · ${s.queue_position - 1} ahead` : 'Starting…') : esc(s.message || 'Marking…')}</h2><div class="mu" style="margin-top:4px">${s.status === 'queued' ? 'Worksheets are marked one at a time.' : 'You can leave this page; marking carries on.'}</div></div>
    <div class="bar"><i style="width:${Math.round(k * 100)}%"></i></div>
    <div class="thumbs">${s.pages.map((p, i) => `<div class="thumb ${p.status === 'graded' ? 'done' : (s.status === 'grading' && i === doneN ? 'now' : '')}" style="background-image:url('/api/pages/${p.id}/image.png?w=160')"></div>`).join('')}</div>`;
  if (!g.innerHTML) { g.innerHTML = html; return; }
  // update in place so the animation does not restart
  const h2 = g.querySelector('h2'), bar = g.querySelector('.bar i');
  const tmp = document.createElement('div'); tmp.innerHTML = html;
  if (h2 && h2.textContent !== tmp.querySelector('h2').textContent) h2.textContent = tmp.querySelector('h2').textContent;
  if (bar) bar.style.width = Math.round(k * 100) + '%';
  g.querySelectorAll('.thumb').forEach((t, i) => { const n = tmp.querySelectorAll('.thumb')[i]; if (n && t.className !== n.className) t.className = n.className; });
}
const curPage = () => (S.ws && S.ws.pages[S.pi]) || null;
function sheetOf(pageId) { return (S.ws.sheets || []).find(sh => sh.page_ids.includes(pageId)) || null; }
function drawTabs() {
  const el = $('tabs');
  if (!el) return;
  const pages = S.ws.pages, sheets = S.ws.sheets || [];
  const done = new Set();
  const parts = [];
  for (const sh of sheets) {
    const idx = sh.page_ids.map(id => pages.findIndex(p => p.id === id)).filter(i => i >= 0);
    idx.forEach(i => done.add(i));
    const on = idx.includes(S.pi);
    const pseg = idx.length > 1 ? `<span class="pseg">${idx.map(i => `<button class="${i === S.pi ? 'on' : ''}" data-act="page" data-i="${i}" aria-label="Page ${esc(pages[i].side || pages[i].page_no)}">${esc(pages[i].side || pages[i].page_no)}</button>`).join('')}</span>` : '';
    parts.push(`<div class="tgroup ${on ? 'on' : ''}" data-act="page" data-i="${on ? S.pi : idx[0]}" role="button" tabindex="0" title="${esc(sh.label)}: ${esc(gradeLong(sh))}, ${sh.mistakes} mistake${sh.mistakes === 1 ? '' : 's'}"><span class="tgrade ${gradeCls(sh)}">${esc(gradeShort(sh))}</span><span class="tglab">${esc(sh.label)}</span>${pseg}</div>`);
  }
  pages.forEach((p, i) => { if (!done.has(i)) parts.push(`<button class="tab ${i === S.pi ? 'on' : ''}" data-act="page" data-i="${i}">${esc(p.sheet_label || 'Page ' + p.page_no)}</button>`); });
  el.innerHTML = parts.join('');
}
function markPath(m, W, H) {
  if (m.kind === 'circle') {
    const cx = m.x * W, cy = m.y * H, rx = m.w * W / 2, ry = m.h * H / 2;
    return { d: `M${(cx - rx).toFixed(2)} ${cy.toFixed(2)} A${rx.toFixed(2)} ${ry.toFixed(2)} 0 1 1 ${(cx + rx).toFixed(2)} ${cy.toFixed(2)} A${rx.toFixed(2)} ${ry.toFixed(2)} 0 1 1 ${(cx - rx).toFixed(2)} ${cy.toFixed(2)}`, w: Math.max(Math.min(rx, ry) * 0.12, 2.2) };
  }
  const k = m.rot === 180 ? -1 : 1;
  const cx = m.x * W, cy = m.y * H, s = m.size * W, pt = ([a, b]) => `${(cx + k * a * s).toFixed(2)} ${(cy + k * b * s).toFixed(2)}`;
  if (m.kind === 'tick' || m.kind === 'page_tick') return { d: `M${pt([-0.42, 0.02])} L${pt([-0.12, 0.34])} L${pt([0.46, -0.40])}`, w: Math.max(s * (m.kind === 'page_tick' ? 0.045 : 0.11), 2.2) };
  if (m.kind === 'cross') return { d: `M${pt([-0.34, -0.34])} L${pt([0.34, 0.34])} M${pt([0.34, -0.34])} L${pt([-0.34, 0.34])}`, w: Math.max(s * 0.11, 2.2) };
  return { d: `M${pt([0, -0.40])} L${pt([0.42, 0.33])} L${pt([-0.42, 0.33])} Z`, w: Math.max(s * 0.10, 2.0) };
}
function drawSheet(newPage, animateQ = null) {
  const p = curPage(), el = $('sheet');
  if (!p || !el) return;
  const W = p.width_pt || p.width || 612, H = p.height_pt || p.height || 792;
  el.classList.toggle('flip', !!p.upside_down);  // shown the right way up; marks turn with it
  let img = el.querySelector('img');
  if (newPage || !img || img.dataset.pid !== String(p.id)) {
    el.innerHTML = `<img alt="Page ${p.page_no}" data-pid="${p.id}" width="${p.width || 1275}" height="${p.height || 1650}"><svg class="ov" id="ov"></svg><div id="hits"></div>`;
    img = el.querySelector('img');
    img.onload = () => img.classList.add('ld');
    img.src = `/api/pages/${p.id}/image.png`;
    if (img.complete) img.classList.add('ld');
  }
  const ov = $('ov');
  ov.setAttribute('viewBox', `0 0 ${W} ${H}`);
  ov.setAttribute('preserveAspectRatio', 'none');
  const marks = p.marks || [];
  const hl = [];
  const sel = p.questions.find(q => q.id === S.sel);
  if (sel) {
    for (const b of [sel.box, sel.number_box]) if (b && b.length === 4) hl.push(`<rect class="hl on" x="${b[1] / 1000 * W - 3}" y="${b[0] / 1000 * H - 3}" width="${(b[3] - b[1]) / 1000 * W + 6}" height="${(b[2] - b[0]) / 1000 * H + 6}" rx="6"/>`);
  }
  ov.innerHTML = hl.join('') + marks.map((m, i) => {
    const { d, w } = markPath(m, W, H);
    const anim = newPage || (animateQ != null && (m.question_id === animateQ || m.kind === 'page_tick' || m.kind === 'circle'));
    return `<path class="mk ${anim ? 'draw' : ''}" d="${d}" stroke-width="${w.toFixed(2)}" style="--i:${newPage ? i : 0}"/>`;
  }).join('');
  ov.querySelectorAll('.mk.draw').forEach(pth => { try { pth.style.setProperty('--len', Math.ceil(pth.getTotalLength() + 2)); } catch (e) { pth.classList.remove('draw'); } });
  $('hits').innerHTML = p.questions.map(q => {
    const b = q.number_box && q.number_box.length === 4 ? q.number_box : q.box;
    if (!b || b.length !== 4) return '';
    const x0 = Math.min(b[1], q.box && q.box.length === 4 ? q.box[1] : b[1]), x1 = Math.max(b[3], q.box && q.box.length === 4 ? q.box[3] : b[3]);
    const y0 = Math.min(b[0], q.box && q.box.length === 4 ? q.box[0] : b[0]), y1 = Math.max(b[2], q.box && q.box.length === 4 ? q.box[2] : b[2]);
    return `<span class="hit" data-act="qpick" data-q="${q.id}" title="Question ${esc(q.number)}" style="left:${x0 / 10}%;top:${y0 / 10}%;width:${(x1 - x0) / 10}%;height:${(y1 - y0) / 10}%"></span>`;
  }).join('');
}
function drawScore(justApproved) {
  const s = S.ws, el = $('scorecard');
  if (!el) return;
  const sm = s.summary || {};
  const text = sm.overall_comment || (sm.error ? 'The AI summary isn’t available right now. The marks are still correct.' : '');
  el.classList.toggle('open', !!S.sumOpen && !!text);
  el.innerHTML = `<div class="sctop"><div class="bigseal ${s.status === 'approved' ? 'done' : ''} ${justApproved ? 'stamped' : ''}" id="seal"><div><b>${fm(s.score)}</b><small>OF ${fm(s.max_score)}</small></div></div>
      <div style="min-width:0"><h2>${esc(sm.headline || (pct(s.score, s.max_score) >= 90 ? 'Strong work' : 'Marked'))}</h2>
        ${text ? `<button class="sumtoggle" data-act="summary" aria-expanded="${!!S.sumOpen}">${S.sumOpen ? 'Hide summary' : 'Booklet summary'}${ic('chev', 16)}</button>` : ''}</div></div>
    ${text ? `<div class="sumbody"><div><p>${esc(text)}</p></div></div>` : ''}
    ${(s.sheets || []).length ? `<div class="sgrades">${s.sheets.map(sh => `<div class="sg ${gradeCls(sh)}"><small>${esc(sh.label)}</small><b>${esc(gradeLong(sh))}</b><span>${sh.mistakes} mistake${sh.mistakes === 1 ? '' : 's'}${sh.grade_from_box ? '' : ' · grade box not found'}</span></div>`).join('')}</div>` : ''}`;
}
function drawQuestions() {
  const p = curPage(), el = $('qcard');
  if (!p || !el) return;
  const locked = S.ws.status === 'approved';
  const sh = sheetOf(p.id);
  el.innerHTML = `<div class="qh"><h2>${esc(p.sheet_label || 'Page ' + p.page_no)}</h2><small>${fm(p.score)} of ${fm(p.max_score)} on this page${sh ? ` · sheet ${esc(gradeLong(sh))}` : ''}${p.upside_down ? ' · upside down in the stack' : ''}${p.corrected ? ' · ' + esc(p.corrected) : ''}</small></div>
    ${p.questions.length ? p.questions.map(q => qrow(q, locked)).join('') : '<div class="empty" style="padding:20px">No questions were found on this page.</div>'}`;
}
function qrow(q, locked) {
  const wrong = q.mark < 1, unsure = q.needs_review && !q.reviewed_at;
  return `<div class="q ${q.id === S.sel ? 'sel' : ''} ${wrong && S.open.has(q.id) ? 'open' : ''}" data-q="${q.id}">
    <div class="qr" data-act="qtoggle"><span class="n">${esc(q.number)}</span>
      <span class="t"><span>${esc(q.question_text)}</span><span class="sa">${q.student_answer ? esc(q.student_answer) : '<i class="mu">blank</i>'}</span>${wrong ? `<span class="ca">→ ${esc(q.correct_answer)}</span>${ic('chev', 16).replace('class="ic"', 'class="ic chev"')}` : ''}${unsure ? '<span class="unsure">Check</span>' : ''}</span>
      <span class="marks ${locked ? 'locked' : ''}">${[1, 0.5, 0].map(v => `<button class="${q.mark === v ? 'on' + (v === 1 ? ' ok' : '') : ''}" data-act="mark" data-v="${v}" ${locked ? 'disabled' : ''} aria-label="${v === 1 ? 'Correct' : v ? 'Half' : 'Wrong'}" title="${v === 1 ? 'Correct (1)' : v ? 'Half (H)' : 'Wrong (0)'}">${ic(MARK_IC[v], 15, 2.6)}</button>`).join('')}</span></div>
    ${wrong ? `<div class="exp"><div><p>${esc(q.feedback || 'No explanation was given for this one.')}</p></div></div>` : ''}</div>`;
}
function selectQ(qid, { scroll = true, toggle = false } = {}) {
  const p = curPage();
  if (!p) return;
  const q = p.questions.find(x => x.id === qid);
  if (!q) return;
  if (toggle && q.mark < 1) { if (S.open.has(qid)) S.open.delete(qid); else S.open.add(qid); }
  S.sel = qid;
  document.querySelectorAll('#qcard .q').forEach(r => {
    const id = +r.dataset.q;
    r.classList.toggle('sel', id === qid);
    r.classList.toggle('open', S.open.has(id));
  });
  drawSheet(false);
  if (scroll) { const r = document.querySelector(`#qcard .q[data-q="${qid}"]`); if (r) r.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }
}
async function setMark(qid, v) {
  const s = S.ws;
  if (!s || s.status === 'approved') return;
  const q = s.pages.flatMap(p => p.questions).find(x => x.id === qid);
  if (!q || q.mark === v) return;
  const old = q.mark;
  q.mark = v; // optimistic
  if (v < 1) S.open.add(qid); else S.open.delete(qid);
  const row = document.querySelector(`#qcard .q[data-q="${qid}"]`);
  if (row) row.outerHTML = qrow({ ...q, reviewed_at: Date.now() }, false);
  try {
    const r = await post('/api/questions/' + qid, { mark: v });
    S.ws = r;
    S.sel = qid;
    drawTabs(); drawSheet(false, qid); drawScore(false); drawQuestions();
    $('wsacts').innerHTML = wsActions(r);
  } catch (e) {
    q.mark = old;
    drawQuestions();
    fail(e);
  }
}
async function approveWs(btn) {
  const s = S.ws;
  return withBusy(btn, async () => {
    const r = await post(`/api/submissions/${s.id}/approve`, { tutor_seconds: Math.round((Date.now() - (S.wsOpened || Date.now())) / 1000) });
    if (!S.ws || S.ws.id !== r.id) return;
    S.ws = r;
    $('wsacts').innerHTML = wsActions(r);
    refreshMeta();
    drawScore(true); // approve animation
    drawQuestions();
    snack(r.student_level ? `Approved. ${first(r.student_name)} is on to ${r.student_level} ${r.student_next}.` : 'Approved');
    await Promise.all([loadMeta(), loadStudents()]);
    drawSide('worksheets');
  })();
}
function refreshMeta() {
  const s = S.ws, el = $('metachips');
  if (!el) return;
  const tmp = document.createElement('div');
  tmp.innerHTML = wsHeader(s);
  el.innerHTML = tmp.querySelector('#metachips').innerHTML;
}

/* ============================================================ REVIEW */
async function pReview() {
  document.title = 'Review · Kumark';
  render(crumbs([['Review']]) + `<div class="phead"><div class="t"><div class="eyebrow">Check, then approve</div><h1>To review</h1></div></div><div id="rvbody"><div class="card empty">Loading…</div></div>`);
  let subs, unsure;
  try { [subs, unsure] = await Promise.all([api('/api/submissions'), api('/api/review')]); } catch (e) { fail(e); return; }
  if (location.hash !== '#/review') return;
  const todo = subs.submissions.filter(s => s.status === 'needs_review' || s.status === 'graded');
  const items = unsure.items || [];
  const groups = new Map();
  for (const w of todo) { const k = w.stack_id || 0; if (!groups.has(k)) groups.set(k, []); groups.get(k).push(w); }
  const kinfo = new Map(((S.ov && S.ov.stacks) || []).map(k => [k.id, k]));
  const missing = [...groups.keys()].filter(k => k && !kinfo.has(k));
  if (missing.length) { try { (await api('/api/stacks')).stacks.forEach(k => kinfo.set(k.id, k)); } catch (e) { /* names only */ } }
  if (location.hash !== '#/review') return;
  const blocks = [...groups.entries()].sort((a, b) => (b[0] || 0) - (a[0] || 0)).map(([k, ws]) => {
    const info = kinfo.get(k);
    const clean = ws.filter(w => w.status === 'graded' && !(w.tags || []).some(t => FLAG.has(t) || String(t).startsWith('missing:'))).length;
    return `<div class="card rvgroup"><div class="lh"><h2>${k ? esc(info ? stackName(info) : 'Stack') : 'One-student uploads'}</h2><span class="mu">${ws.length} to review</span>
      ${k ? `<span class="grow"></span>${clean ? `<button class="btn s sm" data-act="approveClean" data-id="${k}">${ic('check', 16, 2.6)}Approve all with no flags (${clean})</button>` : ''}<a class="link" href="#/stacks/${k}">Open stack</a>` : ''}</div>
      ${WHEAD}<div class="stagger">${ws.sort((a, b) => (a.stack_pos ?? a.id) - (b.stack_pos ?? b.id)).map(wrow).join('')}</div></div>`;
  });
  $('rvbody').innerHTML = (blocks.length ? blocks.join('') : `<div class="card"><div class="empty"><span class="seal">✓</span><b>All caught up</b>Every marked worksheet has been approved.</div></div>`)
    + (items.length ? `<div class="lh" style="padding:6px 4px 12px"><h2>Answers Kumark wasn’t sure about</h2><span class="mu">${items.length}</span></div>
      <div class="sgrid stagger" id="unsure">${items.map(unsureCard).join('')}</div>` : '');
  stagger($('rvbody'));
}
const FLAG = new Set(['corrected', 'part_set', 'missing', 'name_later', 'no_name', 'same_name', 'reordered', 'gap', 'name_unclear', 'merged']);
function cropHtml(item) {
  const b = item.box && item.box.length === 4 ? item.box : null;
  if (!b) return '';
  const W = item.width || 1275, H = item.height || 1650;
  const nb = item.number_box && item.number_box.length === 4 ? item.number_box : null;
  const pad = 30, x0 = Math.max(0, (nb ? Math.min(nb[1], b[1]) : b[1] - 200) - pad), x1 = Math.min(1000, b[3] + pad), y0 = Math.max(0, Math.min(b[0], nb ? nb[0] : b[0]) - pad), y1 = Math.min(1000, Math.max(b[2], nb ? nb[2] : b[2]) + pad);
  const rw = (x1 - x0) / 1000, rh = (y1 - y0) / 1000;
  return `<div class="crop ${item.upside_down ? 'flip' : ''}" style="position:relative;overflow:hidden;border-radius:12px;background:#fff;aspect-ratio:${(rw * W / (rh * H)).toFixed(3)}"><img src="/api/pages/${item.page_id}/image.png?w=1000" alt="" style="position:absolute;width:${100 / rw}%;left:${-x0 / 10 / rw}%;top:${-y0 / 10 / rh}%;max-width:none"></div>`;
}
function unsureCard(it) {
  return `<div class="card" style="padding:14px;display:flex;flex-direction:column;gap:12px" data-uq="${it.id}">
    ${cropHtml(it)}
    <div style="display:flex;align-items:center;gap:10px"><div style="min-width:0;flex:1"><b style="display:block">${esc(first(it.student_name))} · Q${esc(it.number)}</b><small class="mu">${esc(it.sheet_label || 'Page ' + it.page_no)} · answer ${esc(it.correct_answer)}</small></div>
      <span class="marks">${[1, 0.5, 0].map(v => `<button class="${it.mark === v ? 'on' + (v === 1 ? ' ok' : '') : ''}" data-act="umark" data-v="${v}" aria-label="${v === 1 ? 'Correct' : v ? 'Half' : 'Wrong'}">${ic(MARK_IC[v], 15, 2.6)}</button>`).join('')}</span></div>
    <a class="link" href="#/w/${it.submission_id}">Open worksheet</a></div>`;
}

/* ============================================================ STACKS */
async function pStacks() {
  document.title = 'Stacks · Kumark';
  render(crumbs([['Stacks']]) + `<div class="phead"><div class="t"><div class="eyebrow">Mixed stacks from several students, marked and sorted</div><h1>Stacks</h1></div>
    <div class="r"><button class="btn p" data-act="newStack">${ic('scan', 18)}Scan a stack</button></div></div>
    <div class="card" id="klist"><div class="empty">Loading…</div></div>`);
  const draw = async () => {
    let r;
    try { r = await api('/api/stacks'); } catch (e) { fail(e); return; }
    if (location.hash !== '#/stacks' || !$('klist')) return;
    $('klist').innerHTML = r.stacks.length ? KHEAD + `<div class="stagger">${r.stacks.map(krow).join('')}</div>`
      : `<div class="empty"><span class="seal">K</span><b>No stacks yet</b>Write each student’s name on the first sheet of their pile, scan the whole stack, and Kumark sorts it.<button class="btn p" data-act="newStack" style="margin-top:14px">${ic('scan', 18)}Scan a stack</button></div>`;
    stagger($('klist'));
    if (r.stacks.some(k => kbusy(k.status))) { clearTimer(); S.timer = setTimeout(() => { if (location.hash === '#/stacks') draw(); }, 2500); }
  };
  draw();
}

async function pStack(id, quiet = false) {
  if (!quiet) render(`<div class="phead"><div class="t"><div class="eyebrow">Stack</div><h1 class="sm">&nbsp;</h1></div></div><div class="card grading"><div class="sun"><span>${ic('stack', 26)}</span></div></div>`);
  let k;
  try { k = await api('/api/stacks/' + id); } catch (e) {
    if (e instanceof SignedOut) return;
    render(`<div class="card empty"><span class="seal">K</span><b>Stack not found</b><a class="link" href="#/stacks">Back to stacks</a></div>`);
    return;
  }
  if (location.hash !== '#/stacks/' + id) return;
  S.stack = k;
  drawStack();
  if (kbusy(k.status)) pollStack(id);
}
function pollStack(id) {
  clearTimer();
  S.timer = setTimeout(async () => {
    if (location.hash !== '#/stacks/' + id) return;
    let k;
    try { k = await api('/api/stacks/' + id); } catch (e) { fail(e); return; }
    if (location.hash !== '#/stacks/' + id) return;
    const was = S.stack.status;
    S.stack = k;
    if (kbusy(k.status)) { drawStackProgress(); pollStack(id); return; }
    drawStack();
    Promise.all([loadMeta(), loadStudents()]).then(() => drawSide('stacks'));
    if (kbusy(was)) snack(k.status === 'sort' ? 'Read. A few piles need you to say whose they are.' : k.status === 'blocked' ? 'The two scanner passes don’t match' : k.status === 'failed' ? 'Reading stopped' : `Sorted into ${k.counts.packages} package${k.counts.packages === 1 ? '' : 's'}`, k.status === 'failed' || k.status === 'blocked');
  }, 1500);
}
function stackHeader(k) {
  const c = k.counts || {};
  const mode = k.scanner_mode === 'both_sides' ? 'Both sides in one pass' : 'One side per pass';
  return crumbs([['Stacks', '#/stacks'], [stackName(k)]]) + `<div class="phead">
    <div class="t"><div class="eyebrow">${esc(new Date(k.created_at * 1000).toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' }))} · ${esc(mode)}</div><h1 class="sm">${esc(stackName(k))}</h1>
      <div class="meta">${kstateHtml(k.status)}${c.sheets ? `<span class="mc"><b>${c.sheets}</b> sheet${c.sheets === 1 ? '' : 's'}</span>` : `<span class="mc"><b>${k.page_count}</b> pages</span>`}${c.students ? `<span class="mc"><b>${c.students}</b> student${c.students === 1 ? '' : 's'}</span>` : ''}${c.packages ? `<span class="mc"><b>${c.approved}</b> of ${c.packages} packages approved</span>` : ''}${k.printed_at ? `<span class="mc">Printed ${esc(ago(k.printed_at))}</span>` : ''}</div></div>
    <div class="r" id="kacts">${stackActions(k)}</div></div>`;
}
function stackActions(k) {
  const more = `<button class="icb" data-act="kmenu" aria-label="More">${ic('more', 20)}</button>`;
  if (kbusy(k.status) || k.status === 'uploading') return more;
  const c = k.counts || {};
  const clean = c.clean ? `<button class="btn s" data-act="approveClean" data-id="${k.id}">${ic('check', 18, 2.6)}Approve all with no flags (${c.clean})</button>` : '';
  const print = `<button class="btn ${k.can_print ? 'p' : 's'}" data-act="printStack" ${k.can_print ? '' : `title="${esc(k.print_reason)}"`}>${ic('print', 18)}Print stack</button>`;
  return clean + print + more;
}
function drawStack() {
  const k = S.stack;
  document.title = `${stackName(k)} · Kumark`;
  if (kbusy(k.status)) { render(stackHeader(k) + `<div class="card grading" id="grading"></div>`); drawStackProgress(); return; }
  if (k.status === 'failed') {
    render(stackHeader(k) + `<div class="card failbox"><span class="seal">!</span><div><h2>Reading stopped</h2><p>${esc(k.error || 'Something went wrong.')}</p><button class="btn p" data-act="kretry">${ic('refresh', 18)}Try again</button> <a class="btn g" href="#/settings">Check settings</a></div></div>`);
    return;
  }
  if (k.status === 'uploading') {
    render(stackHeader(k) + `<div class="card failbox"><span class="seal">!</span><div><h2>This stack was never started</h2><p>${k.page_count ? `${k.page_count} pages were added but the stack wasn’t read.` : 'No pages were added.'}</p>${k.page_count ? `<button class="btn p" data-act="kretry">${ic('refresh', 18)}Read it now</button>` : ''} <button class="btn g" data-act="kdelete">Delete it</button></div></div>`);
    return;
  }
  const items = k.items || [];
  render(stackHeader(k)
    + (k.problem ? `<div class="banner">${ic('alert', 20)}<div class="grow"><b>The two scanner passes don’t match.</b> ${esc(k.problem.message)}</div><button class="btn p sm" data-act="rescan" data-part="${k.problem.part}">Scan part ${k.problem.part} again</button></div>` : '')
    + (items.filter(i => i.kind !== 'count').length ? `<div class="card sortout"><div class="lh"><h2>Sort out</h2><span class="mu">${items.filter(i => i.blocking && i.kind !== 'count').length ? 'Settle these before printing' : 'For your information'}</span></div>${items.filter(i => i.kind !== 'count').map(sortItem).join('')}</div>` : '')
    + (k.sheets.length ? `<div class="card"><div class="lh"><h2>The stack, as scanned</h2><span class="mu">Top sheet first. Click a sheet to change its pile.</span></div><div class="strip" id="strip">${stripHtml(k)}</div></div>` : '')
    + `<div class="card"><div class="lh"><h2>Packages</h2><span class="mu">In the order received</span></div>${k.packages.length ? PHEAD + `<div class="stagger">${k.packages.map(prow).join('')}</div>` : `<div class="empty">${k.problem ? 'Packages appear once both passes match.' : 'No packages yet. Say whose the piles are in the Sort out list.'}</div>`}</div>`);
}
function drawStackProgress() {
  const k = S.stack, g = $('grading');
  if (!g) return;
  const done = k.pages_read || 0, total = k.page_count || 1;
  const pct = Math.round(Math.max(k.progress || 0, done / total * 0.94) * 100);
  const head = k.status === 'sorting' ? 'Sorting the stack…' : k.queue_position > 1 ? `Waiting in line · ${k.queue_position - 1} ahead` : esc(k.message || 'Reading…');
  const html = `<div class="sun"><span>${ic('stack', 26)}</span></div>
    <div><h2>${head}</h2><div class="mu" style="margin-top:4px">Each page is marked as it’s read. You can leave this page; reading carries on.</div></div>
    <div class="bar"><i style="width:${pct}%"></i></div>
    <div class="thumbs">${(k.page_thumbs || []).map((p, i) => `<div class="thumb ${p.status === 'graded' ? 'done' : (i === done ? 'now' : '')}" style="background-image:url('/api/pages/${p.id}/image.png?w=160')"></div>`).join('')}</div>`;
  if (!g.innerHTML) { g.innerHTML = html; return; }
  const tmp = document.createElement('div'); tmp.innerHTML = html;
  const h2 = g.querySelector('h2'); if (h2.textContent !== tmp.querySelector('h2').textContent) h2.textContent = tmp.querySelector('h2').textContent;
  g.querySelector('.bar i').style.width = pct + '%';
  g.querySelectorAll('.thumb').forEach((t, i) => { const n = tmp.querySelectorAll('.thumb')[i]; if (n && t.className !== n.className) t.className = n.className; });
}
const PHEAD = `<div class="wr whead prow" aria-hidden="true"><span>Student</span><span>Sheets</span><span>Status</span><span>Grades</span></div>`;
function prow(p) {
  return `<div class="wr prow" data-href="#/w/${p.id}" role="link" tabindex="0"><span class="nm"><span class="av pc${p.color ?? ''}">${esc(ini(p.student_name))}</span><span>${esc(p.student_name)}</span></span>
    <span class="mu">${esc(sheetsOf(p))}${p.pending_review ? ` · <span class="flag">${p.pending_review} unsure</span>` : ''}<span class="tags">${tagsHtml(p.tags)}</span></span>${stateHtml(p.status)}${scoreHtml(p)}</div>`;
}
function sortItem(it) {
  const k = S.stack;
  if (it.kind === 'run') {
    const r = k.runs.find(x => x.id === it.run_id) || {};
    const span = r.start === r.end ? `Sheet ${r.start + 1}` : `Sheets ${r.start + 1}–${r.end + 1}`;
    const first = k.sheets.find(sh => sh.idx === r.start);
    const opts = (it.suggestions || []).map(sg => sg.new
      ? `<button class="btn s sm" data-act="assignNew" data-run="${it.run_id}" data-name="${esc(sg.new)}">${ic('plus', 15, 2.4)}Add “${esc(sg.new)}”</button>`
      : `<button class="btn s sm" data-act="assign" data-run="${it.run_id}" data-sid="${sg.id}">${esc(sg.name)}</button>`).join('');
    return `<div class="sitem" data-run="${it.run_id}">${first && first.up ? `<img class="sthumb ${first.tags.includes('upside_down') ? 'flip' : ''}" src="/api/pages/${first.up.id}/image.png?w=160" alt="">` : ''}
      <div class="grow"><b>${span}${first ? ` · ${esc(first.label)}` : ''}</b><p>${esc(it.message)}</p>
        <div class="opts">${opts}<button class="btn g sm" data-act="assignPick" data-run="${it.run_id}">${ic('person', 15)}Someone else…</button><button class="btn g sm" data-act="showRun" data-run="${it.run_id}">Show sheets</button></div></div></div>`;
  }
  return `<div class="sitem ${it.blocking ? '' : 'info'}"><span class="seal sm">${it.blocking ? '?' : 'i'}</span><div class="grow"><b>Sheet ${it.sheet + 1}</b><p>${esc(it.message)}</p>
    <div class="opts">${(it.choices || []).map(([v, l]) => `<button class="btn s sm" data-act="decide" data-kind="${it.kind}" data-sheet="${it.sheet}" data-choice="${v}">${esc(l)}</button>`).join('')}</div></div></div>`;
}
function stripHtml(k) {
  const out = [];
  let run = null;
  for (const sh of k.sheets) {
    const r = k.runs.find(x => x.start <= sh.idx && sh.idx <= x.end) || null;
    if (r !== run) {
      if (run !== undefined && out.length) out.push('</div></div>');
      run = r;
      const who = r ? (r.student_name ? esc(r.student_name) : r.state === 'unknown' || r.state === 'unsure' ? 'Whose is this?' : '') : 'Not part of a pile';
      const cls = r ? (r.student_name ? `pc${r.color}` : 'unk') : 'none';
      out.push(`<div class="pile ${cls}"><div class="ph"><span class="dot"></span><b>${who}</b>${r && r.written_name ? `<small>written “${esc(r.written_name)}”</small>` : ''}${r && r.state === 'confirmed' ? '<small>set by you</small>' : ''}</div><div class="psheets">`);
    }
    const up = sh.up || {};
    out.push(`<button class="sht ${sh.tags.includes('left_out') ? 'out' : ''}" data-act="sheetMenu" data-idx="${sh.idx}" title="Sheet ${sh.idx + 1}${sh.label ? ': ' + esc(sh.label) : ''}">
      <span class="im ${sh.tags.includes('upside_down') ? 'flip' : ''}" style="background-image:url('/api/pages/${up.id}/image.png?w=160')"></span>
      <span class="lb">${esc(sh.label || (sh.tags.includes('blank') ? 'Blank' : 'No number'))}</span>${sh.name ? `<span class="nmk">${esc(sh.name)}</span>` : ''}
      ${sh.tags.filter(t => t !== 'blank').length ? `<span class="tgs">${sh.tags.filter(t => t !== 'blank').map(t => `<i title="${esc(TAG_TIP[t] || TAG[t] || t)}">${esc(TAG[t] || t)}</i>`).join('')}</span>` : ''}</button>`);
  }
  if (out.length) out.push('</div></div>');
  return out.join('');
}
function sheetMenu(anchor, idx) {
  const k = S.stack, r = k.runs.find(x => x.start <= idx && idx <= x.end);
  const items = [];
  if (r && r.start < idx) items.push({ icon: 'split', label: 'Start a new pile at this sheet', fn: () => stackAct('split', { sheet: idx }, 'New pile started') });
  if (r && k.runs.indexOf(r) > 0) items.push({ icon: 'join', label: 'Join this pile to the one before', fn: () => stackAct('join', { run_id: r.id }, 'Piles joined') });
  if (r) items.push({ icon: 'person', label: r.student_name ? 'Give this pile to someone else…' : 'Say whose pile this is…', fn: () => pickStudent(r.id) });
  const sh = k.sheets.find(x => x.idx === idx);
  if (sh && sh.package_id) items.push({ icon: 'open', label: 'Open its package', fn: () => { location.hash = '#/w/' + sh.package_id; } });
  if (!items.length) items.push({ icon: 'alert', label: 'This sheet isn’t a worksheet', fn: () => {} });
  openMenu(anchor, items);
}
async function stackAct(path, body, msg) {
  const k = S.stack;
  try {
    const r = await post(`/api/stacks/${k.id}/${path}`, body);
    if (!S.stack || S.stack.id !== r.id) return r;
    S.stack = r;
    drawStack();
    loadMeta().then(() => drawSide('stacks'));
    if (msg) snack(msg);
    return r;
  } catch (e) { fail(e); return null; }
}
function pickStudent(runId) {
  const st = { q: '' };
  const d = openDialog(`<h2 id="dlgTitle">Whose pile is this?</h2><div class="sub">Pick the student, or add a new one. Kumark re-sorts the stack straight away.</div>
    <div class="search-pill" style="width:100%;cursor:text">${ic('search', 18)}<input id="pkq" placeholder="Find or add a student" autocomplete="off" style="border:0;background:none;outline:none;flex:1;height:100%;min-width:0" aria-label="Student"></div>
    <div class="slist" id="pklist"></div>`, { wide: true });
  const list = () => {
    const q = st.q.toLowerCase();
    const items = S.students.filter(s => !q || s.name.toLowerCase().includes(q));
    let html = items.map(s => `<button class="sopt" data-sid="${s.id}"><span class="av">${esc(ini(s.name))}</span><div><b>${esc(s.name)}</b><small>${s.level ? 'Next ' + esc(nextOf(s)) : 'New student'} · writes “${esc(s.write_name || s.name)}”</small></div></button>`).join('');
    if (st.q.trim() && !S.students.some(s => s.name.toLowerCase() === q)) html += `<button class="sopt" data-new="1"><span class="av" style="background:var(--brand);color:#fff">${ic('plus', 16, 2.6)}</span><div><b>Add “${esc(st.q.trim())}”</b><small>New student</small></div></button>`;
    $('pklist').innerHTML = html || '<div class="mu" style="padding:12px">Type a name to add a student.</div>';
  };
  $('pkq').addEventListener('input', e => { st.q = e.target.value; list(); });
  $('pklist').addEventListener('click', async e => {
    const b = e.target.closest('.sopt');
    if (!b || b.classList.contains('busy')) return;
    b.classList.add('busy');
    const body = b.dataset.new ? { run_id: runId, new_name: st.q.trim() } : { run_id: runId, student_id: +b.dataset.sid };
    const r = await stackAct('assign', body, 'Pile filed');
    if (r) { closeDialog(); if (b.dataset.new) loadStudents().then(() => drawSide('stacks')); } else b.classList.remove('busy');
  });
  list();
}
function stackMenu(anchor) {
  const k = S.stack;
  const items = [];
  if (k.counts && k.counts.approved && k.counts.approved < k.counts.packages) items.push({ icon: 'print', label: 'Print the finished students', fn: () => printDialog({ finished: true }) });
  if (k.status === 'printed' || k.status === 'ready') items.push({ icon: 'print', label: 'Print the stack again', fn: () => printDialog({}) });
  items.push({ icon: 'settings', label: 'Scanner and printer settings', fn: () => { location.hash = '#/settings'; } });
  items.push('-');
  items.push({ icon: 'trash', label: 'Delete stack', danger: true, fn: () => confirmDialog('Delete this stack?', 'Its scans, packages, marks and corrections are removed. This can’t be undone.', 'Delete', async () => { await post(`/api/stacks/${k.id}/delete`); await loadMeta(); location.hash = '#/stacks'; snack('Deleted'); }) });
  openMenu(anchor, items);
}

/* ---- scanning a stack ---- */
function newStack({ file = null, stackId = null, part = null } = {}) {
  if (!S.me) return;
  const mode = (S.settings && S.settings.scanner_mode) || 'one_side';
  const two = mode === 'one_side';
  const st = { id: stackId, parts: part ? [part] : [1], files: {}, combined: {}, busy: 0, fixed: !!part };
  const demo = S.settings && S.settings.ai_provider === 'demo';
  const d = openDialog(`<h2 id="dlgTitle">${part ? `Scan part ${part} again` : 'Scan a stack'}</h2>
    <div class="sub">${part ? 'Scan both passes of this part again, then read the stack.' : `Scanner: ${two ? 'one side per pass' : 'both sides in one pass'}. <a class="link" href="#/settings" data-act="close">Change</a>`}</div>
    ${part ? '' : `<ol class="steps"><li><b>Write each name.</b> On the first sheet of each student’s pile, write their first name and last initial across the top, such as “Maya P.”</li>
      <li><b>Keep piles together</b> and take out the staples.</li>
      <li><b>Scan</b> ${two ? 'the stack, then turn it over side to side like a book page and scan it again.' : 'the whole stack with both sides on.'} Turn off the scanner’s skip-blank-pages option. Up to 50 sheets at a time; scan bigger stacks in parts.</li></ol>`}
    <div id="parts"></div>
    <div class="acts">${part ? '' : `<button class="btn g" data-act="addPart">${ic('plus', 16, 2.4)}Add another part</button>`}${demo && !part ? `<button class="btn g" data-act="demoStack">Use a sample stack</button>` : ''}<span class="grow"></span><button class="btn g" data-act="cancelStack">Cancel</button><button class="btn p" id="kstart" disabled>Read the stack</button></div>`, { wide: true, onClose: () => {
    if (S.newStack !== st) return;
    S.newStack = null;
    if (st.id && !st.fixed) post(`/api/stacks/${st.id}/delete`).catch(() => {});  // closed before reading: nothing to keep
  } });
  S.newStack = st;
  const slots = p => two ? (st.combined[p] ? [[0, 'Both passes in one file', 'The first pass followed by the second']] : [[1, 'First pass', 'The stack as it is'], [2, 'Second pass', 'The stack turned over']]) : [[0, 'Scan', 'Both sides of every sheet']];
  const draw = () => {
    $('parts').innerHTML = st.parts.map(p => `<div class="kpart"><div class="kph"><b>${st.parts.length > 1 || st.fixed ? `Part ${p}` : 'Scans'}</b>${two ? `<label class="mini"><input type="checkbox" data-comb="${p}" ${st.combined[p] ? 'checked' : ''}> Both passes in one file</label>` : ''}${st.parts.length > 1 && !st.fixed ? `<button class="icb sm" data-act="rmPart" data-part="${p}" aria-label="Remove part ${p}">${ic('close', 16)}</button>` : ''}</div>
      <div class="dzs">${slots(p).map(([pass, label, sub]) => { const f = st.files[`${p}:${pass}`]; return `<div class="dz kdz ${f ? 'has' : ''} ${f && f.up ? 'busyz' : ''}" data-part="${p}" data-pass="${pass}" role="button" tabindex="0">
        <div class="sun"><span>${f && !f.up ? ic('check', 16, 2.8) : ic('up', 16, 2.8)}</span></div><b>${esc(label)}</b><small>${f ? (f.up ? `Uploading… ${f.pct || 0}%` : `${esc(f.name)} · ${f.pages} pages`) : esc(sub) + ' · PDF'}</small></div>`; }).join('')}</div></div>`).join('');
    const ready = st.id && !st.busy && st.parts.every(p => slots(p).every(([pass]) => st.files[`${p}:${pass}`] && !st.files[`${p}:${pass}`].up));
    $('kstart').disabled = !ready;
    d.querySelectorAll('.kdz').forEach(dz => {
      const pick = () => { const i = document.createElement('input'); i.type = 'file'; i.accept = 'application/pdf,.pdf'; i.onchange = () => i.files[0] && send(+dz.dataset.part, +dz.dataset.pass, i.files[0]); i.click(); };
      dz.onclick = pick;
      dz.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } };
      dz.ondragover = e => { e.preventDefault(); e.stopPropagation(); dz.classList.add('over'); };
      dz.ondragleave = () => dz.classList.remove('over');
      dz.ondrop = e => { e.preventDefault(); e.stopPropagation(); dz.classList.remove('over'); const f = e.dataTransfer.files[0]; if (f) send(+dz.dataset.part, +dz.dataset.pass, f); };
    });
    d.querySelectorAll('[data-comb]').forEach(c => c.onchange = () => { const p = +c.dataset.comb; st.combined[p] = c.checked; [0, 1, 2].forEach(x => delete st.files[`${p}:${x}`]); draw(); });
  };
  const send = async (p, pass, file) => {
    if (!/\.pdf$/i.test(file.name) && file.type !== 'application/pdf') return snack('That file isn’t a PDF. Save the scan as a PDF.', true);
    if (file.size > 80 * 1024 * 1024) return snack('That PDF is over 80 MB. Scan at a lower resolution or in smaller parts.', true);
    if (!file.size) return snack('That file is empty.', true);
    try { if (!st.id) st.id = (await post('/api/stacks', {})).id; } catch (e) { fail(e); return; }
    const key = `${p}:${pass}`;
    st.files[key] = { name: file.name, up: true, pct: 0 };
    st.busy++;
    draw();
    const xhr = new XMLHttpRequest();
    S.upl = { xhr, active: true };
    xhr.open('POST', `/api/stacks/${st.id}/files?part=${p}&pass=${pass}&filename=${encodeURIComponent(file.name)}`);
    xhr.setRequestHeader('Content-Type', 'application/pdf');
    xhr.upload.onprogress = e => { if (e.lengthComputable && st.files[key]) { st.files[key].pct = Math.round(e.loaded / e.total * 100); const z = d.querySelector(`.kdz[data-part="${p}"][data-pass="${pass}"] small`); if (z) z.textContent = st.files[key].pct < 100 ? `Uploading… ${st.files[key].pct}%` : 'Reading the PDF…'; } };
    xhr.onload = () => {
      st.busy--;
      S.upl = st.busy ? S.upl : null;
      let r = {};
      try { r = JSON.parse(xhr.responseText); } catch (e) { /* not JSON */ }
      if (xhr.status === 401) { signedOut(); return; }
      if (xhr.status !== 200) { delete st.files[key]; snack(r.error || 'The upload failed. Try again.', true); }
      else { const f = (r.files || []).find(x => x.part === p && x.pass === pass); st.files[key] = { name: file.name, pages: f ? f.pages : '?' }; }
      if (S.newStack === st) draw();
    };
    xhr.onerror = () => { st.busy--; S.upl = null; delete st.files[key]; snack('Kumark isn’t running. Start it with run.bat.', true); if (S.newStack === st) draw(); };
    xhr.send(file);
  };
  st.addPart = () => { st.parts.push(Math.max(...st.parts) + 1); draw(); };
  st.rmPart = async p => {
    if (st.id) { try { await post(`/api/stacks/${st.id}/parts/${p}/remove`); } catch (e) { fail(e); return; } }
    st.parts = st.parts.filter(x => x !== p);
    Object.keys(st.files).filter(x => x.startsWith(p + ':')).forEach(x => delete st.files[x]);
    draw();
  };
  st.cancel = () => { if (!st.busy) closeDialog(); };
  $('kstart').onclick = withBusy($('kstart'), async () => {
    const r = await post(`/api/stacks/${st.id}/start`);
    S.newStack = null;
    closeDialog();
    loadMeta().then(() => drawSide('stacks'));
    if (location.hash === '#/stacks/' + r.id) pStack(r.id, true); else location.hash = '#/stacks/' + r.id;
    snack('Reading the stack');
  });
  draw();
  if (file) send(st.parts[0], two ? 1 : 0, file);
}

/* ---- printing ---- */
function printDialog({ packageId = null, finished = false } = {}) {
  const k = S.stack, g = (k && k.print_guide) || {};
  const set = S.settings || {};
  const st = { top: set.load_top || 'first', face: set.load_face || 'down' };
  const pkg = packageId && S.ws ? S.ws : null;
  const simplex = set.print_mode === 'simplex';
  const firstLabel = pkg ? `${first(pkg.student_name)}’s first sheet` : `${esc(g.first_student ? first(g.first_student) + '’s' : 'The')} first sheet${g.first_sheet ? ` (${esc(g.first_sheet.replace(/ [ab]$/, ''))})` : ''}`;
  const lastLabel = pkg ? `${first(pkg.student_name)}’s last sheet` : `${esc(g.last_student ? first(g.last_student) + '’s' : 'The')} last sheet${g.last_sheet ? ` (${esc(g.last_sheet.replace(/ [ab]$/, ''))})` : ''}`;
  const d = openDialog(`<h2 id="dlgTitle">${pkg ? `Print ${esc(first(pkg.student_name))}’s package` : finished ? 'Print the finished students' : 'Print the stack'}</h2>
    <div class="sub">${pkg ? `Put just this package’s ${pkg.sheet_count || ''} sheet${pkg.sheet_count === 1 ? '' : 's'} in the printer, in the order they were scanned.` : 'Put the stack back in the printer tray without changing its order. Then say how it sits.'}</div>
    ${set.setup_done ? '' : `<div class="banner">${ic('alert', 20)}<div class="grow"><b>Printer setup hasn’t been run.</b> Run it once so the marks land exactly on the questions.</div><a class="btn s sm" href="#/settings" data-act="close">Run setup</a></div>`}
    <div class="field"><span>Which sheet is on top?</span><div class="seg3" data-k="top"><button type="button" data-v="first" class="${st.top === 'first' ? 'on' : ''}">${firstLabel}</button><button type="button" data-v="last" class="${st.top === 'last' ? 'on' : ''}">${lastLabel}</button></div></div>
    <div class="field"><span>The side that was facing up when you scanned it (the side with the name) is now</span><div class="seg3" data-k="face"><button type="button" data-v="down" class="${st.face === 'down' ? 'on' : ''}">Facing down</button><button type="button" data-v="up" class="${st.face === 'up' ? 'on' : ''}">Facing up</button></div></div>
    <ul class="checks"><li>${simplex ? 'Print one side at a time: the first file, then turn the stack over side to side and print the second.' : 'In the print window, choose <b>2-sided</b> with <b>long-edge</b> binding.'}</li><li>Turn off <b>Skip Blank Page</b> in the printer settings.</li><li>Print at <b>actual size</b> (100%, not “fit to page”).</li><li>Keep the top of the pages toward the back of the tray, as in setup.</li></ul>
    <div id="pfiles"></div>
    <div class="acts"><button class="btn g" data-act="close">Close</button><button class="btn p" id="pmake">${ic('print', 18)}Make the print file${simplex ? 's' : ''}</button></div>`, { wide: true });
  d.querySelectorAll('.seg3').forEach(sg => sg.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    st[sg.dataset.k] = b.dataset.v;
    sg.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b));
    $('pfiles').innerHTML = '';
  }));
  $('pmake').onclick = withBusy($('pmake'), async () => {
    const stackId = pkg ? pkg.stack_id : k.id;
    const r = await post(`/api/stacks/${stackId}/print`, { top: st.top, face: st.face, package_id: pkg ? pkg.id : null, finished_only: finished });
    S.settings.load_top = st.top; S.settings.load_face = st.face;
    const name = { both: 'Open the print file', first: 'Open the first side', second: 'Open the second side' };
    $('pfiles').innerHTML = `<div class="pready">${ic('check', 18, 2.6)}<div class="grow"><b>Ready: ${r.sheets} sheet${r.sheets === 1 ? '' : 's'}, ${r.files.length === 1 ? 'one double-sided file' : 'two files'}.</b>
      ${r.pull_out.length ? `<p>First take out ${r.pull_out.map(x => `${esc(first(x.name))}’s sheets (${x.first === x.last ? 'sheet ' + x.first : `sheets ${x.first}–${x.last}`} from the top)`).join(' and ')}. They aren’t approved yet.</p>` : ''}
      <div class="opts">${r.files.map((f, i) => `<a class="btn ${i ? 's' : 'p'} sm" href="${f.url}" target="_blank" rel="noopener">${ic('open', 16)}${name[f.part]}</a>`).join('')}${!pkg && !finished ? `<button class="btn s sm" data-act="markPrinted">${ic('check', 16, 2.6)}Mark as printed</button>` : ''}</div></div></div>`;
  });
}

/* ============================================================ STUDENTS */
async function pStudents() {
  document.title = 'Students · Kumark';
  await loadStudents();
  if (location.hash !== '#/students') return;
  drawSide('students');
  render(crumbs([['Students']]) + `<div class="phead"><div class="t"><div class="eyebrow">${S.students.length} student${S.students.length === 1 ? '' : 's'}</div><h1>Students</h1></div>
    <div class="r"><button class="btn p" data-act="addStudent">${ic('plus', 18, 2.6)}Add student</button></div></div>
    <div class="sgrid stagger">${S.students.map(s => `<div class="card scard" data-href="#/students/${s.id}" role="link" tabindex="0">
      <div class="top"><span class="av">${esc(ini(s.name))}</span><div><b>${esc(s.name)}</b><small>${s.worksheets} worksheet${s.worksheets === 1 ? '' : 's'}${s.last_at ? ' · ' + esc(ago(s.last_at)) : ''}</small></div></div>
      <div class="row"><div><small class="mu">Next sheet · ${esc(s.workload_label)}</small><div style="margin-top:4px">${s.level ? `<span class="lvl">${esc(s.level)}</span> <b style="font-size:20px">${s.next_sheet}</b>` : '<span class="mu">Set by first worksheet</span>'}</div></div>
        <div style="text-align:right"><small class="mu">Average</small><b>${s.avg_score == null ? '–' : Math.round(s.avg_score)}<sub>${s.avg_score == null ? '' : '%'}</sub></b></div></div></div>`).join('')}
      <button class="card scard addcard" data-act="addStudent"><span class="plus">${ic('plus', 22, 2.6)}</span>Add student</button></div>`);
}
async function pStudent(id) {
  let s;
  try { s = await api('/api/students/' + id); } catch (e) { fail(e); render(`<div class="empty"><span class="seal">K</span><b>Student not found</b><a class="link" href="#/students">Back to students</a></div>`); return; }
  if (location.hash !== '#/students/' + id) return;
  document.title = `${s.name} · Kumark`;
  S.student = s;
  const st = s.stats || {};
  render(crumbs([['Students', '#/students'], [s.name]]) + `<div class="phead"><a class="back" href="#/students" aria-label="Back">${ic('back', 20)}</a><div class="t"><div class="eyebrow">Student</div><h1 class="sm">${esc(s.name)}</h1>
      <div class="meta">${s.level ? `<span class="mc">Level <b>${esc(s.level)}</b></span>` : '<span class="mc">Level set by the first worksheet</span>'}<span class="mc">Workload <b>${esc(s.workload_label)}</b></span><span class="mc">Name to write <b>${esc(s.write_name)}</b></span>${s.grade ? `<span class="mc">${esc(s.grade)}</span>` : ''}</div></div>
    <div class="r"><button class="btn s" data-act="editStudent">${ic('edit', 18)}Edit</button><button class="btn p" data-act="newFor" data-id="${s.id}">${ic('plus', 18, 2.6)}One-student upload</button></div></div>
    ${(s.clashes || []).length ? `<div class="banner">${ic('alert', 20)}<div class="grow"><b>“${esc(s.write_name)}” could also be ${esc(s.clashes.join(' or '))}.</b> Give one of them a longer name to write, such as “${esc(s.name.split(' ')[0])} ${esc((s.name.split(' ').slice(-1)[0] || '').slice(0, 2))}.”, so stacks sort without asking.</div><button class="btn s sm" data-act="editStudent">Edit</button></div>` : ''}
    <div class="prof stagger">
      <div class="card tile red"><small>Next sheet</small><b>${s.level ? esc(s.level) + ' ' + s.next_sheet : '–'}</b>${(s.next_packages || []).length ? `<span class="tsub">Next packages ${esc(s.next_packages.join(', then '))}</span>` : ''}</div>
      <div class="card tile"><small>Worksheets</small><b>${st.worksheets || 0}</b></div>
      <div class="card tile"><small>Average score</small><b>${st.avg == null ? '–' : Math.round(st.avg)}<sub>${st.avg == null ? '' : '%'}</sub></b></div>
      <div class="card tile"><small>Minutes per sheet</small><b>${st.min_per_sheet == null ? '–' : num1(st.min_per_sheet)}<sub>${st.min_per_sheet == null ? '' : 'min'}</sub></b></div>
    </div>
    <div class="row2" style="margin-top:0">
      <div class="card"><div class="lh"><h2>Packages and worksheets</h2></div>${s.submissions.length ? WHEAD + s.submissions.map(x => wrow({ ...x, student_name: s.name })).join('') : '<div class="empty">Nothing yet. Packages appear here once a stack with this student’s sheets is read.</div>'}</div>
      <div class="panel"><div class="card chart"><h2 style="margin-bottom:10px">Score trend</h2>${trendChart(s.trend)}</div>
        <div class="card"><div class="lh"><h2>Skills</h2></div>${(s.skills || []).length ? s.skills.slice(0, 6).map(k => `<div class="skill"><span>${esc(k.skill)}</span><span class="track"><i style="width:${k.pct || 0}%"></i></span><b>${k.pct == null ? '–' : Math.round(k.pct) + '%'}</b></div>`).join('') : '<div class="empty" style="padding:18px">Skills appear after the first worksheet.</div>'}</div></div>
    </div>`);
}
function trendChart(tr) {
  const v = (tr || []).filter(x => x.pct != null);
  if (v.length < 2) return '<div class="mu" style="padding:18px 0">The trend appears after two worksheets.</div>';
  const W = 320, H = 130, lo = Math.max(0, Math.min(...v.map(x => x.pct)) - 10), hi = 100, st = (W - 20) / (v.length - 1);
  const pts = v.map((x, i) => [10 + i * st, 10 + (hi - x.pct) / (hi - lo) * (H - 30)]);
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('');
  return `<svg viewBox="0 0 ${W} ${H}" aria-label="Score trend"><path d="${d} L${pts.at(-1)[0]} ${H - 20} L10 ${H - 20}Z" fill="var(--brand-t)"/><path d="${d}" fill="none" stroke="var(--brand)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    ${pts.map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="3.5" fill="#fff" stroke="var(--brand)" stroke-width="2"/>`).join('')}
    <text class="ax" x="10" y="${H - 4}">${esc(v[0].label)}</text><text class="ax" x="${W - 10}" y="${H - 4}" text-anchor="end">${esc(v.at(-1).label)}</text></svg>`;
}

/* ============================================================ INSIGHTS */
async function pInsights() {
  document.title = 'Insights · Kumark';
  await loadMeta();
  if (location.hash !== '#/insights') return;
  const o = S.ov || {};
  const acc = o.agreement, saved = o.time_saved_pct;
  const goal = (label, val, unit, target, sub) => `<div class="card goal ${val != null && val >= target ? 'met' : ''}"><small>${label}</small><b>${val == null ? '–' : num1(val)}<sub>${val == null ? '' : unit}</sub></b>
    <div class="track"><i style="width:${val == null ? 0 : Math.max(0, Math.min(100, val))}%"></i><u style="left:${target}%"></u></div><div class="gl"><span>${sub}</span><span>Goal ${target}${unit}</span></div></div>`;
  const weeks = o.weeks || [], maxW = Math.max(1, ...weeks.map(w => w.count));
  const dist = o.distribution || [], maxD = Math.max(1, ...dist.map(d => d.count));
  render(crumbs([['Insights']]) + `<div class="phead"><div class="t"><div class="eyebrow">How Kumark is doing</div><h1>Insights</h1></div><div class="r"><button class="btn s" data-act="export">${ic('download', 18)}Export</button></div></div>
    <div class="goals stagger">
      ${goal('AI grading accuracy', acc, '%', 95, o.questions_checked ? `${o.questions_checked} questions checked` : 'After your first approval')}
      ${goal('Marking time saved', saved, '%', 50, o.minutes_saved != null ? `${Math.round(o.minutes_saved)} min saved` : 'After your first approval')}
      <div class="card goal"><small>Worksheets marked</small><b>${o.worksheets || 0}</b><div class="gl" style="margin-top:0"><span>${o.worksheets_week || 0} this week · ${o.pages || 0} pages</span><span>${o.students || 0} students</span></div></div>
    </div>
    <div class="ig stagger">
      <div class="card chart"><h2>Worksheets per week</h2><div class="bars">${weeks.map((w, i) => `<div><em>${w.count || ''}</em><i class="${w.count ? '' : 'z'}" style="height:${w.count / maxW * 100}%;--i:${i}"></i><span>${new Date((w.start + 7 * 86400) * 1000).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}</span></div>`).join('')}</div></div>
      <div class="card chart"><h2>Scores</h2><div class="bars">${dist.map((d, i) => `<div><em>${d.count || ''}</em><i class="${d.count ? '' : 'z'}" style="height:${d.count / maxD * 100}%;--i:${i}"></i><span>${esc(d.label)}%</span></div>`).join('')}</div></div>
      <div class="card"><div class="lh"><h2>Skills losing the most marks</h2></div>${(o.skills || []).length ? o.skills.map(k => `<div class="skill"><span>${esc(k.skill)}</span><span class="track"><i style="width:${Math.min(100, 100 * k.lost / Math.max(...o.skills.map(x => x.lost)))}%;background:var(--red)"></i></span><b>${fm(k.lost)}</b></div>`).join('') : '<div class="empty" style="padding:18px">Nothing yet.</div>'}</div>
      <div class="card"><div class="lh"><h2>Students to watch</h2></div>${(o.attention || []).length ? o.attention.map(a => `<a class="skill" href="#/students/${a.id}" style="grid-template-columns:minmax(0,1fr) auto"><span>${esc(a.name)} ${a.level ? `<span class="lvl" style="margin-left:6px">${esc(a.level)}</span>` : ''}</span><b style="color:var(--red)">${Math.round(a.avg)}%</b></a>`).join('') : '<div class="empty" style="padding:18px">Everyone’s recent average is above 75%.</div>'}</div>
    </div>`);
}

/* ============================================================ SETTINGS */
async function pSettings() {
  document.title = 'Settings · Kumark';
  let s;
  try { s = await api('/api/settings'); } catch (e) { fail(e); return; }
  if (location.hash !== '#/settings') return;
  S.settings = s;
  const sw = (k, on) => `<button class="switch ${on ? 'on' : ''}" data-act="toggle" data-k="${k}" role="switch" aria-checked="${on}" aria-label="${k}"></button>`;
  render(crumbs([['Settings']]) + `<div class="phead"><div class="t"><div class="eyebrow">Kumark ${esc(s.version)}</div><h1>Settings</h1></div></div>
    <div class="set stagger">
      <div class="sgroup"><h2>Your account</h2><div class="card">
        <div class="srow"><div class="l"><b>Name</b><small>Shown when you approve a worksheet</small></div><input class="inp" id="accName" value="${esc(S.me.name)}" maxlength="60"></div>
        <div class="srow"><div class="l"><b>Email</b><small>Used to sign in</small></div><span class="mu">${esc(S.me.email)}</span></div>
        <div class="srow"><div class="l"><b>Password</b><small>Changing it signs out other browsers</small></div><button class="btn s sm" data-act="pwchange">Change password</button></div>
        <div class="srow"><div class="l"><b>Sign out</b><small>You stay signed in for 30 days otherwise</small></div><button class="btn danger sm" data-act="signout">${ic('out', 16)}Sign out</button></div>
      </div></div>
      <div class="sgroup"><h2>Appearance</h2><div class="card">
        <div class="srow"><div class="l"><b>Look</b><small>Office is the default. Both looks work the same way. Saved on this computer.</small></div>
          <div class="looks">${Object.entries(THEMES).map(([k, l]) => `<button class="look ${getTheme() === k ? 'on' : ''}" data-act="theme" data-t="${k}" aria-pressed="${getTheme() === k}"><span class="lk lk-${k}"><i></i><i></i><i></i></span>${l}</button>`).join('')}</div></div>
      </div></div>
      <div class="sgroup"><h2>Scanner and printer</h2><div class="card">
        <div class="srow"><div class="l"><b>Scanner</b><small>One side per pass: scan the stack, turn it over side to side, and scan it again. Both sides: the scanner reads both in one go.</small></div><select class="inp" data-k="scanner_mode" style="max-width:280px"><option value="one_side" ${s.scanner_mode === 'one_side' ? 'selected' : ''}>One side per pass</option><option value="both_sides" ${s.scanner_mode === 'both_sides' ? 'selected' : ''}>Both sides in one pass</option></select></div>
        <div class="srow"><div class="l"><b>Printing</b><small>Corrections print on both sides of each sheet</small></div><select class="inp" data-k="print_mode" style="max-width:280px"><option value="duplex" ${s.print_mode === 'duplex' ? 'selected' : ''}>Double-sided, automatic</option><option value="simplex" ${s.print_mode === 'simplex' ? 'selected' : ''}>One side at a time</option></select></div>
        <div class="srow"><div class="l"><b>Printer setup</b><small>${s.setup_done ? '<span class="ok-t">Done.</span> Marks line up with this scanner and printer. Run it again if either changes.' : 'Not run yet. One short test so the marks land exactly on the questions.'}</small></div><div class="keyrow"><button class="btn ${s.setup_done ? 's' : 'p'} sm" data-act="runSetup">${s.setup_done ? 'Run again' : 'Run setup'}</button>${s.setup_done ? '<button class="btn g sm" data-act="resetSetup">Reset</button>' : ''}</div></div>
      </div></div>
      <div class="sgroup"><h2>Corrections</h2><div class="card">
        <div class="srow"><div class="l"><b>Mark correct questions</b><small>Print a tick over correct question numbers too. A page with every question right always gets one large tick instead.</small></div>${sw('overlay_correct', s.overlay_correct)}</div>
        <div class="srow"><div class="l"><b>Ask me to check answers below</b><small>Answers the AI is less sure about are flagged for you</small></div><select class="inp" data-k="review_threshold" style="max-width:150px">${[0.6, 0.7, 0.8, 0.9].map(v => `<option value="${v}" ${Math.abs(s.review_threshold - v) < 0.001 ? 'selected' : ''}>${Math.round(v * 100)}% sure</option>`).join('')}</select></div>
        <div class="srow stack"><div class="l"><b>Centre marking rules</b><small>Extra instructions for the AI, for example “Accept answers without units on level B”</small></div><textarea class="inp" data-k="extra_instructions" maxlength="2000">${esc(s.extra_instructions)}</textarea></div>
      </div></div>
      <div class="sgroup"><h2>Gemini AI</h2><div class="card">
        <div class="srow"><div class="l"><b>API key</b><small>${s.gemini_key_set ? `Saved (${esc(s.gemini_key_hint)}). Stored only in the .env file on this computer.` : 'Free from aistudio.google.com/apikey. Created by someone 18 or older.'}</small></div>
          <div class="keyrow"><input class="inp" id="key" type="password" placeholder="${s.gemini_key_set ? 'Replace key' : 'Paste your key'}" autocomplete="off"><button class="btn s sm" data-act="savekey">Save</button></div></div>
        <div class="srow"><div class="l"><b>Model</b><small id="modelhint">Kumark switches automatically if a model isn’t available</small></div><select class="inp" id="model" data-k="gemini_model" style="max-width:240px"><option>${esc(s.gemini_model)}</option></select></div>
        <div class="srow"><div class="l"><b>Test the connection</b><small id="testres">Checks the key and the model</small></div><button class="btn s sm" data-act="test">Test</button></div>
        <div class="srow"><div class="l"><b>Demo mode</b><small>Grade Kumark’s sample worksheets without a key</small></div>${sw('demo', s.ai_provider === 'demo')}</div>
      </div></div>
      <div class="sgroup"><h2>Centre</h2><div class="card">
        <div class="srow"><div class="l"><b>Centre name</b></div><input class="inp" data-k="centre_name" value="${esc(s.centre_name)}" maxlength="80" placeholder="Your centre’s name"></div>
        <div class="srow"><div class="l"><b>Minutes to mark a page by hand</b><small>From your time study; used for “time saved”</small></div><input class="inp" data-k="manual_minutes_per_page" type="number" min="0.2" max="20" step="0.1" value="${s.manual_minutes_per_page}" style="max-width:110px"></div>
      </div></div>
      <div class="sgroup"><h2>Data</h2><div class="card">
        <div class="srow"><div class="l"><b>Sample worksheet</b><small>A filled-in practice sheet (not Kumon material) for a one-student upload</small></div><a class="btn s sm" href="/api/sample.pdf?count=2" download>${ic('download', 16)}Download</a></div>
        ${s.ai_provider === 'demo' ? `<div class="srow"><div class="l"><b>Sample stack</b><small>Three students’ practice sheets, read and sorted like a real stack</small></div><button class="btn s sm" data-act="demoStack">${ic('stack', 16)}Try it</button></div>` : ''}
        <div class="srow"><div class="l"><b>Export</b><small>Spreadsheets of every worksheet and question</small></div><div class="keyrow"><a class="btn s sm" href="/api/export/submissions.csv" download>Worksheets</a><a class="btn s sm" href="/api/export/questions.csv" download>Questions</a></div></div>
      </div></div>
    </div>`);
  const save = async (k, v, quiet) => {
    try {
      S.settings = await post('/api/settings', { [k]: v });
      if (S.ov) S.ov.settings = S.settings;
      if (!quiet) snack(k === 'scanner_mode' || k === 'print_mode' ? 'Saved. Run the printer setup again so the marks line up.' : 'Saved');
      if (k === 'centre_name') drawSide('settings');
    } catch (e) { fail(e); }
  };
  document.querySelectorAll('.set [data-k]').forEach(el => {
    if (el.tagName === 'BUTTON') return;
    const h = () => {
      let v = el.value;
      if (el.type === 'number') { const n = parseFloat(v); if (isNaN(n) || n < 0.2 || n > 20) { snack('Enter a number between 0.2 and 20', true); return; } v = n; }
      save(el.dataset.k, v);
    };
    if (el.tagName === 'SELECT') el.addEventListener('change', h);
    else el.addEventListener('change', h);
  });
  $('accName').addEventListener('change', async e => {
    const v = e.target.value.trim();
    if (!v) { e.target.value = S.me.name; snack('Enter your name', true); return; }
    try { S.me = await post('/api/account', { name: v }); drawSide('settings'); snack('Saved'); } catch (er) { fail(er); }
  });
  if (s.gemini_key_set && s.ai_provider !== 'demo') {
    api('/api/ai/models').then(r => {
      const m = $('model');
      if (!m || !r.models.length) return;
      const list = r.models.includes(s.gemini_model) ? r.models : [s.gemini_model, ...r.models];
      m.innerHTML = list.map(x => `<option ${x === s.gemini_model ? 'selected' : ''}>${esc(x)}</option>`).join('');
    }).catch(() => {});
  }
}


/* ---- printer setup ---- */
function setupDialog() {
  const set = S.settings || {};
  const two = set.scanner_mode === 'one_side', simplex = set.print_mode === 'simplex';
  const demo = set.ai_provider === 'demo';
  const st = { step: 1, scans: {}, check: null, attempt: 1 };
  const d = openDialog(`<h2 id="dlgTitle">Printer setup</h2><div class="sub">One test with three sheets of blank paper. It checks the whole loop: scanning, then printing marks back on.</div><div id="sbody"></div>`, { wide: true });
  const opt = (name, cur) => ['1a', '1b', '3a', '3b', 'none'].map(v => `<option value="${v}" ${cur === v ? 'selected' : ''}>${v === 'none' ? 'Nothing' : v.toUpperCase()}</option>`).join('');
  const draw = () => {
    const steps = ['Print test sheets', 'Scan them', 'Print test marks', 'Check'];
    const head = `<ol class="stepper">${steps.map((t, i) => `<li class="${i + 1 === st.step ? 'on' : i + 1 < st.step ? 'done' : ''}"><span>${i + 1 < st.step ? ic('check', 14, 3) : i + 1}</span>${t}</li>`).join('')}</ol>`;
    let body = '';
    if (st.step === 1) body = `<p>Print the three test sheets <b>double-sided</b> on blank paper, at actual size.</p>
      <div class="opts"><a class="btn p sm" href="/api/setup/test-sheets.pdf" target="_blank" rel="noopener">${ic('open', 16)}Open the test sheets</a><a class="btn s sm" href="/api/setup/test-sheets.pdf?download=1">${ic('download', 16)}Download</a></div>
      <div class="acts"><button class="btn p" data-s="next">They’re printed</button></div>`;
    if (st.step === 2) body = `<p>Scan the test sheets exactly the way you’ll scan worksheets: sheet 1 on top, ${two ? 'then turn the stack over side to side and scan it again' : 'both sides in one pass'}.</p>
      <div class="dzs">${(two ? [[1, 'First pass'], [2, 'Second pass']] : [[0, 'Scan']]).map(([p, l]) => `<div class="dz sdz ${st.scans[p] ? 'has' : ''}" data-pass="${p}" role="button" tabindex="0"><div class="sun"><span>${st.scans[p] ? ic('check', 16, 2.8) : ic('up', 16, 2.8)}</span></div><b>${l}</b><small>${st.scans[p] ? esc(st.scans[p]) : 'PDF'}</small></div>`).join('')}</div>
      ${st.check ? (st.check.ok ? `<div class="pready">${ic('check', 18, 2.6)}<div class="grow"><b>All six faces found and paired.</b><p>${st.check.second_pass_reversed == null ? '' : `This scanner returns the second pass ${st.check.second_pass_reversed ? 'in reverse order' : 'in the same order'}. Kumark will remember that.`}</p></div></div>` : `<div class="banner">${ic('alert', 20)}<div class="grow"><b>The scan didn’t check out.</b> ${esc(st.check.problems.join(' '))}</div></div>`) : ''}
      <div class="acts">${demo ? '<button class="btn g" data-s="simulate">Use simulated scans</button>' : ''}<span class="grow"></span><button class="btn g" data-s="back">Back</button><button class="btn p" data-s="check" ${Object.keys(st.scans).length >= (two ? 2 : 1) ? '' : 'disabled'}>${st.check && st.check.ok ? 'Next' : 'Check the scan'}</button></div>`;
    if (st.step === 3) body = `<p>Put the test sheets in the printer tray <b>exactly like this</b>: sheet 1 on top, <b>side A facing down</b>, the top of the pages toward the back of the tray. Then print the test marks ${simplex ? '(two files: print the first, turn the stack over side to side, print the second)' : 'double-sided, long-edge, at actual size, with Skip Blank Page off'}.</p>
      <div class="opts" id="smarks"><button class="btn p sm" data-s="marks">${ic('print', 16)}Make the test marks${st.attempt === 2 ? ' (second try)' : ''}</button></div>
      <div class="acts"><button class="btn g" data-s="back">Back</button><button class="btn p" data-s="next">They’re printed</button></div>`;
    if (st.step === 4) body = `<p>Look at the ${st.attempt === 2 ? '“Second try”' : '“First try”'} squares. Each should hold its own label, the right way up, centred on the cross.</p>
      <form class="form" id="sform2">
        <div class="three"><label class="field"><span>Sheet 1, side A shows</span><select class="inp" name="q1">${opt('q1', '1a')}</select><label class="mini"><input type="checkbox" name="q1_upside"> upside down</label></label>
          <label class="field"><span>Sheet 1, side B shows</span><select class="inp" name="q2">${opt('q2', '1b')}</select><label class="mini"><input type="checkbox" name="q2_upside"> upside down</label></label>
          <label class="field"><span>Sheet 3, side A shows</span><select class="inp" name="q3">${opt('q3', '3a')}</select></label></div>
        <p class="mu" style="margin:4px 0 0">Sheet 2, side B has no marks on purpose. If the marks sit off-centre, say by how much in millimetres (right and down are positive).</p>
        <div class="four"><label class="field"><span>Side A, right</span><input class="inp" name="a_dx" inputmode="decimal" placeholder="0"></label><label class="field"><span>Side A, down</span><input class="inp" name="a_dy" inputmode="decimal" placeholder="0"></label>
          <label class="field"><span>Side B, right</span><input class="inp" name="b_dx" inputmode="decimal" placeholder="0"></label><label class="field"><span>Side B, down</span><input class="inp" name="b_dy" inputmode="decimal" placeholder="0"></label></div>
        <div id="sadvice"></div>
        <div class="acts"><button type="button" class="btn g" data-s="back">Back</button><button class="btn p" type="submit">Save</button></div></form>`;
    $('sbody').innerHTML = head + `<div class="sstep">${body}</div>`;
    d.querySelectorAll('.sdz').forEach(dz => {
      const pick = () => { const i = document.createElement('input'); i.type = 'file'; i.accept = 'application/pdf,.pdf'; i.onchange = () => i.files[0] && sendScan(+dz.dataset.pass, i.files[0]); i.click(); };
      dz.onclick = pick;
      dz.ondragover = e => { e.preventDefault(); e.stopPropagation(); dz.classList.add('over'); };
      dz.ondragleave = () => dz.classList.remove('over');
      dz.ondrop = e => { e.preventDefault(); e.stopPropagation(); dz.classList.remove('over'); if (e.dataTransfer.files[0]) sendScan(+dz.dataset.pass, e.dataTransfer.files[0]); };
    });
    const f = $('sform2');
    if (f) f.onsubmit = async e => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(f));
      data.q1_upside = !!data.q1_upside; data.q2_upside = !!data.q2_upside;
      const btn = f.querySelector('button[type=submit]');
      await withBusy(btn, async () => {
        const r = await post('/api/setup/answer', data);
        S.settings = r.settings; if (S.ov) S.ov.settings = r.settings;
        if (r.done) { closeDialog(); snack('Printer setup done. Marks will line up.'); if (location.hash === '#/settings') route(); return; }
        $('sadvice').innerHTML = `<div class="banner">${ic('alert', 20)}<div class="grow">${r.advice.map(esc).join(' ')}</div>${r.ok ? `<button type="button" class="btn p sm" data-s="again">Print the second try</button>` : ''}</div>`;
      })();
    };
  };
  const sendScan = async (pass, file) => {
    try {
      const buf = await file.arrayBuffer();
      const r = await fetch(`/api/setup/scan?pass=${pass}`, { method: 'POST', headers: { 'Content-Type': 'application/pdf' }, body: buf });
      const j = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(j.error || 'Upload failed');
      if (pass === 0) { delete st.scans[1]; delete st.scans[2]; } else delete st.scans[0];
      st.scans[pass] = file.name; st.check = null; draw();
    } catch (e) { fail(e); }
  };
  d.addEventListener('click', async e => {
    const b = e.target.closest('[data-s]');
    if (!b) return;
    const a = b.dataset.s;
    if (a === 'next') { st.step++; draw(); }
    else if (a === 'back') { st.step--; draw(); }
    else if (a === 'again') { st.attempt = 2; st.step = 3; draw(); }
    else if (a === 'simulate') withBusy(b, async () => { st.check = await post('/api/setup/simulate'); st.scans = two ? { 1: 'Simulated first pass', 2: 'Simulated second pass' } : { 0: 'Simulated scan' }; draw(); })();
    else if (a === 'check') {
      if (st.check && st.check.ok) { st.step = 3; draw(); return; }
      withBusy(b, async () => { st.check = await post('/api/setup/check'); draw(); })();
    } else if (a === 'marks') withBusy(b, async () => {
      const r = await post('/api/setup/marks', { attempt: st.attempt });
      const name = { both: 'Open the test marks', first: 'Open the first side', second: 'Open the second side' };
      $('smarks').innerHTML = r.files.map((f, i) => `<a class="btn ${i ? 's' : 'p'} sm" href="${f.url}?t=${Date.now()}" target="_blank" rel="noopener">${ic('open', 16)}${name[f.part]}</a>`).join('');
    })();
  });
  draw();
}

/* ============================================================ dialogs */
function openDialog(html, { wide = false, onClose = null } = {}) {
  const d = $('dialog');
  d.className = 'dialog' + (wide ? ' wide' : '');
  d.innerHTML = `<button class="icb x" data-act="close" aria-label="Close">${ic('close', 18)}</button>` + html;
  S.dlg = { onClose, prevFocus: document.activeElement };
  $('scrim').classList.add('on');
  requestAnimationFrame(() => d.classList.add('on'));
  setTimeout(() => { const f = d.querySelector('[autofocus],input:not([type=hidden]):not([type=checkbox]),select,textarea'); if (f) f.focus(); }, 80);
  return d;
}
function closeDialog() {
  if (!S.dlg) return;
  if (S.upl && S.upl.xhr && S.upl.active) return; // keep open while uploading
  const d = $('dialog'), cb = S.dlg.onClose, pf = S.dlg.prevFocus;
  S.dlg = null;
  d.classList.remove('on');
  if (!$('palette').classList.contains('on')) $('scrim').classList.remove('on');
  setTimeout(() => { if (!S.dlg) d.innerHTML = ''; }, 260);
  if (cb) cb();
  if (pf && pf.focus && pf.isConnected) pf.focus();
}
function closeAll() { closeMenu(); closePalette(); if (S.dlg) { S.upl = null; closeDialog(); } }

function newWorksheet({ studentId = null, file = null } = {}) {
  if (!S.me) return;
  const st = { studentId, file, q: '', kb: 0 };
  const d = openDialog(`<h2 id="dlgTitle">One-student upload</h2><div class="sub">For one student’s worksheets on their own. For a stack from several students, use Scan a stack.</div>
    <div class="search-pill" style="width:100%;cursor:text">${ic('search', 18)}<input id="nwq" placeholder="Find or add a student" autocomplete="off" style="border:0;background:none;outline:none;flex:1;height:100%;min-width:0" aria-label="Student"></div>
    <div class="slist" id="nwlist"></div><div id="nwdz"></div><input type="file" id="nwfile" accept="application/pdf,.pdf" hidden>`, { wide: true });
  const list = () => {
    const q = st.q.toLowerCase();
    const items = S.students.filter(s => !q || s.name.toLowerCase().includes(q));
    const exact = S.students.some(s => s.name.toLowerCase() === q);
    let html = items.map((s, i) => `<button class="sopt ${s.id === st.studentId ? 'on' : ''} ${i === st.kb && q ? 'kb' : ''}" data-sid="${s.id}"><span class="av">${esc(ini(s.name))}</span><div><b>${esc(s.name)}</b><small>${s.level ? 'Next ' + esc(nextOf(s)) : 'New student'}</small></div><span class="ck">${ic('check', 18, 2.6)}</span></button>`).join('');
    if (st.q.trim() && !exact) html += `<button class="sopt" data-add="1"><span class="av" style="background:var(--brand);color:#fff">${ic('plus', 16, 2.6)}</span><div><b>Add “${esc(st.q.trim())}”</b><small>New student</small></div></button>`;
    if (!html) html = `<div class="mu" style="padding:12px">Type a name to add your first student.</div>`;
    $('nwlist').innerHTML = html;
    const chosen = S.students.find(s => s.id === st.studentId);
    $('nwdz').innerHTML = st.upl ? '' : `<div class="dz ${chosen ? '' : 'off'}" id="dz" role="button" tabindex="${chosen ? 0 : -1}"><div class="sun"><span>${ic('up', 16, 2.8)}</span></div><b>${chosen ? `Drop ${esc(first(chosen.name))}’s worksheet` : 'Choose a student first'}</b><small>PDF, up to 60 MB · or click to browse</small></div>`;
    wireDz();
  };
  const wireDz = () => {
    const dz = $('dz');
    if (!dz) return;
    dz.onclick = () => $('nwfile').click();
    dz.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); $('nwfile').click(); } };
    dz.ondragover = e => { e.preventDefault(); e.stopPropagation(); dz.classList.add('over'); };
    dz.ondragleave = () => dz.classList.remove('over');
    dz.ondrop = e => { e.preventDefault(); e.stopPropagation(); dz.classList.remove('over'); const f = e.dataTransfer.files[0]; if (f) start(f); };
  };
  const choose = async sid => {
    st.studentId = sid;
    list();
    if (st.file) start(st.file);
  };
  const addStudent = async () => {
    const name = st.q.trim();
    if (!name) return;
    try {
      const s = await post('/api/students', { name });
      await loadStudents();
      drawSide(navFor());
      st.q = ''; $('nwq').value = '';
      choose(s.id);
      snack(`Added ${s.name}`);
    } catch (e) { fail(e); }
  };
  const start = file => {
    if (!st.studentId) { st.file = file; snack('Choose the student for this worksheet', false); $('nwq').focus(); return; }
    if (!/\.pdf$/i.test(file.name) && file.type !== 'application/pdf') return snack('That file isn’t a PDF. Scan or save the worksheet as a PDF.', true);
    if (file.size > 60 * 1024 * 1024) return snack('That PDF is over 60 MB. Scan at a lower resolution or split it.', true);
    if (!file.size) return snack('That file is empty.', true);
    upload(file, st);
  };
  $('nwq').addEventListener('input', e => { st.q = e.target.value; st.kb = 0; list(); });
  $('nwq').addEventListener('keydown', e => {
    const opts = [...$('nwlist').querySelectorAll('.sopt')];
    if (e.key === 'ArrowDown') { e.preventDefault(); st.kb = Math.min(opts.length - 1, st.kb + 1); list(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); st.kb = Math.max(0, st.kb - 1); list(); }
    else if (e.key === 'Enter') {
      e.preventDefault();
      const o = st.q ? opts[st.kb] : null;
      if (o && o.dataset.sid) choose(+o.dataset.sid);
      else if (o && o.dataset.add) addStudent();
    }
  });
  $('nwlist').addEventListener('click', e => {
    const b = e.target.closest('.sopt');
    if (!b) return;
    if (b.dataset.add) addStudent(); else choose(+b.dataset.sid);
  });
  $('nwfile').addEventListener('change', e => { const f = e.target.files[0]; e.target.value = ''; if (f) start(f); });
  list();
  if (studentId) { const b = d.querySelector(`.sopt[data-sid="${studentId}"]`); if (b) b.scrollIntoView({ block: 'nearest' }); }
  if (file && studentId) start(file);
  else if (file) snack('Choose the student for this worksheet');
}
function upload(file, st) {
  const box = $('nwdz');
  st.upl = true;
  box.innerHTML = `<div class="upl"><div class="sun" style="width:44px;height:44px;flex:none"><span style="width:18px;height:18px"></span></div><div style="flex:1;min-width:0"><b style="display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(file.name)}</b><div class="bar" style="width:100%;margin-top:8px"><i id="uplbar" style="width:0%"></i></div></div><span class="mu" id="uplpct">0%</span></div>`;
  $('nwlist').style.pointerEvents = 'none'; $('nwlist').style.opacity = '.5';
  const xhr = new XMLHttpRequest();
  S.upl = { xhr, active: true };
  xhr.open('POST', `/api/submissions?student_id=${st.studentId}&filename=${encodeURIComponent(file.name)}`);
  xhr.setRequestHeader('Content-Type', 'application/pdf');
  xhr.upload.onprogress = e => { if (e.lengthComputable && $('uplbar')) { const k = Math.round(e.loaded / e.total * 100); $('uplbar').style.width = k + '%'; $('uplpct').textContent = k < 100 ? k + '%' : 'Reading…'; } };
  xhr.onload = () => {
    S.upl = null;
    let d = {};
    try { d = JSON.parse(xhr.responseText); } catch (e) { /* not JSON */ }
    if (xhr.status === 401) { signedOut(); return; }
    if (xhr.status !== 200) {
      st.upl = false;
      if ($('nwlist')) { $('nwlist').style.pointerEvents = ''; $('nwlist').style.opacity = ''; }
      snack(d.error || 'The upload failed. Try again.', true);
      const dz = $('nwdz');
      if (dz) { dz.innerHTML = ''; const ev = new Event('input'); $('nwq') && $('nwq').dispatchEvent(ev); }
      return;
    }
    closeDialog();
    loadMeta().then(() => drawSide('worksheets'));
    loadStudents();
    location.hash = '#/w/' + d.id;
    snack('Marking started');
  };
  xhr.onerror = () => { S.upl = null; st.upl = false; snack('Kumark isn’t running. Start it with run.bat.', true); closeDialog(); };
  xhr.send(file);
}
function navFor() { const h = location.hash || '#/'; for (const [rx, , nav] of ROUTES) if (rx.test(h)) return nav; return 'today'; }

const PRESETS = [['', 'As handed in'], ['10', 'Whole booklet'], ['5,5', '5 + 5'], ['2,3', '2 + 3'], ['3,4,3', '3 + 4 + 3'], ['20', 'Two booklets']];
function parseWorkload(v) {
  const parts = String(v || '').split(/[\s,+]+/).filter(Boolean);
  if (!parts.length) return [];
  const w = parts.map(Number);
  if (w.some(n => !Number.isInteger(n) || n < 1 || n > 20)) return null;
  if (w.length > 10 || w.reduce((a, b) => a + b, 0) > 40) return null;
  return w;
}
function previewWorkload(w, level, next) {
  // mirrors station/workloads.py preview()
  if (!w || !w.length || !level || !next) return [];
  const LV = ['7A', '6A', '5A', '4A', '3A', '2A', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O'];
  const total = w.reduce((a, b) => a + b, 0), tied = 10 % total === 0;
  let lv = level.toUpperCase(), n = +next, i = 0;
  const out = [];
  for (let k = 0; k < 2; k++) {
    let a, b;
    if (tied) {
      const off = (n - 1) % total, start = n - off;
      let cum = 0;
      for (const size of w) { if (off >= cum && off < cum + size) { a = Math.max(start + cum, n); b = start + cum + size - 1; break; } cum += size; }
    } else { a = n; b = n + w[i % w.length] - 1; i++; }
    b = Math.min(b, 200);
    out.push(a === b ? `${lv} ${a}` : `${lv} ${a}–${b}`);
    if (b >= 200 && LV.indexOf(lv) >= 0 && LV.indexOf(lv) < LV.length - 1) { lv = LV[LV.indexOf(lv) + 1]; n = 1; } else n = b + 1;
  }
  return out;
}
function studentDialog(s = null) {
  const cur = s ? (s.workload || []).join(',') : '';
  const preset = PRESETS.some(([v]) => v === cur) ? cur : 'custom';
  const d = openDialog(`<h2 id="dlgTitle">${s ? 'Edit student' : 'Add student'}</h2><div class="sub">${s ? 'Level and next sheet move on automatically as packages are approved. Change them here if you mark by hand.' : 'Level and sheet are read from the first stack if you leave them blank.'}</div>
    <form class="form" id="sform">
      <label class="field"><span>Name</span><input class="inp" name="name" value="${esc(s ? s.name : '')}" placeholder="First and last name" maxlength="80" required></label>
      <label class="field"><span>Name staff write on the first sheet</span><input class="inp" name="short_name" value="${esc(s ? s.short_name || '' : '')}" placeholder="First name and last initial" maxlength="30"><small class="hint" id="shint"></small></label>
      <div class="two"><label class="field"><span>Level</span><input class="inp" name="level" value="${esc(s ? s.level : '')}" placeholder="Optional, such as C" maxlength="3"></label>
        <label class="field"><span>Next sheet</span><input class="inp" name="next_sheet" value="${s && s.level ? s.next_sheet : ''}" placeholder="Optional" inputmode="numeric"></label></div>
      <div class="field"><span>Workload</span><div class="chipset" id="wchips">${PRESETS.map(([v, l]) => `<button type="button" class="chipb ${preset === v ? 'on' : ''}" data-w="${v}">${l}</button>`).join('')}<button type="button" class="chipb ${preset === 'custom' ? 'on' : ''}" data-w="custom">Custom</button></div>
        <input class="inp" name="workload" id="wcustom" value="${esc(preset === 'custom' ? cur.replace(/,/g, ' + ') : '')}" placeholder="Sheets in each set, such as 3 + 4 + 3" ${preset === 'custom' ? '' : 'hidden'}><small class="hint" id="whint"></small></div>
      <label class="field"><span>Grade</span><input class="inp" name="grade" value="${esc(s ? s.grade : '')}" placeholder="Optional" maxlength="40"></label>
      <div class="ferr" id="serr"></div>
      <div class="acts" style="margin-top:4px">${s ? `<button type="button" class="btn danger" data-act="delStudent" style="margin-right:auto">${ic('trash', 16)}Delete</button>` : ''}<button type="button" class="btn g" data-act="close">Cancel</button><button class="btn p" type="submit">${s ? 'Save' : 'Add student'}</button></div>
    </form>`, { wide: true });
  const f = d.querySelector('#sform');
  let chosen = preset === 'custom' ? null : preset;
  const wval = () => chosen !== null ? chosen : f.workload.value;
  const hint = () => {
    const w = parseWorkload(wval());
    const pv = previewWorkload(w, f.level.value.trim(), f.next_sheet.value.trim());
    $('whint').textContent = w === null ? 'Use numbers from 1 to 20, such as 3 + 4 + 3.'
      : !w.length ? 'Everything a student hands in together becomes one package.'
      : (10 % w.reduce((a, b) => a + b, 0) === 0 ? 'Sets follow the booklet (sheets 1–10, 11–20 and so on).' : 'Sets count on from where the last package ended.') + (pv.length ? ` Next: ${pv.join(', then ')}.` : '');
    $('whint').classList.toggle('bad', w === null);
  };
  const nameHint = debounce(async () => {
    const name = f.name.value.trim();
    if (!name) { $('shint').textContent = ''; return; }
    const short = f.short_name.value.trim();
    const t = name.split(/\s+/);
    const shown = short || (t.length > 1 ? `${t[0]} ${t[t.length - 1][0]}.` : t[0]);
    try {
      const r = await post('/api/students/check-name', { name, short_name: short, id: s ? s.id : null });
      $('shint').innerHTML = r.clashes.length ? `<span class="bad">“${esc(shown)}” could also be ${esc(r.clashes.join(' or '))}. Use a longer name to write.</span>` : `Staff write “${esc(shown)}” on the first sheet of each pile.`;
    } catch (e) { /* hint only */ }
  }, 250);
  d.querySelector('#wchips').addEventListener('click', e => {
    const b = e.target.closest('[data-w]');
    if (!b) return;
    d.querySelectorAll('#wchips .chipb').forEach(x => x.classList.toggle('on', x === b));
    chosen = b.dataset.w === 'custom' ? null : b.dataset.w;
    f.workload.hidden = chosen !== null;
    if (chosen === null) f.workload.focus();
    hint();
  });
  ['input', 'change'].forEach(ev => { f.workload.addEventListener(ev, hint); f.level.addEventListener(ev, hint); f.next_sheet.addEventListener(ev, hint); });
  f.name.addEventListener('input', nameHint); f.short_name.addEventListener('input', nameHint);
  hint(); nameHint();
  f.onsubmit = async e => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(f));
    if (!data.name.trim()) { $('serr').textContent = 'Enter a name'; f.name.focus(); return; }
    if (data.next_sheet && !/^\d+$/.test(data.next_sheet.trim())) { $('serr').textContent = 'Next sheet must be a whole number'; return; }
    const w = parseWorkload(wval());
    if (w === null) { $('serr').textContent = 'Workload sets must be numbers from 1 to 20'; return; }
    data.workload = w;
    if (!data.next_sheet) delete data.next_sheet;
    const btn = f.querySelector('button[type=submit]');
    btn.classList.add('busy'); btn.disabled = true;
    try {
      const r = s ? await post('/api/students/' + s.id, data) : await post('/api/students', data);
      await loadStudents();
      closeDialog();
      snack(s ? 'Saved' : `Added ${r.name}`);
      if (s) route(); else { drawSide(navFor()); if (location.hash === '#/students') route(); }
    } catch (ex) { $('serr').textContent = ex.message; btn.classList.remove('busy'); btn.disabled = false; }
  };
}
function confirmDialog(title, text, label, fn) {
  const d = openDialog(`<h2 id="dlgTitle">${esc(title)}</h2><div class="sub">${esc(text)}</div><div class="acts"><button class="btn g" data-act="close">Cancel</button><button class="btn p" id="cfm">${esc(label)}</button></div>`);
  const b = d.querySelector('#cfm');
  b.onclick = withBusy(b, async () => { await fn(); closeDialog(); });
}
function detailsDialog() {
  const s = S.ws;
  const d = openDialog(`<h2 id="dlgTitle">Worksheet details</h2><div class="sub">Read from the worksheet. Fix anything that’s wrong.</div>
    <form class="form" id="dform"><div class="two"><label class="field"><span>Level</span><input class="inp" name="level" value="${esc(s.level || '')}" maxlength="3" placeholder="e.g. C"></label>
      <label class="field"><span>First sheet</span><input class="inp" name="first_sheet" value="${s.first_sheet || ''}" inputmode="numeric"></label></div>
      <div class="two"><label class="field"><span>Number of sheets</span><input class="inp" name="sheet_count" value="${s.sheet_count || ''}" inputmode="numeric"></label>
      <label class="field"><span>Student’s minutes</span><input class="inp" name="minutes" value="${s.minutes ?? ''}" inputmode="decimal"></label></div>
      <div class="ferr" id="derr"></div><div class="acts" style="margin-top:4px"><button type="button" class="btn g" data-act="close">Cancel</button><button class="btn p" type="submit">Save</button></div></form>`);
  const f = d.querySelector('#dform');
  f.onsubmit = async e => {
    e.preventDefault();
    const btn = f.querySelector('button[type=submit]');
    btn.classList.add('busy'); btn.disabled = true;
    try {
      S.ws = await post(`/api/submissions/${s.id}/details`, Object.fromEntries(new FormData(f)));
      closeDialog();
      drawWorksheet();
      loadStudents().then(() => drawSide('worksheets'));
      snack('Saved');
    } catch (ex) { $('derr').textContent = ex.message; btn.classList.remove('busy'); btn.disabled = false; }
  };
}
function passwordDialog() {
  const d = openDialog(`<h2 id="dlgTitle">Change password</h2><div class="sub">Other browsers signed in to your account will be signed out.</div>
    <form class="form" id="pform"><label class="field"><span>Current password</span><input class="inp" type="password" name="current_password" autocomplete="current-password"></label>
      <label class="field"><span>New password</span><input class="inp" type="password" name="new_password" autocomplete="new-password" placeholder="At least 8 characters"></label>
      <div class="ferr" id="perr"></div><div class="acts" style="margin-top:4px"><button type="button" class="btn g" data-act="close">Cancel</button><button class="btn p" type="submit">Change password</button></div></form>`);
  const f = d.querySelector('#pform');
  f.onsubmit = async e => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(f));
    if (data.new_password.length < 8) { $('perr').textContent = 'Use a password of at least 8 characters'; return; }
    const btn = f.querySelector('button[type=submit]');
    btn.classList.add('busy'); btn.disabled = true;
    try { await post('/api/account', data); closeDialog(); snack('Password changed'); }
    catch (ex) { $('perr').textContent = ex.message; btn.classList.remove('busy'); btn.disabled = false; }
  };
}

/* ============================================================ menus */
function openMenu(anchor, items) {
  closeMenu();
  const m = document.createElement('div');
  m.className = 'menu';
  m.id = 'menu';
  m.innerHTML = items.map(it => it === '-' ? '<hr>' : `<button class="${it.danger ? 'danger' : ''}" data-mi="${items.indexOf(it)}">${ic(it.icon, 18)}${esc(it.label)}</button>`).join('');
  document.body.appendChild(m);
  const r = anchor.getBoundingClientRect(), mw = m.offsetWidth, mh = m.offsetHeight;
  let left = r.right - mw, top = r.bottom + 6;
  if (left < 8) left = 8;
  if (top + mh > innerHeight - 8) { top = r.top - mh - 6; m.style.transformOrigin = 'bottom right'; }
  if (top < 8) top = 8;
  Object.assign(m.style, { left: left + 'px', top: top + 'px' });
  m.addEventListener('click', e => {
    const b = e.target.closest('[data-mi]');
    if (!b) return;
    const it = items[+b.dataset.mi];
    closeMenu();
    it.fn();
  });
  S.menu = m;
}
function closeMenu() { if (S.menu) { S.menu.remove(); S.menu = null; } }
function wsMenu(anchor) {
  const s = S.ws;
  const items = [];
  if (s.stack_id) items.push({ icon: 'stack', label: 'Open the stack', fn: () => { location.hash = `#/stacks/${s.stack_id}`; } });
  else {
    if (!busy(s.status) && s.status !== 'failed') items.push({ icon: 'download', label: 'Download corrections PDF', fn: () => { location.href = `/api/submissions/${s.id}/corrections.pdf?download=1`; } });
    items.push({ icon: 'open', label: 'Open original PDF', fn: () => window.open(`/api/submissions/${s.id}/original.pdf`, '_blank', 'noopener') });
  }
  if (!busy(s.status) && s.status !== 'failed') items.push({ icon: 'edit', label: 'Edit details', fn: detailsDialog });
  if (s.status === 'approved') items.push({ icon: 'undo', label: 'Reopen to change marks', fn: async () => { try { S.ws = await post(`/api/submissions/${s.id}/reopen`); drawWorksheet(); loadMeta().then(() => drawSide('worksheets')); snack('Reopened'); } catch (e) { fail(e); } } });
  if (!busy(s.status)) items.push({ icon: 'refresh', label: 'Mark again with AI', fn: () => confirmDialog('Mark again?', 'The AI marks every page again. Changes you made to marks on this worksheet will be replaced.', 'Mark again', async () => { S.ws = await post(`/api/submissions/${s.id}/regrade`); drawWorksheet(); pollWs(s.id); }) });
  if (!s.stack_id) {
    items.push('-');
    items.push({ icon: 'trash', label: 'Delete worksheet', danger: true, fn: () => confirmDialog('Delete this worksheet?', 'The upload, its marks and its corrections are removed. This can’t be undone.', 'Delete', async () => { await post(`/api/submissions/${s.id}/delete`); await loadMeta(); location.hash = '#/worksheets'; snack('Deleted'); }) });
  }
  openMenu(anchor, items);
}

/* ============================================================ palette */
async function openPalette() {
  if (!S.me) return;
  const p = $('palette');
  p.innerHTML = `<div class="ph">${ic('search', 20)}<input id="pq" placeholder="Search students, worksheets and commands" autocomplete="off" aria-label="Search"><kbd class="mu" style="font-size:12px">Esc</kbd></div><div class="plist" id="plist"></div>`;
  p.classList.add('on');
  $('scrim').classList.add('on');
  const st = { i: 0, items: [] };
  let subs = S.subs || [];
  api('/api/submissions').then(r => { subs = r.submissions; draw(); }).catch(() => {});
  const draw = () => {
    const q = ($('pq') ? $('pq').value : '').trim().toLowerCase();
    const studs = S.students.filter(s => !q || s.name.toLowerCase().includes(q)).slice(0, 6);
    const ws = subs.filter(s => !q || s.student_name.toLowerCase().includes(q) || sheetsOf(s).toLowerCase().includes(q)).slice(0, 6);
    const cmds = [{ label: 'Scan a stack', href: null, act: () => newStack(), k: 'N', icon: 'plus' }, { label: 'One-student upload', href: null, act: () => newWorksheet(), icon: 'person' }, { label: 'Stacks', href: '#/stacks' }, { label: 'To review', href: '#/review' }, { label: 'Insights', href: '#/insights' }, { label: 'Settings', href: '#/settings' }].filter(c => !q || c.label.toLowerCase().includes(q));
    st.items = [...studs.map(s => ({ href: '#/students/' + s.id, html: `<span class="av">${esc(ini(s.name))}</span><div><b>${esc(s.name)}</b><small>${s.level ? 'Next ' + esc(nextOf(s)) : 'Student'}</small></div>` })),
      ...ws.map(s => ({ href: '#/w/' + s.id, html: `<span class="av">${ic('sheets', 16)}</span><div><b>${esc(s.student_name)} · ${esc(sheetsOf(s) || 'worksheet')}</b><small>${esc((STATE[s.status] || [s.status])[0])} · ${esc(ago(s.created_at))}</small></div>` })),
      ...cmds.map(c => ({ href: c.href, act: c.act, html: `<span class="av">${ic(c.icon || 'open', 16)}</span><div><b>${c.label}</b></div>${c.k ? `<span class="k">${c.k}</span>` : ''}` }))];
    st.i = Math.min(st.i, Math.max(0, st.items.length - 1));
    let n = 0;
    const grp = (title, count) => count ? `<div class="pgroup">${title}</div>` + st.items.slice(n, n += count).map((it, j) => `<button class="pi ${n - count + j === st.i ? 'on' : ''}" data-pi="${n - count + j}">${it.html}</button>`).join('') : '';
    $('plist').innerHTML = (grp('Students', studs.length) + grp('Worksheets', ws.length) + grp('Go to', cmds.length)) || '<div class="empty" style="padding:24px">Nothing matches.</div>';
  };
  const go = i => { const it = st.items[i]; if (!it) return; closePalette(); if (it.act) it.act(); else location.hash = it.href; };
  $('pq').addEventListener('input', () => { st.i = 0; draw(); });
  $('pq').addEventListener('keydown', e => {
    if (e.key === 'ArrowDown') { e.preventDefault(); st.i = Math.min(st.items.length - 1, st.i + 1); draw(); $('plist').querySelector('.pi.on')?.scrollIntoView({ block: 'nearest' }); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); st.i = Math.max(0, st.i - 1); draw(); $('plist').querySelector('.pi.on')?.scrollIntoView({ block: 'nearest' }); }
    else if (e.key === 'Enter') { e.preventDefault(); go(st.i); }
  });
  $('plist').addEventListener('click', e => { const b = e.target.closest('[data-pi]'); if (b) go(+b.dataset.pi); });
  draw();
  setTimeout(() => $('pq') && $('pq').focus(), 40);
}
function closePalette() {
  const p = $('palette');
  if (!p.classList.contains('on')) return;
  p.classList.remove('on');
  if (!S.dlg) $('scrim').classList.remove('on');
}

/* ============================================================ events */
document.addEventListener('click', async e => {
  const hrefEl = e.target.closest('[data-href]');
  const a = e.target.closest('[data-act]');
  if (a) {
    const act = a.dataset.act;
    switch (act) {
      case 'close': e.preventDefault(); closeDialog(); return;
      case 'new': e.preventDefault(); newWorksheet(); return;
      case 'newStack': e.preventDefault(); e.stopPropagation(); newStack(); return;
      case 'addPart': if (S.newStack) S.newStack.addPart(); return;
      case 'rmPart': if (S.newStack) S.newStack.rmPart(+a.dataset.part); return;
      case 'cancelStack': if (S.newStack) S.newStack.cancel(); else closeDialog(); return;
      case 'demoStack': withBusy(a, async () => {
        if (S.newStack) S.newStack.cancel();
        const r = await post('/api/stacks/demo');
        closeAll();
        location.hash = '#/stacks/' + r.id;
        snack('Reading the sample stack');
      })(); return;
      case 'kmenu': stackMenu(a); return;
      case 'kretry': withBusy(a, async () => { S.stack = await post(`/api/stacks/${S.stack.id}/retry`); drawStack(); pollStack(S.stack.id); })(); return;
      case 'kdelete': confirmDialog('Delete this stack?', 'Its scans are removed. This can’t be undone.', 'Delete', async () => { await post(`/api/stacks/${S.stack.id}/delete`); location.hash = '#/stacks'; snack('Deleted'); }); return;
      case 'rescan': newStack({ stackId: S.stack.id, part: +a.dataset.part }); return;
      case 'approveClean': withBusy(a, async () => {
        const id = +a.dataset.id;
        const r = await post(`/api/stacks/${id}/approve-clean`);
        snack(r.approved_now ? `Approved ${r.approved_now} package${r.approved_now === 1 ? '' : 's'}` : 'Nothing to approve without a look');
        await Promise.all([loadMeta(), loadStudents()]);
        if (location.hash === '#/stacks/' + id) { S.stack = r; drawStack(); drawSide('stacks'); } else route();
      })(); return;
      case 'printStack': {
        const k = S.stack;
        if (!k.can_print) { snack(k.print_reason, true); return; }
        printDialog({}); return;
      }
      case 'printPkg': printDialog({ packageId: S.ws.id }); return;
      case 'markPrinted': withBusy(a, async () => { const r = await post(`/api/stacks/${S.stack.id}/printed`); S.stack = r; closeDialog(); drawStack(); snack('Marked as printed'); loadMeta().then(() => drawSide('stacks')); })(); return;
      case 'assign': stackAct('assign', { run_id: +a.dataset.run, student_id: +a.dataset.sid }, 'Pile filed'); return;
      case 'assignNew': withBusy(a, async () => { const r = await stackAct('assign', { run_id: +a.dataset.run, new_name: a.dataset.name }, `Added ${a.dataset.name}`); if (r) { await loadStudents(); drawSide('stacks'); } })(); return;
      case 'assignPick': pickStudent(+a.dataset.run); return;
      case 'showRun': {
        const r = S.stack.runs.find(x => x.id === +a.dataset.run);
        const el = r && document.querySelector(`.sht[data-idx="${r.start}"]`);
        if (el) { el.scrollIntoView({ block: 'center', behavior: 'smooth' }); el.closest('.pile').classList.add('ping'); setTimeout(() => el.closest('.pile') && el.closest('.pile').classList.remove('ping'), 1600); }
        return;
      }
      case 'decide': stackAct('decide', { kind: a.dataset.kind, sheet: +a.dataset.sheet, choice: a.dataset.choice }, 'Saved'); return;
      case 'sheetMenu': sheetMenu(a, +a.dataset.idx); return;
      case 'runSetup': setupDialog(); return;
      case 'resetSetup': confirmDialog('Reset the printer setup?', 'Kumark forgets how this printer feeds and turns pages. Run the setup again afterwards.', 'Reset', async () => { S.settings = await post('/api/setup/reset'); route(); snack('Printer setup reset'); }); return;
      case 'newFor': e.preventDefault(); e.stopPropagation(); newWorksheet({ studentId: +a.dataset.id }); return;
      case 'menu': $('app').classList.toggle('menu-open'); return;
      case 'palette': openPalette(); return;
      case 'addStudent': e.preventDefault(); studentDialog(); return;
      case 'editStudent': studentDialog(S.student); return;
      case 'delStudent': {
        const s = S.student;
        closeDialog();
        setTimeout(() => confirmDialog(`Delete ${s.name}?`, 'Their worksheets, marks and corrections are removed too. This can’t be undone.', 'Delete', async () => { await post(`/api/students/${s.id}/delete`); await Promise.all([loadStudents(), loadMeta()]); location.hash = '#/students'; snack('Deleted'); }), 280);
        return;
      }
      case 'acct': openMenu(a, [{ icon: 'settings', label: 'Settings', fn: () => { location.hash = '#/settings'; } }, '-', { icon: 'out', label: 'Sign out', fn: signOut }]); return;
      case 'signout': signOut(); return;
      case 'pwchange': passwordDialog(); return;
      case 'theme': {
        if (getTheme() === a.dataset.t) return;
        setTheme(a.dataset.t, true);
        document.querySelectorAll('.look').forEach(b => { b.classList.toggle('on', b.dataset.t === a.dataset.t); b.setAttribute('aria-pressed', b.dataset.t === a.dataset.t); });
        snack(`${THEMES[a.dataset.t]} look on`);
        return;
      }
      case 'wsmenu': wsMenu(a); return;
      case 'details': detailsDialog(); return;
      case 'corr': window.open(`/api/submissions/${S.ws.id}/corrections.pdf`, '_blank', 'noopener'); return;
      case 'approve': approveWs(a); return;
      case 'retry': withBusy(a, async () => { S.ws = await post(`/api/submissions/${S.ws.id}/retry`); drawWorksheet(); pollWs(S.ws.id); })(); return;
      case 'page': {
        const i = +a.dataset.i;
        if (i === S.pi) return;
        S.pi = i; S.sel = null;
        drawTabs(); drawSheet(true); drawQuestions();
        return;
      }
      case 'qpick': selectQ(+a.dataset.q, { toggle: false }); return;
      case 'summary': {
        S.sumOpen = !S.sumOpen;
        const sc = $('scorecard');
        sc.classList.toggle('open', S.sumOpen);
        a.setAttribute('aria-expanded', S.sumOpen);
        a.firstChild.textContent = S.sumOpen ? 'Hide summary' : 'Booklet summary';
        return;
      }
      case 'qtoggle': if (e.target.closest('.marks')) return; selectQ(+a.closest('.q').dataset.q, { toggle: true, scroll: false }); return;
      case 'mark': { e.stopPropagation(); const qid = +a.closest('.q').dataset.q; S.sel = qid; setMark(qid, +a.dataset.v); return; }
      case 'umark': {
        const card = a.closest('[data-uq]'), qid = +card.dataset.uq, v = +a.dataset.v;
        try {
          await post('/api/questions/' + qid, { mark: v });
          card.style.transition = 'opacity .25s, transform .25s'; card.style.opacity = '0'; card.style.transform = 'scale(.96)';
          setTimeout(() => { card.remove(); if ($('unsure') && !$('unsure').children.length) route(); }, 260);
          loadMeta().then(() => drawSide('review'));
        } catch (er) { fail(er); }
        return;
      }
      case 'toggle': {
        const k = a.dataset.k, on = !a.classList.contains('on');
        a.classList.toggle('on', on); a.setAttribute('aria-checked', on);
        try {
          S.settings = await post('/api/settings', k === 'demo' ? { ai_provider: on ? 'demo' : 'gemini' } : { [k]: on });
          snack(k === 'overlay_correct' ? (on ? 'Correct questions will get a tick' : 'Only wrong and half-right questions will be marked') : 'Saved');
        } catch (er) { a.classList.toggle('on', !on); fail(er); }
        return;
      }
      case 'savekey': {
        const v = $('key').value.trim();
        if (!v) { snack('Paste the key first', true); return; }
        withBusy(a, async () => { await post('/api/settings', { gemini_api_key_new: v, ai_provider: 'gemini' }); snack('Key saved'); route(); })();
        return;
      }
      case 'test': withBusy(a, async () => {
        $('testres').textContent = 'Testing…';
        try {
          const r = await post('/api/ai/test');
          $('testres').innerHTML = `<span class="ok-t">Connected to ${esc(r.model)} in ${r.seconds}s</span>${r.switched_from ? ` · switched from ${esc(r.switched_from)}` : ''}`;
        } catch (er) { $('testres').textContent = er.message; throw er; }
      })(); return;
      case 'export': openMenu(a, [{ icon: 'download', label: 'Worksheets (CSV)', fn: () => { location.href = '/api/export/submissions.csv'; } }, { icon: 'download', label: 'Questions (CSV)', fn: () => { location.href = '/api/export/questions.csv'; } }]); return;
    }
  }
  if (hrefEl && !e.target.closest('button,a:not([data-href])')) { location.hash = hrefEl.dataset.href; return; }
  if (S.menu && !e.target.closest('.menu')) closeMenu();
});
document.addEventListener('submit', async e => {
  if (e.target.id !== 'missform') return;
  e.preventDefault();
  const data = Object.fromEntries([...new FormData(e.target)].filter(([, v]) => String(v).trim()));
  if (!Object.keys(data).length) { snack('Fill in at least one box', true); return; }
  const btn = e.target.querySelector('button');
  withBusy(btn, async () => { S.ws = await post(`/api/submissions/${S.ws.id}/details`, data); drawWorksheet(); loadStudents().then(() => drawSide('worksheets')); snack('Saved'); })();
});
$('scrim').addEventListener('click', () => { closePalette(); closeDialog(); });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    if (S.menu) { closeMenu(); return; }
    if ($('palette').classList.contains('on')) { closePalette(); return; }
    if (S.dlg) { closeDialog(); return; }
    if ($('app') && $('app').classList.contains('menu-open')) { $('app').classList.remove('menu-open'); return; }
  }
  if (!S.me) return;
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); if ($('palette').classList.contains('on')) closePalette(); else if (!S.dlg) openPalette(); return; }
  if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('[data-href],.tray,.tgroup')) { e.preventDefault(); e.target.click(); return; }
  if (typing(e) || S.dlg || $('palette').classList.contains('on') || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key === 'n' || e.key === 'N') { e.preventDefault(); newStack(); return; }
  if (/^#\/w\/\d+$/.test(location.hash) && S.ws && !busy(S.ws.status) && S.ws.status !== 'failed') {
    const p = curPage();
    if (!p) return;
    const qs = p.questions, i = qs.findIndex(q => q.id === S.sel);
    if (e.key === 'j' || e.key === 'ArrowDown') { e.preventDefault(); const q = qs[Math.min(qs.length - 1, i + 1)]; if (q) selectQ(q.id); }
    else if (e.key === 'k' || e.key === 'ArrowUp') { e.preventDefault(); const q = qs[Math.max(0, i - 1)]; if (q) selectQ(q.id); }
    else if (S.sel && (e.key === '1' || e.key === 'h' || e.key === 'H' || e.key === '0')) { e.preventDefault(); setMark(S.sel, e.key === '1' ? 1 : e.key === '0' ? 0 : 0.5); }
    else if (e.key === 'a' || e.key === 'A') { const b = document.querySelector('[data-act=approve]'); if (b) { e.preventDefault(); b.click(); } }
    else if (e.key === 'ArrowRight' && S.pi < S.ws.pages.length - 1) { e.preventDefault(); S.pi++; S.sel = null; drawTabs(); drawSheet(true); drawQuestions(); }
    else if (e.key === 'ArrowLeft' && S.pi > 0) { e.preventDefault(); S.pi--; S.sel = null; drawTabs(); drawSheet(true); drawQuestions(); }
  }
});

/* global drag & drop */
let dragDepth = 0;
const hasFiles = e => e.dataTransfer && [...(e.dataTransfer.types || [])].includes('Files');
window.addEventListener('dragenter', e => { if (!S.me || !hasFiles(e) || S.dlg) return; e.preventDefault(); dragDepth++; $('droptext').textContent = /^#\/students\/\d+$/.test(location.hash) ? 'Drop to upload for this student' : 'Drop to scan a stack'; $('dropall').classList.add('on'); });
window.addEventListener('dragover', e => { if (hasFiles(e)) e.preventDefault(); });
window.addEventListener('dragleave', e => { if (!hasFiles(e)) return; dragDepth = Math.max(0, dragDepth - 1); if (!dragDepth) $('dropall').classList.remove('on'); });
window.addEventListener('drop', e => {
  if (!hasFiles(e)) return;
  e.preventDefault();
  dragDepth = 0;
  $('dropall').classList.remove('on');
  if (!S.me || S.dlg) return;
  const f = e.dataTransfer.files[0];
  if (!f) return;
  const m = location.hash.match(/^#\/students\/(\d+)$/);
  if (m) newWorksheet({ file: f, studentId: +m[1] });  // on a student's page: their own upload
  else newStack({ file: f });
});

window.addEventListener('error', e => { if (e.message && !/ResizeObserver/.test(e.message)) console.error(e.error || e.message); });
window.addEventListener('unhandledrejection', e => { if (!(e.reason instanceof SignedOut)) console.error(e.reason); });

boot();
