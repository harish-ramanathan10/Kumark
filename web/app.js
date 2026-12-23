/* Kumark web app: talks to the station API on this laptop. */
'use strict';

const S = {
  view: 'home', status: null, students: [], recent: [],
  batch: null, step: 1, flow: null, scanSide: 'a', printPage: 0, printOrder: [],
  review: [], rIdx: 0, level: null, q: '', poll: null, tpl: null,
};
const $ = id => document.getElementById(id);
const main = $('main');
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const disp = sid => esc(String(sid || '').replace(/-/g, ' '));
const pct = v => v == null ? '—' : `${Math.round(v * 1000) / 10}%`;
const ini = n => String(n || '?').split(/\s+/).map(w => w[0]).join('').slice(0, 2).toUpperCase();
const hue = n => [...String(n)].reduce((a, c) => a + c.charCodeAt(0), 0) % 360;
const avatar = (name, cls = '') => `<span class="av ${cls}" style="--h:${hue(name)}">${esc(ini(name))}</span>`;
const scorePill = v => v == null ? '<span class="pill neutral">—</span>' : `<span class="pill ${v >= 90 ? 'ok' : v >= 75 ? 'warn' : 'bad'}">${v}</span>`;
const STATUS = {
  setup: ['Set up', 'neutral'], scanning: ['Scanning', 'info'], scanned_a: ['Fronts scanned', 'info'], scanned_b: ['Scanned', 'info'],
  grading: ['Grading', 'info'], review: ['Needs review', 'accent'], ready_to_print: ['Ready to print', 'warn'],
  printing: ['Printing', 'info'], done: ['Printed', 'ok'], cancelled: ['Cancelled', 'neutral'],
};
const statusPill = s => { const [t, c] = STATUS[s] || [s, 'neutral']; return `<span class="pill ${c}">${t}</span>`; };
const ago = t => { if (!t) return ''; const m = Math.round((Date.now() / 1000 - t) / 60); return m < 1 ? 'just now' : m < 60 ? `${m} min ago` : m < 1440 ? `${Math.round(m / 60)} h ago` : `${Math.round(m / 1440)} d ago`; };

async function api(path, body) {
  const opt = body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) };
  const r = await fetch(path, opt);
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.error || `${r.status} ${r.statusText}`);
  return d;
}
const post = (p, b = {}) => api(p, b);

function toast(msg, bad = false) {
  const t = document.createElement('div');
  t.className = 'toast';
  if (bad) t.style.background = 'var(--bad)';
  t.innerHTML = ic(bad ? 'x' : 'check', 16, 2.4) + esc(msg);
  $('toasts').appendChild(t);
  setTimeout(() => t.remove(), bad ? 6000 : 2600);
}
const fail = e => toast(e.message || String(e), true);

/* ------------------------------------------------------------ shell */
const NAV = [['home', 'Home', 'home'], ['grade', 'Grade a batch', 'scan'], ['review', 'Review', 'review'], ['students', 'Students', 'users'],
  ['worksheets', 'Worksheets', 'folder'], ['insights', 'Insights', 'chart'], ['devices', 'Devices & settings', 'settings']];

async function refreshStatus() {
  try {
    const [st, rb] = await Promise.all([api('/api/status'), api('/api/batches?limit=6')]);
    S.status = st; S.recent = rb.batches;
  } catch (e) { fail(e); }
}

function renderShell() {
  const st = S.status || {}; const k = st.kpis || {}; const set = st.settings || {}; const dev = st.device || {};
  $('sidebar').innerHTML = `
  <div class="brand"><div class="logo">${ic('check', 17, 2.4)}</div><b>Kumark</b></div>
  <button class="new-btn" data-act="newBatch">${ic('plus', 17)} New grading batch <kbd>N</kbd></button>
  <nav class="nav">${NAV.map(([v, l, i]) => `<button class="${S.view === v ? 'on' : ''}" data-act="nav" data-arg="${v}">${ic(i)} ${l}${v === 'review' && k.pending_review ? `<span class="badge">${k.pending_review}</span>` : ''}</button>`).join('')}</nav>
  <div class="side-h">Recent batches</div>
  <div class="recent">${(S.recent || []).map(b => `<button data-act="openBatch" data-arg="${b.id}">${esc(b.display_name)} · ${esc(b.level)} ${b.first_sheet}–${b.first_sheet + b.count - 1}<small>${STATUS[b.status]?.[0] || b.status}</small></button>`).join('') || '<div class="faint" style="padding:6px 10px;font-size:12.5px">No batches yet</div>'}</div>
  <div class="side-foot">
    <button class="dev-pill" data-act="nav" data-arg="devices"><span class="dot ${dev.ok ? '' : 'warn'}"></span><div><b style="font-weight:500">DCP-L2550DW</b><div class="muted" style="font-size:11.5px">${set.device_mode === 'simulated' ? 'Simulated devices' : esc(dev.message || '')}</div></div></button>
    <div class="me"><span class="av" style="--h:250">${ic('building', 15)}</span><div style="line-height:1.25"><b style="font-weight:500">${esc(set.centre_name || 'Kumark station')}</b><div class="faint" style="font-size:12px">AI: ${set.demo_mode ? 'demo (offline)' : esc(set.ai_provider || '')}</div></div></div>
  </div>`;
  const label = (NAV.find(n => n[0] === S.view) || [, ''])[1];
  $('topbar').innerHTML = `
   <button class="icon-btn menu-btn" data-act="menu" aria-label="Menu">${ic('menu')}</button>
   <div class="crumb"><span>${esc(set.centre_name || '')} /</span>${label}</div>
   <div style="flex:1"></div>
   <div class="top-r">
     ${set.device_mode === 'simulated' ? '<span class="tag">Simulated devices</span>' : ''}
     ${set.demo_mode ? '<span class="tag">Demo mode</span>' : ''}
     <button class="icon-btn" data-act="theme" aria-label="Theme">${ic(document.documentElement.dataset.theme === 'dark' ? 'sun' : 'moon')}</button>
   </div>`;
}

function stopPoll() { if (S.poll) { clearTimeout(S.poll); S.poll = null; } }

async function go(view, keep) {
  stopPoll();
  S.view = view;
  closeAll();
  if (!keep) main.scrollTop = 0;
  await refreshStatus();
  renderShell();
  try { await V[view](); } catch (e) { main.innerHTML = `<div class="page"><div class="err">${esc(e.message)}</div></div>`; }
}
const page = html => { main.innerHTML = `<div class="page">${html}</div>`; };

/* ------------------------------------------------------------ views */
const V = {};

V.home = async () => {
  const st = S.status; const k = st.kpis; const set = st.settings; const dev = st.device;
  S.students = (await api('/api/students')).students;
  const cal = st.calibration || {};
  const calTxt = cal.a ? `X ${cal.a.dx_mm > 0 ? '+' : ''}${cal.a.dx_mm} · Y ${cal.a.dy_mm > 0 ? '+' : ''}${cal.a.dy_mm} mm` : 'Not calibrated yet';
  const hour = new Date().getHours();
  page(`
  ${st.templates === 0 ? `<div class="note" style="display:flex;align-items:center;gap:12px;justify-content:space-between"><span>No worksheets are set up yet. Install the sample sheets to try the whole flow, or add real blank sheets on the Worksheets screen.</span><button class="btn btn-dark" data-act="installSamples">Install sample sheets</button></div>` : ''}
  <section class="hero">
    <div class="eyebrow"><span class="dot ${dev.ok ? '' : 'warn'}"></span> ${set.device_mode === 'simulated' ? 'Simulated printer and scanner' : esc(dev.message)}</div>
    <h1 class="serif">Good ${hour < 12 ? 'morning' : hour < 18 ? 'afternoon' : 'evening'}</h1>
    <p class="sub">${k.pending_review ? `${k.pending_review} answer${k.pending_review > 1 ? 's' : ''} need a quick look.` : 'Nothing waiting for review.'}</p>
    <div class="composer">
      <div class="composer-row">${ic('search', 19)}<input id="homeSearch" placeholder="Who are you grading? Type a student's name and press Enter" autocomplete="off"></div>
      <div class="composer-foot">
        <div class="chips">${S.students.slice(0, 5).map(s => `<button class="chip" data-act="newBatch" data-arg="${s.id}">${avatar(s.display_name, 'sm')}${esc(s.display_name)} · ${esc(s.level)} ${s.next_sheet}</button>`).join('') || '<span class="faint" style="font-size:13px">Add students on the Students screen</span>'}</div>
        <button class="send" data-act="newBatch" aria-label="Start batch">${ic('arrowUp', 18, 2.2)}</button>
      </div>
    </div>
  </section>
  <section class="kpis">
    ${kpi('sparkle', 'Auto-graded answers', pct(k.auto_rate), 'Sent to review: ' + (k.auto_rate == null ? '—' : pct(1 - k.auto_rate)), (k.auto_rate || 0) * 100, 'accent')}
    ${kpi('target', 'Tutor agreement with AI', k.override_rate == null ? '—' : pct(1 - k.override_rate), `${k.reviewed || 0} answers reviewed`, k.override_rate == null ? 0 : (1 - k.override_rate) * 100, 'ok')}
    ${kpi('file', 'Sheet sides marked', k.sheets_marked || 0, `${k.batches_this_week || 0} batches this week`, Math.min(100, (k.sheets_marked || 0)), '')}
    ${kpi('clock', 'Marking time saved', k.time_saved == null ? '—' : pct(k.time_saved), k.manual_minutes_per_sheet ? `vs ${k.manual_minutes_per_sheet} min/side by hand` : 'Set the manual baseline in Insights', (k.time_saved || 0) * 100, 'ok')}
  </section>
  <section class="grid-2">
    <div class="card">
      <div class="card-h"><h3>Recent batches</h3><button class="btn btn-ghost" data-act="nav" data-arg="insights">Insights ${ic('chevR', 15)}</button></div>
      ${S.recent.length ? `<table class="tbl"><thead><tr><th>Student</th><th>Sheets</th><th>Status</th><th>When</th></tr></thead><tbody>
      ${S.recent.map(b => `<tr data-act="openBatch" data-arg="${b.id}"><td><div class="who">${avatar(b.display_name)}<div>${esc(b.display_name)}</div></div></td><td>${esc(b.level)} ${b.first_sheet}–${b.first_sheet + b.count - 1}</td><td>${statusPill(b.status)}</td><td class="muted">${ago(b.started_at)}</td></tr>`).join('')}
      </tbody></table>` : '<div class="empty">No batches yet. Start one above.</div>'}
    </div>
    <div class="card">
      <div class="card-h"><h3>Printer</h3><span class="pill ${dev.ok ? 'ok' : 'warn'}">${dev.ok ? 'Ready' : 'Check'}</span></div>
      <div style="padding:6px 20px 8px">
        <div class="kv"><span>Model</span><span>Brother DCP-L2550DW</span></div>
        <div class="kv"><span>Mode</span><span>${set.device_mode === 'simulated' ? 'Simulated' : 'USB (NAPS2 + SumatraPDF)'}</span></div>
        <div class="kv"><span>Printer name</span><span>${esc(set.printer_name)}</span></div>
        <div class="kv"><span>Calibration</span><span>${calTxt}</span></div>
      </div>
      <div class="row" style="padding:12px 20px 20px"><button class="btn btn-line w100" data-act="nav" data-arg="devices">${ic('grid', 16)} Calibrate</button><button class="btn btn-dark w100" data-act="newBatch">${ic('scan', 16)} Start</button></div>
    </div>
  </section>`);
  const i = $('homeSearch');
  i.addEventListener('keydown', e => {
    if (e.key !== 'Enter') return;
    const m = S.students.find(s => s.display_name.toLowerCase().includes(i.value.toLowerCase().trim()));
    m ? startNew(m.id) : toast(`No student matches "${i.value}"`, true);
  });
};
function kpi(icon, label, num, foot, p, cls) {
  return `<div class="card kpi"><div class="lbl">${ic(icon, 15)} ${label}</div><div class="num">${num}</div><div class="bar ${cls}"><i style="width:${Math.max(0, Math.min(100, p))}%"></i></div><div class="foot"><span>${foot}</span></div></div>`;
}

/* ---- grade flow ---- */
const STEPS = ['Student & sheets', 'Scan fronts', 'Scan backs', 'AI grading', 'Print marks'];
async function startNew(studentId) {
  S.batch = null; S.step = 1;
  S.flow = { studentId: studentId ? +studentId : null, count: 10, sides: 2, level: null, first: null };
  await go('grade');
}
async function openBatch(id) {
  S.batch = await api(`/api/batches/${id}`);
  const st = S.batch.status;
  S.step = st === 'setup' ? 2 : st === 'scanning' ? 2 : st === 'scanned_a' ? (S.batch.sides === 2 ? 3 : 4) : st === 'scanned_b' ? 4
    : ['grading', 'review', 'ready_to_print'].includes(st) ? 4 : st === 'printing' ? 5 : st === 'done' ? 6 : 1;
  if (st === 'scanned_a' && S.batch.sides === 2) S.step = 2;
  await go('grade');
}

V.grade = async () => {
  if (S.step === 1 || !S.batch) return gradeStep1();
  const b = S.batch;
  const stepper = `<div class="stepper">${STEPS.map((t, i) => {
    const n = i + 1, c = n < S.step ? 'done' : n === S.step ? 'on' : '';
    const skip = b.sides === 1 && n === 3;
    return `${i ? `<div class="st-line ${n <= S.step ? 'done' : ''}"></div>` : ''}<div class="st ${c}" style="${skip ? 'opacity:.4' : ''}"><span class="n">${n < S.step ? ic('check', 14, 2.5) : n}</span>${t}</div>`;
  }).join('')}</div>`;
  const head = `<div class="page-h"><div><h2 class="serif">${esc(b.student.display_name)} · ${esc(b.level)} ${b.first_sheet}–${b.first_sheet + b.count - 1}</h2><p>Batch ${b.id} · ${b.sides === 2 ? 'double-sided' : 'single-sided'} · ${statusPill(b.status)}</p></div>${S.step < 6 && b.status !== 'done' ? `<button class="btn btn-line" data-act="cancelBatch">${ic('x', 15)} Cancel batch</button>` : ''}</div>`;
  const err = b.error ? `<div class="err">${esc(b.error)}</div>` : '';
  let body = '';
  if (S.step === 2 || S.step === 3) body = await stepScan(b, S.step === 2 ? 'a' : 'b');
  else if (S.step === 4) body = await stepGrade(b);
  else if (S.step === 5) body = await stepPrint(b);
  else body = stepDone(b);
  page(head + (S.step < 6 ? stepper : '') + err + body);
  if (b.running || ['scanning', 'grading', 'printing'].includes(b.status)) {
    S.poll = setTimeout(async () => {
      if (S.view !== 'grade' || !S.batch || S.batch.id !== b.id) return;
      try {
        S.batch = await api(`/api/batches/${b.id}`);
        if (S.batch.status === 'done' && S.step === 5) S.step = 6;
        await refreshStatus(); renderShell(); await V.grade();
      } catch (e) { fail(e); }
    }, 800);
  }
};

async function gradeStep1() {
  S.students = (await api('/api/students')).students;
  const f = S.flow || (S.flow = { studentId: null, count: 10, sides: 2 });
  if (!f.studentId && S.students[0]) f.studentId = S.students[0].id;
  const s = S.students.find(x => x.id === f.studentId);
  if (s && (f.level == null || f._sid !== s.id)) { f.level = s.level; f.first = s.next_sheet; f._sid = s.id; }
  page(`<div class="page-h"><div><h2 class="serif">Grade a batch</h2><p>One student at a time keeps every mark on the right sheet.</p></div></div>
  <div class="flow-grid">
    <div class="card pad">
      <div class="field" style="margin-bottom:10px"><label>Student</label></div>
      ${S.students.length ? `<div style="display:flex;flex-direction:column;gap:4px;max-height:300px;overflow-y:auto;margin:-6px -8px 18px">
        ${S.students.map(x => `<button class="pick ${x.id === f.studentId ? 'on' : ''}" data-act="pickStudent" data-arg="${x.id}">${avatar(x.display_name)}<div><b style="font-weight:500">${esc(x.display_name)}</b><div class="faint" style="font-size:12px">Next sheet ${esc(x.level)} ${x.next_sheet}</div></div><span class="radio"></span></button>`).join('')}
      </div>` : `<div class="note">No students yet. <button class="btn btn-line" data-act="addStudent">Add a student</button></div>`}
      <div class="form-grid">
        <div class="field"><label>Level</label><input class="input" id="fLevel" value="${esc(f.level || '')}"></div>
        <div class="field"><label>First sheet number</label><input class="input" id="fFirst" type="number" min="1" value="${f.first || 1}"></div>
        <div class="field"><label>Number of sheets</label><div class="seg">${[5, 10, 20].map(n => `<button class="${f.count === n ? 'on' : ''}" data-act="fCount" data-arg="${n}">${n}</button>`).join('')}</div></div>
        <div class="field"><label>Sheet sides</label><div class="seg"><button class="${f.sides === 2 ? 'on' : ''}" data-act="fSides" data-arg="2">Double-sided</button><button class="${f.sides === 1 ? 'on' : ''}" data-act="fSides" data-arg="1">Single</button></div></div>
      </div>
    </div>
    <aside class="card">
      <div class="sum-top">${s ? avatar(s.display_name, 'lg') : ''}<div><b>${s ? esc(s.display_name) : 'Pick a student'}</b><span class="muted">${s ? esc(s.grade || '') : ''}</span></div></div>
      <div style="padding:6px 20px 4px">
        <div class="kv"><span>Worksheets</span><span>Math · ${esc(f.level || '')} ${f.first}–${(+f.first || 0) + f.count - 1}</span></div>
        <div class="kv"><span>Pages to scan</span><span>${f.count * f.sides} (${f.sides} pass${f.sides > 1 ? 'es' : ''})</span></div>
        <div class="kv"><span>Printer</span><span>${S.status.device.ok ? 'Ready' : 'Check Devices'}</span></div>
      </div>
      <div style="padding:14px 20px 20px"><button class="btn btn-dark btn-lg w100" data-act="createBatch" ${s ? '' : 'disabled'}>Continue to scanning ${ic('arrowR', 17)}</button></div>
    </aside>
  </div>`);
}

async function stepScan(b, side) {
  const expected = side === 'a' ? b.expected_a : b.expected_b;
  const pages = b.pages.filter(p => p.side === side);
  const scanning = b.status === 'scanning' && S.scanSide === side;
  const done = pages.length > 0 && !scanning;
  const matched = pages.filter(p => p.sheet_id && p.status !== 'failed');
  const rows = done ? pages.map(p => `<div class="page-row">${p.sheet_id && p.status !== 'failed' ? `<img src="/api/pages/${p.id}/preview.png?marks=0" alt="">` : `<span class="thumb" style="width:54px">?</span>`}
      <div style="flex:1"><b style="font-weight:500">${p.sheet_id ? disp(p.sheet_id) : 'Not recognised'}</b><div class="faint" style="font-size:12px">Feed position ${p.scan_index + 1}${p.match_score != null ? ` · match ${Math.round(p.match_score * 100)}%` : ''}</div></div>
      ${p.status === 'failed' ? '<span class="pill bad">Failed</span>' : p.status === 'low_match' ? '<span class="pill warn">Check</span>' : '<span class="pill ok">OK</span>'}</div>`).join('') : '';
  const next = side === 'a' && b.sides === 2 ? 'Next: scan the backs' : 'Grade with AI';
  return `<div class="flow-grid">
    <div class="card pad">
      <div class="pill ${done ? 'ok' : 'neutral'}">${side === 'a' ? `Pass 1 of ${b.sides}` : 'Pass 2 of 2'}</div>
      <p class="instr serif">${done ? (side === 'a' ? 'Fronts scanned.' : 'Backs scanned and paired with their fronts.') : side === 'b' ? 'Take the stack from the output tray, flip it over, and load it again. Keep the order.' : `Load ${b.count} sheets face-up in the document feeder, top edge first.`}</p>
      <p class="muted" style="margin:0 0 16px">${done ? `${matched.length} of ${expected.length} sheets recognised.` : 'Remove staples and flatten folded corners first. Only this student\'s sheets.'}</p>
      ${scanning ? `<div class="row between" style="font-size:13px;margin-bottom:8px"><span class="muted"><span class="spin"></span> ${esc(b.message)}</span></div><div class="bar"><i style="width:${(b.progress || 0) * 100}%"></i></div>` : ''}
      <div class="row" style="margin-top:18px;flex-wrap:wrap">
        ${done ? `<button class="btn btn-line" data-act="scan" data-arg="${side}">${ic('refresh', 16)} Scan again</button><button class="btn btn-dark btn-lg" style="flex:1" data-act="scanContinue" data-arg="${side}" ${matched.length ? '' : 'disabled'}>${next} ${ic('arrowR', 17)}</button>`
          : `<button class="btn btn-dark btn-lg w100" data-act="scan" data-arg="${side}" ${scanning ? 'disabled' : ''}>${ic(side === 'b' ? 'flip' : 'scan', 17)} ${scanning ? 'Scanning…' : side === 'b' ? 'Scan the backs' : 'Start scanning fronts'}</button>`}
      </div>
      ${scanning ? '' : `<p class="faint" style="font-size:12px;margin:14px 0 0">Scanner not cooperating? <label style="text-decoration:underline;cursor:pointer">upload page images instead<input type="file" accept="image/*" multiple hidden data-upload="${side}"></label></p>`}
    </div>
    <div class="card"><div class="card-h"><h3>Scanned pages</h3><span class="muted" style="font-size:12.5px">expected ${expected.length}</span></div>
      <div class="page-list">${rows || `<div class="empty">${scanning ? '<span class="spin"></span>' : 'Nothing scanned yet'}</div>`}</div></div>
  </div>`;
}

async function stepGrade(b) {
  const grading = b.status === 'grading';
  const items = grading ? [] : (await api('/api/review')).items.filter(i => i.batch_id === b.id);
  const pages = b.pages.filter(p => p.sheet_id && p.status !== 'failed').sort((x, y) => (x.sheet_id > y.sheet_id ? 1 : -1));
  const list = pages.map(p => `<div class="gr-row"><b style="font-weight:500">${disp(p.sheet_id)}</b><div class="bar ${p.score != null ? 'ok' : ''}"><i style="width:${grading ? 0 : 100}%"></i></div><div style="text-align:right">${grading ? '<span class="faint" style="font-size:12px">Queued</span>' : p.score != null ? scorePill(p.score) : '<span class="pill accent">to check</span>'}</div></div>`).join('');
  const flagged = items.map(it => `
    <div class="card" style="margin-top:14px">
      <div class="card-h"><h3>${disp(it.sheet_id)} · Question ${it.question_no}</h3><span class="pill accent">${Math.round((it.confidence || 0) * 100)}% sure</span></div>
      <div class="pad">
        <img class="crop-img" src="/api/answers/${it.id}/crop.png" alt="answer">
        <div class="kv" style="margin-top:12px"><span>AI read</span><b>${esc(it.read_text || '(nothing)')}</b></div>
        <div class="kv"><span>Answer key</span><b>${esc(it.key_text)}</b></div>
        <div class="kv"><span>Why it's here</span><span>${esc(it.review_reason)}</span></div>
        <div class="row" style="margin-top:12px"><button class="btn btn-ok btn-lg w100" data-act="decide" data-arg="${it.id}|correct">${ic('check', 17, 2.2)} Correct</button><button class="btn btn-bad btn-lg w100" data-act="decide" data-arg="${it.id}|wrong">${ic('x', 17, 2.2)} Wrong</button></div>
      </div>
    </div>`).join('');
  const ready = b.status === 'ready_to_print';
  return `<div class="flow-grid">
    <div>
      <div class="card"><div class="card-h"><h3>${grading ? 'Grading with AI' : 'Grading complete'}</h3><span class="muted" style="font-size:12.5px">${grading ? esc(b.message) : `${b.answers.auto} of ${b.answers.total} auto-graded · ${b.answers.pending} to check`}</span></div>
        ${grading ? `<div class="pad"><div class="bar"><i style="width:${(b.progress || 0) * 100}%"></i></div></div>` : list}</div>
      ${flagged}
    </div>
    <aside class="card pad">
      <p class="instr serif" style="margin-top:0">${grading ? 'Reading answers…' : ready ? 'Every answer is graded.' : `${b.answers.pending} answer${b.answers.pending !== 1 ? 's' : ''} need you.`}</p>
      <p class="muted">${grading ? 'Each answer box is read by AI, then checked against the answer key.' : ready ? 'Next, print the marks onto the same sheets.' : 'Look at each flagged answer and tap Correct or Wrong.'}</p>
      <button class="btn btn-dark btn-lg w100" data-act="toPrint" ${ready ? '' : 'disabled'}>Continue to printing ${ic('arrowR', 17)}</button>
      ${!grading ? `<button class="btn btn-ghost w100" style="margin-top:8px" data-act="regrade">${ic('refresh', 15)} Grade again</button>` : ''}
    </aside>
  </div>`;
}

async function stepPrint(b) {
  const set = S.status.settings;
  if (!S.printOrder.length || S.printOrder._bid !== b.id) {
    S.printOrder = (await api(`/api/batches/${b.id}/preview-order`)).pages.filter(Boolean);
    S.printOrder._bid = b.id; S.printPage = 0;
  }
  const p = S.printOrder[S.printPage];
  const printing = b.status === 'printing';
  return `<div class="flow-grid">
    <div class="card pad">
      <p class="instr serif" style="margin-top:0">Put the stack in the paper tray as your calibration showed: written side down, top edge toward the back.</p>
      <p class="muted">Kumark orders the pages to match the stack (${esc(set.print_stack_order)} order).</p>
      <div class="kv"><span>2-sided printing</span><span>${set.duplex_print && b.sides === 2 ? 'On (' + esc(set.duplex_edge) + ')' : 'Off'}</span></div>
      <div class="kv"><span>Scale</span><span>100%, locked</span></div>
      ${printing ? `<div class="row" style="margin:14px 0 8px;font-size:13px"><span class="spin"></span><span class="muted">${esc(b.message)}</span></div>` : ''}
      <button class="btn btn-dark btn-lg w100" style="margin-top:16px" data-act="print" ${printing ? 'disabled' : ''}>${ic('printer', 17)} ${printing ? 'Printing…' : `Print marks on ${b.count} sheets`}</button>
      ${b.status === 'done' ? `<a class="btn btn-ghost w100" style="margin-top:8px" href="/api/batches/${b.id}/pdf" target="_blank">Open the marks PDF</a>` : ''}
    </div>
    <div class="card">
      <div class="card-h"><h3>Print preview</h3><div class="row" style="gap:6px"><button class="icon-btn" data-act="pp" data-arg="-1">${ic('chevL')}</button><span class="muted" style="font-size:12.5px;min-width:70px;text-align:center">${p ? disp(p.sheet_id) : ''}</span><button class="icon-btn" data-act="pp" data-arg="1">${ic('chevR')}</button></div></div>
      <div class="pad"><div class="sheet-wrap" style="padding:14px">${p ? `<img class="preview-img" src="/api/pages/${p.id}/preview.png?marks=1" alt="">` : 'No pages'}</div>
      <p class="faint" style="font-size:12px;margin:10px 0 0">Marks shown in red here. The printer prints them in black.</p></div>
    </div>
  </div>`;
}

function stepDone(b) {
  const secs = Math.max(0, Math.round((b.finished_at || Date.now() / 1000) - b.started_at));
  return `<div class="card done-hero">
    <div class="big-check">${ic('check', 34, 2.4)}</div>
    <h2 class="serif">${esc(b.student.display_name)}'s batch is done</h2>
    <p class="muted">${esc(b.level)} ${b.first_sheet}–${b.first_sheet + b.count - 1} graded and printed.</p>
    <div class="stats3"><div><b>${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, '0')}</b><span>Total time</span></div><div><b>${b.answers.auto}/${b.answers.total}</b><span>Answers auto-graded</span></div><div><b>${b.pages.filter(p => p.score != null).length}</b><span>Sides scored</span></div></div>
    <div class="row" style="justify-content:center;flex-wrap:wrap"><button class="btn btn-line btn-lg" data-act="openStudent" data-arg="${b.student_id}">View progress</button><a class="btn btn-line btn-lg" href="/api/batches/${b.id}/pdf" target="_blank">Marks PDF</a><button class="btn btn-dark btn-lg" data-act="newBatch">Next student ${ic('arrowR', 17)}</button></div>
  </div>`;
}

/* ---- review ---- */
V.review = async () => {
  const r = await api('/api/review');
  S.review = r.items;
  if (!S.review.length) {
    return page(`<div class="page-h"><div><h2 class="serif">Review</h2><p>Answers the AI wasn't sure about land here.</p></div></div><div class="card empty"><div class="big-check" style="width:56px;height:56px">${ic('check', 26, 2.4)}</div><h3 style="margin:0 0 4px">All caught up</h3><p style="margin:0 0 16px">Every answer has been graded.</p><button class="btn btn-dark" data-act="newBatch">Start a new batch</button></div>`);
  }
  S.rIdx = Math.min(S.rIdx, S.review.length - 1);
  const it = S.review[S.rIdx];
  page(`<div class="page-h"><div><h2 class="serif">Review</h2><p>${S.review.length} answer${S.review.length > 1 ? 's' : ''} below the ${Math.round(r.threshold * 100)}% confidence threshold or unclear. Press <kbd>C</kbd> for correct, <kbd>W</kbd> for wrong.</p></div></div>
  <div class="review-grid">
    <div class="card" style="overflow:hidden">
      <div class="card-h"><h3>Queue</h3><span class="badge">${S.review.length}</span></div>
      ${S.review.map((x, i) => `<button class="q-item ${i === S.rIdx ? 'on' : ''}" data-act="rPick" data-arg="${i}"><img src="/api/answers/${x.id}/crop.png" style="width:56px;height:40px;object-fit:contain;border:1px solid var(--line);border-radius:8px;background:#fff" alt=""><div style="flex:1;min-width:0"><b style="font-weight:500;font-size:13px">${esc(x.display_name)}</b><div class="faint" style="font-size:12px">${disp(x.sheet_id)} · Q${x.question_no}</div><div class="conf"><span class="bar accent"><i style="width:${Math.round((x.confidence || 0) * 100)}%"></i></span>${Math.round((x.confidence || 0) * 100)}%</div></div></button>`).join('')}
    </div>
    <div class="card">
      <div class="card-h"><h3>${disp(it.sheet_id)} · ${esc(it.display_name)}</h3><button class="btn btn-ghost" data-act="openBatch" data-arg="${it.batch_id}">Open batch</button></div>
      <div class="pad"><div class="sheet-wrap"><img class="preview-img" src="/api/pages/${it.page_id}/preview.png?marks=0&q=${it.question_no}" alt=""></div></div>
    </div>
    <div class="card">
      <div class="card-h"><h3>Question ${it.question_no}</h3><span class="pill accent">${Math.round((it.confidence || 0) * 100)}% sure</span></div>
      <div class="pad">
        <img class="crop-img" src="/api/answers/${it.id}/crop.png" alt="answer">
        <div style="margin:14px 0 4px">
          <div class="kv"><span>AI read</span><b>${esc(it.read_text || '(nothing)')}</b></div>
          <div class="kv"><span>Answer key</span><b>${esc(it.key_text)}</b></div>
          <div class="kv"><span>Why it's here</span><span style="text-align:right">${esc(it.review_reason)}</span></div>
        </div>
        <div class="field" style="margin-top:10px"><label>What the student wrote (optional fix)</label><input class="input" id="fixText" value="${esc(it.read_text || '')}"></div>
        <div class="stack" style="gap:10px;margin-top:14px">
          <button class="btn btn-ok btn-lg w100" data-act="decide" data-arg="${it.id}|correct">${ic('check', 17, 2.2)} Correct</button>
          <button class="btn btn-bad btn-lg w100" data-act="decide" data-arg="${it.id}|wrong">${ic('x', 17, 2.2)} Wrong</button>
        </div>
      </div>
    </div>
  </div>`);
};

/* ---- students ---- */
V.students = async () => {
  S.students = (await api('/api/students')).students;
  page(`<div class="page-h"><div><h2 class="serif">Students</h2><p>${S.students.length} students. First name and last initial only.</p></div><button class="btn btn-dark" data-act="addStudent">${ic('plus', 16)} Add student</button></div>
  <div class="card"><div class="toolbar"><div class="search-in">${ic('search', 16)}<input id="stuSearch" placeholder="Search students" value="${esc(S.q)}"></div></div>
  <table class="tbl"><thead><tr><th>Student</th><th>Next sheet</th><th>Last scores</th><th></th></tr></thead><tbody id="stuBody">${studentRows()}</tbody></table></div>`);
  $('stuSearch').addEventListener('input', e => { S.q = e.target.value; $('stuBody').innerHTML = studentRows(); });
};
function spark(vals) {
  if (!vals || vals.length < 2) return vals && vals.length ? scorePill(vals[0]) : '<span class="faint">—</span>';
  const w = 96, h = 26, st = w / (vals.length - 1);
  const pts = vals.map((v, i) => `${(i * st).toFixed(1)},${(h - 3 - (Math.max(50, v) - 50) / 50 * (h - 6)).toFixed(1)}`).join(' ');
  const col = vals.at(-1) >= vals.at(-2) ? 'var(--ok)' : 'var(--bad)';
  return `<svg width="${w}" height="${h}" fill="none"><polyline points="${pts}" stroke="${col}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
}
function studentRows() {
  const q = S.q.toLowerCase();
  const list = S.students.filter(s => s.display_name.toLowerCase().includes(q));
  if (!list.length) return `<tr><td colspan="4" class="empty">No students${q ? ' match' : ' yet'}.</td></tr>`;
  return list.map(s => `<tr data-act="openStudent" data-arg="${s.id}"><td><div class="who">${avatar(s.display_name)}<div>${esc(s.display_name)}<small>${esc(s.grade || '')}</small></div></div></td><td>${esc(s.subject)} · ${esc(s.level)} ${s.next_sheet}</td><td>${spark(s.recent_scores)}</td><td style="text-align:right"><button class="btn btn-line" data-act="newBatch" data-arg="${s.id}">Grade</button></td></tr>`).join('');
}
async function openStudent(id) {
  const s = await api(`/api/students/${id}`);
  $('drawer').innerHTML = `
   <div class="drawer-h">${avatar(s.display_name, 'lg')}<div style="flex:1"><b style="font-size:18px">${esc(s.display_name)}</b><div class="muted">${esc(s.grade || '')} · ${esc(s.subject)} Level ${esc(s.level)}</div></div><button class="icon-btn" data-act="closeAll">${ic('x')}</button></div>
   <div class="drawer-b">
     <div class="form-grid" style="margin-bottom:18px">
       <div class="field"><label>Level</label><input class="input" id="sLevel" value="${esc(s.level)}"></div>
       <div class="field"><label>Next sheet</label><input class="input" id="sNext" type="number" value="${s.next_sheet}"></div>
       <div class="field full"><button class="btn btn-line" data-act="saveStudent" data-arg="${s.id}">Save changes</button></div>
     </div>
     <div class="section-h">Recent sheet sides</div>
     <div class="card" style="box-shadow:none;margin-bottom:18px">${s.sheets.length ? s.sheets.slice(0, 12).map(x => `<div class="list-row"><b style="font-weight:500;flex:1">${disp(x.sheet_id)}</b>${scorePill(x.score)}</div>`).join('') : '<div class="empty">No graded sheets yet</div>'}</div>
     <div class="section-h">Recent mistakes</div>
     <div class="card" style="box-shadow:none;margin-bottom:18px">${s.often_wrong.length ? s.often_wrong.map(x => `<div class="list-row"><span style="flex:1">${disp(x.sheet_id)} · Q${x.question_no}</span><span class="muted">wrote ${esc(x.read_text || '—')}, key ${esc(x.key_text)}</span></div>`).join('') : '<div class="empty">None recorded</div>'}</div>
     <button class="btn btn-dark btn-lg w100" data-act="newBatch" data-arg="${s.id}">${ic('scan', 17)} Grade a batch for ${esc(s.display_name)}</button>
   </div>`;
  openDrawer();
}
function addStudentModal() {
  openModal(`<h3 style="margin:0 0 14px">Add a student</h3>
   <div class="form-grid">
     <div class="field full"><label>Name (first name + last initial)</label><input class="input" id="nName" placeholder="Maya P."></div>
     <div class="field"><label>Level</label><input class="input" id="nLevel" placeholder="C"></div>
     <div class="field"><label>Next sheet number</label><input class="input" id="nNext" type="number" value="1"></div>
     <div class="field full"><label>Grade (optional)</label><input class="input" id="nGrade" placeholder="Grade 3"></div>
   </div>
   <div class="row" style="margin-top:16px;justify-content:flex-end"><button class="btn btn-ghost" data-act="closeAll">Cancel</button><button class="btn btn-dark" data-act="createStudent">Add student</button></div>`);
  setTimeout(() => $('nName').focus(), 50);
}

/* ---- worksheets ---- */
V.worksheets = async () => {
  const all = (await api('/api/templates')).templates;
  const levels = [...new Set(all.map(t => t.level))].sort();
  if (!S.level || !levels.includes(S.level)) S.level = levels[0] || null;
  const inLevel = all.filter(t => t.level === S.level);
  page(`<div class="page-h"><div><h2 class="serif">Worksheets</h2><p>Each sheet side needs a blank template, answer boxes and an answer key before it can be graded.</p></div>
    <div class="row" style="flex-wrap:wrap"><button class="btn btn-line" data-act="importKeys">Import answer keys</button><button class="btn btn-line" data-act="uploadBlank">${ic('upload', 16)} Upload blank image</button><button class="btn btn-dark" data-act="scanBlanks">${ic('scan', 16)} Scan blank sheets</button></div></div>
  ${all.length ? `<div class="section-h">Levels</div>
  <div class="folders">${levels.map(l => { const ts = all.filter(t => t.level === l); const r = ts.filter(t => t.key_ready).length; return `<button class="folder ${l === S.level ? 'on' : ''}" data-act="level" data-arg="${esc(l)}"><span class="fi">${ic('folder', 18)}</span><div><b>Level ${esc(l)}</b><div class="faint" style="font-size:12px">${r} of ${ts.length} ready</div></div><div class="bar ${r === ts.length ? 'ok' : ''}"><i style="width:${r / ts.length * 100}%"></i></div></button>`; }).join('')}</div>
  <div class="section-h"><span>Level ${esc(S.level)} · ${inLevel.length} sheet sides</span></div>
  <div class="files">${inLevel.map(t => `<button class="file" data-act="openTemplate" data-arg="${esc(t.sheet_id)}"><div class="prev"><img src="/api/templates/${encodeURIComponent(t.sheet_id)}/blank.png?scale=0.12" style="width:78%;align-self:flex-start;box-shadow:0 1px 4px rgba(0,0,0,.1);border-radius:3px" loading="lazy" alt=""></div><div class="meta"><b>${disp(t.sheet_id)}</b>${t.key_ready ? `<span class="pill ok">${ic('check', 11, 2.6)} Ready</span>` : `<span class="pill warn">${t.questions ? 'Needs key' : 'Needs boxes'}</span>`}</div></button>`).join('')}</div>`
    : `<div class="card empty"><p>No worksheets yet.</p><div class="row" style="justify-content:center"><button class="btn btn-line" data-act="installSamples">Install sample sheets</button><button class="btn btn-dark" data-act="scanBlanks">Scan blank sheets</button></div></div>`}`);
};

async function openTemplate(sid) {
  const d = await api(`/api/templates/${encodeURIComponent(sid)}`);
  const all = (await api('/api/templates')).templates;
  S.tpl = { sid, t: d.template, key: d.key, mode: 'box', others: all.filter(x => x.sheet_id !== sid && x.questions > 0) };
  renderTemplate();
  openDrawer(true);
}
function renderTemplate() {
  const { sid, t, key, mode, others } = S.tpl;
  $('drawer').innerHTML = `
   <div class="drawer-h"><span class="fi" style="width:44px;height:44px;border-radius:12px;background:var(--accent-soft);color:var(--accent);display:grid;place-items:center">${ic('file', 20)}</span><div style="flex:1"><b style="font-size:18px">${disp(sid)}</b><div class="muted">${t.regions.length} answer boxes · ${esc(t.title || '')}</div></div><button class="icon-btn" data-act="closeAll">${ic('x')}</button></div>
   <div class="drawer-b">
     <div class="row" style="margin-bottom:10px;flex-wrap:wrap">
       <div class="seg"><button class="${mode === 'box' ? 'on' : ''}" data-act="tMode" data-arg="box">Draw answer boxes</button><button class="${mode === 'score' ? 'on' : ''}" data-act="tMode" data-arg="score">Place score</button></div>
       ${others.length ? `<select class="input" id="copyFrom" style="width:auto"><option value="">Copy boxes from…</option>${others.map(o => `<option value="${esc(o.sheet_id)}">${disp(o.sheet_id)}</option>`).join('')}</select>` : ''}
     </div>
     <p class="faint" style="font-size:12px;margin:0 0 10px">${mode === 'box' ? 'Drag a box over each answer space, in question order. Click × to remove one.' : 'Click where the score should be printed.'}</p>
     <div class="editor" id="editor"><img id="tImg" src="/api/templates/${encodeURIComponent(sid)}/blank.png?scale=0.4" alt="" draggable="false"></div>
     <div class="section-h" style="margin-top:18px">Answer key</div>
     <div class="key-grid">${t.regions.map(r => `<div class="field"><label>Q${r.q}</label><input class="input" style="text-align:center" data-key="${r.q}" value="${esc(key.answers[String(r.q)] || '')}"></div>`).join('') || '<span class="faint">Draw the answer boxes first.</span>'}</div>
     <div class="card" style="box-shadow:none;margin:16px 0">
       <div class="set-row"><div><b>Accept equivalent forms</b><small>e.g. 4 R2 and 4 r 2, 1,000 and 1000</small></div><button class="toggle ${key.rules.equivalent_forms ? 'on' : ''}" data-act="tRule" data-arg="equivalent_forms"></button></div>
       <div class="set-row"><div><b>Exact fraction form</b><small>Fractions must be in lowest terms; 0.5 is not 1/2</small></div><button class="toggle ${key.rules.exact_fraction ? 'on' : ''}" data-act="tRule" data-arg="exact_fraction"></button></div>
     </div>
     <div class="field"><label>Checked by</label><input class="input" id="checkedBy" value="${esc(key.checked_by || '')}" placeholder="Name of the person who checked this key"></div>
     <button class="btn btn-dark btn-lg w100" data-act="saveTemplate">Save template and key</button>
   </div>`;
  const img = $('tImg');
  const draw = () => drawRegions();
  img.complete ? draw() : img.addEventListener('load', draw);
  bindEditor();
  const cf = $('copyFrom');
  if (cf) cf.addEventListener('change', async () => {
    if (!cf.value) return;
    try {
      S.tpl.t = await post(`/api/templates/${encodeURIComponent(sid)}/copy-regions`, { from: cf.value });
      toast('Boxes copied'); renderTemplate();
    } catch (e) { fail(e); }
  });
}
function drawRegions() {
  const ed = $('editor'), img = $('tImg');
  if (!ed || !img) return;
  ed.querySelectorAll('.reg,.score').forEach(n => n.remove());
  const f = img.clientWidth / S.tpl.t.width_px;
  S.tpl.t.regions.forEach((r, i) => {
    const d = document.createElement('div');
    d.className = 'reg';
    Object.assign(d.style, { left: r.x * f + 'px', top: r.y * f + 'px', width: r.w * f + 'px', height: r.h * f + 'px' });
    d.innerHTML = `<span>Q${r.q}</span><button data-act="tDel" data-arg="${i}">×</button>`;
    ed.appendChild(d);
  });
  const sb = S.tpl.t.score_box;
  if (sb) { const d = document.createElement('div'); d.className = 'score'; Object.assign(d.style, { left: sb.x * f + 'px', top: sb.y * f + 'px' }); ed.appendChild(d); }
}
function bindEditor() {
  const ed = $('editor'), img = $('tImg');
  let start = null, ghost = null;
  const pos = e => { const r = img.getBoundingClientRect(); return [Math.max(0, Math.min(r.width, e.clientX - r.left)), Math.max(0, Math.min(r.height, e.clientY - r.top))]; };
  ed.addEventListener('pointerdown', e => {
    if (e.target.closest('button')) return;
    const f = S.tpl.t.width_px / img.clientWidth;
    if (S.tpl.mode === 'score') {
      const [x, y] = pos(e); S.tpl.t.score_box = { x: Math.round(x * f), y: Math.round(y * f) }; drawRegions(); return;
    }
    start = pos(e);
    ghost = document.createElement('div'); ghost.className = 'reg'; ed.appendChild(ghost);
  });
  ed.addEventListener('pointermove', e => {
    if (!start) return;
    const [x, y] = pos(e);
    Object.assign(ghost.style, { left: Math.min(x, start[0]) + 'px', top: Math.min(y, start[1]) + 'px', width: Math.abs(x - start[0]) + 'px', height: Math.abs(y - start[1]) + 'px' });
  });
  const end = e => {
    if (!start) return;
    const [x, y] = pos(e); const f = S.tpl.t.width_px / img.clientWidth;
    const w = Math.abs(x - start[0]), h = Math.abs(y - start[1]);
    if (w > 8 && h > 8) {
      const q = S.tpl.t.regions.reduce((m, r) => Math.max(m, r.q), 0) + 1;
      S.tpl.t.regions.push({ q, x: Math.round(Math.min(x, start[0]) * f), y: Math.round(Math.min(y, start[1]) * f), w: Math.round(w * f), h: Math.round(h * f) });
    }
    start = null; ghost && ghost.remove(); ghost = null;
    syncKeyInputs(); renderTemplate();
  };
  ed.addEventListener('pointerup', end);
  ed.addEventListener('pointerleave', end);
}
function syncKeyInputs() {
  document.querySelectorAll('[data-key]').forEach(i => { S.tpl.key.answers[i.dataset.key] = i.value; });
}

/* ---- insights ---- */
V.insights = async () => {
  const k = await api('/api/kpis');
  const recent = (await api('/api/batches?limit=30')).batches;
  page(`<div class="page-h"><div><h2 class="serif">Insights</h2><p>Live numbers from this station, for the project's three objectives.</p></div></div>
  <div class="grid-2e" style="grid-template-columns:repeat(3,1fr);margin-bottom:18px">
    ${obj('target', 'Tutor agreement with AI', k.override_rate == null ? '—' : pct(1 - k.override_rate), `${k.reviewed} reviewed answers · target over 95% accuracy`, 'Accuracy needs an audit: have a tutor check a sample of auto-graded sheets too.')}
    ${obj('clock', 'Marking time saved', k.time_saved == null ? '—' : pct(k.time_saved), 'Target at least 50%', k.minutes_per_sheet == null ? 'Finish a batch to measure.' : `${k.minutes_per_sheet} min per side with Kumark`)}
    ${obj('sparkle', 'Auto-graded answers', pct(k.auto_rate), `${k.answers} answers read`, `${k.pending_review} waiting for review`)}
  </div>
  <div class="grid-2e">
    <div class="card"><div class="card-h"><h3>Manual baseline</h3></div><div class="pad">
      <p class="muted" style="margin-top:0">From the time study: average minutes a tutor spends marking one sheet side by hand.</p>
      <div class="row"><input class="input" id="baseline" type="number" step="0.05" min="0" value="${k.manual_minutes_per_sheet || ''}" placeholder="e.g. 0.4" style="max-width:160px"><button class="btn btn-dark" data-act="saveBaseline">Save</button></div>
    </div></div>
    <div class="card"><div class="card-h"><h3>Totals</h3></div><div style="padding:4px 20px 12px">
      <div class="kv"><span>Batches printed</span><span>${k.batches_done}</span></div>
      <div class="kv"><span>Sheet sides marked</span><span>${k.sheets_marked}</span></div>
      <div class="kv"><span>Answers read</span><span>${k.answers}</span></div>
      <div class="kv"><span>Tutor overrides</span><span>${k.override_rate == null ? '—' : pct(k.override_rate)}</span></div>
    </div></div>
  </div>
  <div class="card" style="margin-top:18px"><div class="card-h"><h3>Batches</h3></div>
    ${recent.length ? `<table class="tbl"><thead><tr><th>Student</th><th>Sheets</th><th>Status</th><th>Minutes</th></tr></thead><tbody>${recent.map(b => `<tr data-act="openBatch" data-arg="${b.id}"><td>${esc(b.display_name)}</td><td>${esc(b.level)} ${b.first_sheet}–${b.first_sheet + b.count - 1}</td><td>${statusPill(b.status)}</td><td class="muted">${b.finished_at ? ((b.finished_at - b.started_at) / 60).toFixed(1) : '—'}</td></tr>`).join('')}</tbody></table>` : '<div class="empty">No batches yet</div>'}
  </div>`);
};
function obj(icon, label, big, tgt, note) {
  return `<div class="card obj"><div class="muted" style="display:flex;gap:8px;align-items:center;font-weight:500;font-size:13px">${ic(icon, 16)} ${label}</div><div class="big" style="margin:10px 0 2px">${big}</div><div class="tgt">${tgt}</div><div class="faint" style="font-size:12px;margin-top:10px">${note}</div></div>`;
}

/* ---- devices ---- */
V.devices = async () => {
  const set = await api('/api/settings');
  const cal = await api('/api/calibration');
  const calRow = (side, c) => c ? `<div class="kv"><span>Side ${side}</span><span>X ${c.dx_mm > 0 ? '+' : ''}${c.dx_mm} · Y ${c.dy_mm > 0 ? '+' : ''}${c.dy_mm} mm · scale ${c.scale} · fit ±${c.rms_mm} mm</span></div>` : `<div class="kv"><span>Side ${side}</span><span class="muted">not calibrated</span></div>`;
  const inp = (name, label, val, help = '', type = 'text') => `<div class="field"><label>${label}</label><input class="input" name="${name}" type="${type}" value="${esc(val)}">${help ? `<small class="faint">${help}</small>` : ''}</div>`;
  const sel = (name, label, val, opts) => `<div class="field"><label>${label}</label><select class="input" name="${name}">${opts.map(([v, l]) => `<option value="${v}" ${String(val) === String(v) ? 'selected' : ''}>${l}</option>`).join('')}</select></div>`;
  page(`<div class="page-h"><div><h2 class="serif">Devices & settings</h2><p>Printer, scanner, AI and calibration for this station.</p></div><button class="btn btn-dark" data-act="saveSettings">Save settings</button></div>
  <div class="grid-2e" id="settingsForm">
    <div class="stack">
      <div class="card"><div class="card-h"><h3>Printer and scanner</h3></div><div class="pad form-grid">
        ${sel('device_mode', 'Device mode', set.device_mode, [['simulated', 'Simulated (no printer needed)'], ['real', 'Real printer by USB']])}
        <div class="field"><label>Printer name in Windows</label><input class="input" name="printer_name" value="${esc(set.printer_name)}" list="printerList"><datalist id="printerList"></datalist><small class="faint"><a href="#" data-act="findPrinters">Find printers</a></small></div>
        ${sel('scanner_driver', 'Scanner driver', set.scanner_driver, [['wia', 'WIA (try first)'], ['twain', 'TWAIN']])}
        ${inp('scanner_device', 'Scanner name (partial)', set.scanner_device, '<a href="#" data-act="findScanners">List scanners</a>')}
        <div class="full">${inp('naps2_path', 'NAPS2.Console.exe path', set.naps2_path)}</div>
        <div class="full">${inp('sumatra_path', 'SumatraPDF.exe path', set.sumatra_path)}</div>
        ${sel('scan_dpi', 'Scan resolution', set.scan_dpi, [[200, '200 dpi'], [300, '300 dpi (recommended)'], [600, '600 dpi']])}
        ${sel('scan_mode', 'Colour', set.scan_mode, [['gray', 'Grayscale (recommended)'], ['bw', 'Black & white'], ['color', 'Colour']])}
        ${sel('duplex_print', '2-sided printing', set.duplex_print, [['true', 'On'], ['false', 'Off']])}
        ${sel('duplex_edge', 'Duplex flip edge', set.duplex_edge, [['duplexlong', 'Long edge'], ['duplexshort', 'Short edge']])}
        ${sel('print_stack_order', 'Page order for the tray', set.print_stack_order, [['same', 'Same as sheet order'], ['reverse', 'Reversed']])}
        ${inp('centre_name', 'Centre name', set.centre_name)}
      </div></div>
      <div class="card"><div class="card-h"><h3>AI grading</h3><span class="pill ${set.gemini_key_set ? 'ok' : 'warn'}">${set.gemini_key_set ? 'Gemini key saved' : 'No Gemini key'}</span></div><div class="pad form-grid">
        ${sel('ai_provider', 'AI provider', set.ai_provider, [['gemini', 'Gemini (Google)'], ['simulated', 'Simulated (sample sheets only)'], ['none', 'None (every answer to review)']])}
        ${inp('gemini_model', 'Gemini model', set.gemini_model, 'Free-tier models include gemini-2.5-flash')}
        <div class="field full"><label>Gemini API key</label><input class="input" name="gemini_api_key_new" type="password" placeholder="${set.gemini_key_set ? 'Saved. Paste a new key to replace it.' : 'Paste your key from Google AI Studio'}"><small class="faint">Stored only in the .env file on this laptop.</small></div>
        <div class="field"><label>Review threshold: <b id="thrV">${Math.round(set.review_threshold * 100)}%</b></label><input type="range" min="50" max="99" name="review_threshold" value="${Math.round(set.review_threshold * 100)}" style="width:100%"></div>
        ${sel('demo_mode', 'Demo mode (offline)', set.demo_mode, [['false', 'Off'], ['true', 'On: use saved AI readings only']])}
        <div class="field full"><button class="btn btn-line" data-act="testGemini">${ic('sparkle', 16)} Test Gemini connection</button></div>
      </div></div>
    </div>
    <div class="stack">
      <div class="card"><div class="card-h"><h3>Print alignment</h3></div><div class="pad">
        ${calRow('a (fronts)', cal.a)}${calRow('b (backs)', cal.b)}
        <ol class="muted" style="font-size:13px;padding-left:18px;line-height:1.7">
          <li>Print the calibration sheet (2-sided).</li>
          <li>Put it in the document feeder like a worksheet and scan side a.</li>
          <li>Flip it, put it back, and scan side b.</li>
        </ol>
        <div class="row" style="flex-wrap:wrap"><button class="btn btn-line" data-act="calPrint">${ic('printer', 16)} Print sheet</button><a class="btn btn-ghost" href="/api/calibration/pdf" target="_blank">Open PDF</a><button class="btn btn-dark" data-act="calScan" data-arg="a">Scan side a</button><button class="btn btn-dark" data-act="calScan" data-arg="b">Scan side b</button></div>
      </div></div>
      <div class="card"><div class="card-h"><h3>Station</h3></div><div style="padding:4px 20px 12px">
        <div class="kv"><span>Address</span><span>${esc(location.host)} (this laptop only)</span></div>
        <div class="kv"><span>Device status</span><span>${esc(S.status.device.message)}</span></div>
        <div class="kv"><span>Templates</span><span>${S.status.templates}</span></div>
      </div></div>
    </div>
  </div>`);
  const r = document.querySelector('[name=review_threshold]');
  r.addEventListener('input', () => { $('thrV').textContent = r.value + '%'; });
};

/* ------------------------------------------------------------ overlays */
function openDrawer(wide) { $('drawer').style.width = wide ? 'min(760px,96vw)' : ''; $('drawer').classList.add('show'); $('scrim').classList.add('show'); }
function openModal(html) { $('modal').innerHTML = html; $('modal').classList.add('show'); $('scrim').classList.add('show'); }
function closeAll() { ['drawer', 'modal'].forEach(i => $(i).classList.remove('show')); $('scrim').classList.remove('show'); $('sidebar').classList.remove('open'); }
const fileToB64 = f => new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = rej; r.readAsDataURL(f); });

/* ------------------------------------------------------------ actions */
const A = {
  nav: a => go(a),
  newBatch: a => startNew(a ? +a : null),
  openBatch: a => openBatch(+a),
  openStudent: a => { closeAll(); openStudent(+a); },
  pickStudent: a => { S.flow.studentId = +a; S.flow.level = null; gradeStep1(); },
  fCount: a => { readFlowInputs(); S.flow.count = +a; gradeStep1(); },
  fSides: a => { readFlowInputs(); S.flow.sides = +a; gradeStep1(); },
  createBatch: async () => {
    readFlowInputs();
    const f = S.flow;
    try {
      S.batch = await post('/api/batches', { student_id: f.studentId, level: f.level, first_sheet: +f.first, count: f.count, sides: f.sides });
      S.step = 2; S.printOrder = []; await go('grade');
    } catch (e) { fail(e); }
  },
  scan: async side => {
    try { S.scanSide = side; S.batch = await post(`/api/batches/${S.batch.id}/scan`, { side }); S.step = side === 'a' ? 2 : 3; await V.grade(); } catch (e) { fail(e); }
  },
  scanContinue: async side => {
    if (side === 'a' && S.batch.sides === 2) { S.step = 3; return V.grade(); }
    try { S.batch = await post(`/api/batches/${S.batch.id}/grade`); S.step = 4; await V.grade(); } catch (e) { fail(e); }
  },
  regrade: async () => { try { S.batch = await post(`/api/batches/${S.batch.id}/grade`); await V.grade(); } catch (e) { fail(e); } },
  toPrint: async () => { S.step = 5; S.printOrder = []; await V.grade(); },
  print: async () => { try { S.batch = await post(`/api/batches/${S.batch.id}/print`); await V.grade(); } catch (e) { fail(e); } },
  pp: a => { S.printPage = Math.max(0, Math.min(S.printOrder.length - 1, S.printPage + +a)); V.grade(); },
  cancelBatch: async () => { try { await post(`/api/batches/${S.batch.id}/cancel`); S.batch = null; toast('Batch cancelled'); go('home'); } catch (e) { fail(e); } },
  decide: async a => {
    const [id, verdict] = a.split('|');
    const fix = $('fixText');
    try {
      await post(`/api/answers/${id}/verdict`, { verdict, text: fix && S.view === 'review' ? fix.value : undefined });
      toast(`Marked ${verdict}`);
      if (S.view === 'grade') { S.batch = await api(`/api/batches/${S.batch.id}`); await refreshStatus(); renderShell(); await V.grade(); }
      else go('review', true);
    } catch (e) { fail(e); }
  },
  rPick: a => { S.rIdx = +a; V.review(); },
  addStudent: () => addStudentModal(),
  createStudent: async () => {
    try {
      const s = await post('/api/students', { display_name: $('nName').value, level: $('nLevel').value || 'A', next_sheet: +$('nNext').value || 1, grade: $('nGrade').value });
      closeAll(); toast(`${s.display_name} added`); go(S.view, true);
    } catch (e) { fail(e); }
  },
  saveStudent: async a => { try { await post(`/api/students/${a}`, { level: $('sLevel').value, next_sheet: +$('sNext').value }); toast('Saved'); closeAll(); go(S.view, true); } catch (e) { fail(e); } },
  level: a => { S.level = a; V.worksheets(); },
  openTemplate: a => openTemplate(a),
  tMode: a => { syncKeyInputs(); S.tpl.mode = a; renderTemplate(); },
  tDel: a => { syncKeyInputs(); S.tpl.t.regions.splice(+a, 1); S.tpl.t.regions.forEach((r, i) => { r.q = i + 1; }); renderTemplate(); },
  tRule: (a, el) => { S.tpl.key.rules[a] = !S.tpl.key.rules[a]; el.classList.toggle('on'); },
  saveTemplate: async () => {
    syncKeyInputs();
    const { sid, t, key } = S.tpl;
    try {
      await post(`/api/templates/${encodeURIComponent(sid)}`, { regions: t.regions, score_box: t.score_box, title: t.title });
      await post(`/api/templates/${encodeURIComponent(sid)}/key`, { answers: key.answers, rules: key.rules, checked_by: $('checkedBy').value });
      toast('Template saved'); closeAll(); V.worksheets();
    } catch (e) { fail(e); }
  },
  installSamples: async () => { try { const r = await post('/api/samples/install', {}); toast(`${r.created} sample sheet sides installed`); go(S.view, true); } catch (e) { fail(e); } },
  scanBlanks: () => openModal(`<h3 style="margin:0 0 6px">Scan blank sheets</h3><p class="muted" style="margin:0 0 14px">Load unfilled sheets in order (same side up). Each page becomes one template.</p>
    <div class="form-grid"><div class="field"><label>Level</label><input class="input" id="bLevel" placeholder="C"></div><div class="field"><label>First sheet number</label><input class="input" id="bFirst" type="number" value="1"></div>
    <div class="field"><label>Side</label><select class="input" id="bSide"><option value="a">a (front)</option><option value="b">b (back)</option></select></div><div class="field"><label>Sheets (simulated mode)</label><input class="input" id="bCount" type="number" value="5"></div></div>
    <div class="row" style="margin-top:16px;justify-content:flex-end"><button class="btn btn-ghost" data-act="closeAll">Cancel</button><button class="btn btn-dark" data-act="doScanBlanks">Scan</button></div>`),
  doScanBlanks: async () => {
    try {
      const r = await post('/api/templates/scan-blanks', { level: $('bLevel').value, first: +$('bFirst').value, side: $('bSide').value, count: +$('bCount').value });
      closeAll(); toast(`${r.created.length} templates created${r.note ? ' (simulated)' : ''}. Now draw their answer boxes.`); S.level = $('bLevel')?.value?.toUpperCase(); V.worksheets();
    } catch (e) { fail(e); }
  },
  uploadBlank: () => openModal(`<h3 style="margin:0 0 6px">Upload a blank sheet image</h3><p class="muted" style="margin:0 0 14px">A 300 dpi scan of the unfilled sheet side.</p>
    <div class="form-grid"><div class="field"><label>Sheet id</label><input class="input" id="uSid" placeholder="C-131-a"></div><div class="field"><label>Image</label><input class="input" id="uFile" type="file" accept="image/*"></div></div>
    <div class="row" style="margin-top:16px;justify-content:flex-end"><button class="btn btn-ghost" data-act="closeAll">Cancel</button><button class="btn btn-dark" data-act="doUploadBlank">Upload</button></div>`),
  doUploadBlank: async () => {
    const f = $('uFile').files[0];
    if (!f) return toast('Choose an image first', true);
    try { const t = await post('/api/templates/upload-blank', { sheet_id: $('uSid').value, data: await fileToB64(f) }); closeAll(); toast('Uploaded'); S.level = t.level; await V.worksheets(); openTemplate(t.sheet_id); } catch (e) { fail(e); }
  },
  importKeys: () => openModal(`<h3 style="margin:0 0 6px">Import answer keys</h3><p class="muted" style="margin:0 0 10px">CSV with a header row: <code>sheet_id,q1,q2,…</code> (sheet_id like C-131-a).</p>
    <textarea class="input" id="csvText" rows="8" placeholder="sheet_id,q1,q2,q3&#10;C-131-a,9,4,7"></textarea>
    <div class="row" style="margin-top:10px"><input type="file" id="csvFile" accept=".csv,text/csv"></div>
    <div class="row" style="margin-top:16px;justify-content:flex-end"><button class="btn btn-ghost" data-act="closeAll">Cancel</button><button class="btn btn-dark" data-act="doImportKeys">Import</button></div>`),
  doImportKeys: async () => {
    let text = $('csvText').value;
    const f = $('csvFile').files[0];
    if (f) text = await f.text();
    try { const r = await post('/api/keys/import', { csv: text }); closeAll(); toast(`${r.saved.length} keys saved${r.errors.length ? `, ${r.errors.length} rows skipped` : ''}`); if (r.errors.length) fail(new Error(r.errors.slice(0, 3).join(' · '))); V.worksheets(); } catch (e) { fail(e); }
  },
  saveBaseline: async () => { try { await post('/api/settings', { manual_minutes_per_sheet: +$('baseline').value || 0 }); toast('Baseline saved'); V.insights(); } catch (e) { fail(e); } },
  saveSettings: async () => {
    const body = {};
    document.querySelectorAll('#settingsForm [name]').forEach(el => {
      let v = el.value;
      if (el.name === 'review_threshold') v = +v / 100;
      else if (['duplex_print', 'demo_mode'].includes(el.name)) v = v === 'true';
      else if (el.name === 'scan_dpi') v = +v;
      if (el.name === 'gemini_api_key_new' && !v) return;
      body[el.name] = v;
    });
    try { await post('/api/settings', body); toast('Settings saved'); go('devices', true); } catch (e) { fail(e); }
  },
  findPrinters: async () => { try { const r = await api('/api/devices/printers'); $('printerList').innerHTML = r.printers.map(p => `<option value="${esc(p)}">`).join(''); toast(r.printers.length ? `Found: ${r.printers.join(', ')}` : 'No printers found (Windows only)'); } catch (e) { fail(e); } },
  findScanners: async () => { try { const r = await api('/api/devices/scanners'); toast(r.scanners.length ? `Scanners: ${r.scanners.join(', ')}` : 'No scanners found'); } catch (e) { fail(e); } },
  testGemini: async () => { try { toast('Asking Gemini…'); const r = await post('/api/gemini/test'); toast(`Gemini read "${r.read}" (${Math.round(r.confidence * 100)}% sure) with ${r.model}`); } catch (e) { fail(e); } },
  calPrint: async () => { try { const r = await post('/api/calibration/print'); toast(`Calibration sheet: ${r.result}`); } catch (e) { fail(e); } },
  calScan: async a => { try { toast('Scanning calibration sheet…'); const r = await post('/api/calibration/scan', { side: a }); toast(`Side ${a}: X ${r.dx_mm} mm, Y ${r.dy_mm} mm, fit ±${r.rms_mm} mm`); go('devices', true); } catch (e) { fail(e); } },
  theme: () => { const d = document.documentElement; d.dataset.theme = d.dataset.theme === 'dark' ? 'light' : 'dark'; try { localStorage.setItem('kumark-theme', d.dataset.theme); } catch (e) {} renderShell(); },
  closeAll: () => closeAll(),
  menu: () => { $('sidebar').classList.toggle('open'); $('scrim').classList.toggle('show'); },
};
function readFlowInputs() {
  const l = $('fLevel'), f = $('fFirst');
  if (l) S.flow.level = l.value.trim().toUpperCase();
  if (f) S.flow.first = +f.value || 1;
}

document.addEventListener('click', e => {
  const el = e.target.closest('[data-act]');
  if (!el || el.disabled) return;
  const fn = A[el.dataset.act];
  if (fn) { e.preventDefault(); fn(el.dataset.arg, el, e); }
});
document.addEventListener('change', async e => {
  const side = e.target.dataset && e.target.dataset.upload;
  if (!side || !e.target.files.length) return;
  try {
    const files = await Promise.all([...e.target.files].sort((a, b) => a.name.localeCompare(b.name)).map(async f => ({ name: f.name, data: await fileToB64(f) })));
    S.scanSide = side;
    S.batch = await post(`/api/batches/${S.batch.id}/upload`, { side, files });
    toast(`${files.length} images uploaded`);
    V.grade();
  } catch (err) { fail(err); }
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') return closeAll();
  if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
  if (e.key.toLowerCase() === 'n') startNew();
  if (S.view === 'review' && S.review.length) {
    const it = S.review[S.rIdx];
    if (e.key.toLowerCase() === 'c') A.decide(`${it.id}|correct`);
    if (e.key.toLowerCase() === 'w') A.decide(`${it.id}|wrong`);
  }
});
window.addEventListener('resize', () => { if (S.tpl && $('editor')) drawRegions(); });
try { const t = localStorage.getItem('kumark-theme'); if (t) document.documentElement.dataset.theme = t; } catch (e) {}
go('home');
