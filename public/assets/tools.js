/* NineBlocks online tools: Growth Scan, Project Map Builder, Engagement Configurator.
   Data (blocks, lenses, questions) comes from window.NB, written by tools/build.py. */
{
const NB = window.NB;
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem('nb.' + k)) ?? d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem('nb.' + k, JSON.stringify(v)); } catch (e) {} }
};
const ALL = NB.lenses.flatMap(l => l.blocks.map(b => ({ ...b, lens: l.key, lensName: l.name })));
const byName = n => ALL.find(b => b.name === n);
const PAINS = NB.pains;

/* ---------------- tabs (hash routing) ---------------- */
const tabs = $$('.tool-tab'), panes = $$('.tool-pane');
function show(id) {
  if (!panes.some(p => p.id === id)) id = 'scan';
  tabs.forEach(t => t.setAttribute('aria-selected', t.dataset.for === id));
  panes.forEach(p => p.hidden = p.id !== id);
}
tabs.forEach(t => t.addEventListener('click', () => { history.replaceState(null, '', '#' + t.dataset.for); show(t.dataset.for); }));
addEventListener('hashchange', () => show(location.hash.slice(1)));
show(location.hash.slice(1) || 'scan');

/* ---------------- copy helper ---------------- */
async function copy(text, btn) {
  try { await navigator.clipboard.writeText(text); flash(btn, 'Copied'); }
  catch (e) { flash(btn, 'Copy failed'); }
}
function flash(btn, msg) { const o = btn.innerHTML; btn.textContent = msg; setTimeout(() => btn.innerHTML = o, 1600); }

/* =========================================================
   1. GROWTH SCAN
   ========================================================= */
const scan = $('#scan');
const SCALE = ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree'];
let answers = store.get('scan', {});
let step = 0; // 0..2 = lenses, 3 = results

function scanQuestions(lens) {
  return lens.blocks.flatMap(b => b.questions.map((q, i) => ({ id: b.name + '|' + i, q, block: b.name })));
}

function renderScan() {
  const body = $('.scan-body', scan);
  const done = Object.keys(answers).length, total = ALL.length * 2;
  $('.scan-progress i', scan).style.width = (step === 3 ? 100 : Math.round(done / total * 100)) + '%';
  $$('.scan-steps li', scan).forEach((li, i) => { li.classList.toggle('on', i === step); li.classList.toggle('done', i < step); });
  if (step === 3) return renderResults(body);
  const lens = NB.lenses[step];
  const qs = scanQuestions(lens);
  body.innerHTML = `<div class="q-head ${lens.cls}"><span class="ibox">${NB.icons[lens.key]}</span><div><h3>${lens.name}</h3><p class="muted">${lens.q}</p></div></div>` +
    qs.map((x, n) => `<fieldset class="q ${lens.cls}"><legend><span class="q-n">${step * 6 + n + 1}</span>${esc(x.q)}</legend>
      <div class="likert">${SCALE.map((s, v) => `<label><input type="radio" name="${esc(x.id)}" value="${v + 1}" ${answers[x.id] == v + 1 ? 'checked' : ''}><span>${v + 1}</span><small>${s}</small></label>`).join('')}</div></fieldset>`).join('') +
    `<div class="scan-nav">${step > 0 ? '<button class="btn ghost" data-act="back" type="button">&larr; Back</button>' : '<span></span>'}
      <button class="btn solid" data-act="next" type="button">${step < 2 ? 'Next: ' + NB.lenses[step + 1].name : 'See my results'} <span class="arr">&rarr;</span></button></div>
      <p class="scan-msg muted" aria-live="polite"></p>`;
}

scan.addEventListener('change', e => {
  if (e.target.type !== 'radio') return;
  answers[e.target.name] = +e.target.value; store.set('scan', answers);
  const done = Object.keys(answers).length;
  $('.scan-progress i', scan).style.width = Math.round(done / (ALL.length * 2) * 100) + '%';
});
scan.addEventListener('click', e => {
  const act = e.target.closest('[data-act]')?.dataset.act; if (!act) return;
  if (act === 'next') {
    const missing = scanQuestions(NB.lenses[step]).filter(x => !answers[x.id]);
    if (missing.length) { $('.scan-msg', scan).textContent = `Please answer ${missing.length} more ${missing.length === 1 ? 'statement' : 'statements'} to continue.`; return; }
    step++;
  }
  if (act === 'back') step = Math.max(0, step - 1);
  if (act === 'restart') { answers = {}; store.set('scan', answers); step = 0; }
  if (act === 'tomap') { prefillMap(); history.replaceState(null, '', '#map'); show('map'); scrollTo({ top: $('.tools-shell').offsetTop - 90, behavior: 'smooth' }); return; }
  if (act === 'copy') return copy(scanSummary(), e.target.closest('button'));
  renderScan();
  scrollTo({ top: $('.tools-shell').offsetTop - 90, behavior: 'smooth' });
});

function scores() {
  const s = {};
  ALL.forEach(b => { const v = b.questions.map((_, i) => answers[b.name + '|' + i] || 0); s[b.name] = Math.round(((v[0] + v[1]) / 2 - 1) / 4 * 100); });
  return s;
}
function lensScores(s) { const o = {}; NB.lenses.forEach(l => o[l.key] = Math.round(l.blocks.reduce((a, b) => a + s[b.name], 0) / 3)); return o; }
function analyse() {
  const s = scores(), ls = lensScores(s);
  const sorted = [...ALL].sort((a, b) => s[a.name] - s[b.name]);
  const focus = sorted[0];
  const strongestLens = Object.keys(ls).sort((a, b) => ls[b] - ls[a])[0];
  const pain = PAINS.find(p => !p.lenses.includes(strongestLens));
  const accelerators = [...sorted].reverse().filter(b => b.name !== focus.name).slice(0, 2);
  const blockers = sorted.filter(b => b.lens !== focus.lens).slice(0, 2);
  return { s, ls, focus, pain, accelerators, blockers, sorted };
}

function resultPyramid(s) {
  // reuse the pyramid geometry rendered by the server, recolour by score
  const svg = $('#pyr-template').content.firstElementChild.cloneNode(true);
  $$('.t', svg).forEach(t => { const v = s[t.dataset.name]; t.style.opacity = 0.28 + v / 100 * 0.72; t.removeAttribute('tabindex'); });
  $$('text', svg).forEach(tx => tx.style.opacity = 1);
  svg.classList.add('static');
  return svg.outerHTML;
}

function renderResults(body) {
  const a = analyse();
  const bars = NB.lenses.map(l => `<div class="res-lens ${l.cls}"><div class="res-lens-h"><b>${l.name}</b><span>${a.ls[l.key]}</span></div>` +
    l.blocks.map(b => `<div class="bar-row"><span>${b.name}</span><div class="bar"><i style="width:${Math.max(4, a.s[b.name])}%"></i></div><em>${a.s[b.name]}</em></div>`).join('') + '</div>').join('');
  body.innerHTML = `
  <div class="res-top">
    <div class="res-pyr">${resultPyramid(a.s)}<p class="muted" style="text-align:center;font-size:13px;margin-top:8px">Darker = healthier. Lighter blocks need attention.</p></div>
    <div>
      <span class="eyebrow">Your result</span>
      <h3 class="res-h">Start with <span style="color:var(--${a.focus.lens === 'org' ? 'org' : a.focus.lens})">${a.focus.name}</span>.</h3>
      <p class="lead" style="font-size:18px">${a.focus.desc} It scored lowest of the nine blocks (${a.s[a.focus.name]}/100), which makes it the most likely place to unlock growth.</p>
      <div class="res-cards">
        <div class="res-card"><small>Likely growing pain</small><b>${a.pain.pain}</b><span>${a.pain.painText}</span></div>
        <div class="res-card gain"><small>Growth gain to aim for</small><b>${a.pain.gain}</b><span>${a.pain.gainText}</span></div>
      </div>
      <div class="res-cards">
        <div class="res-card"><small>Watch for blockers</small><b>${a.blockers.map(b => b.name).join(' · ')}</b></div>
        <div class="res-card"><small>Use as accelerators</small><b>${a.accelerators.map(b => b.name).join(' · ')}</b></div>
      </div>
    </div>
  </div>
  <div class="res-bars">${bars}</div>
  <div class="scan-nav wrap-btns">
    <button class="btn ghost" data-act="restart" type="button">Start over</button>
    <span class="grow"></span>
    <button class="btn ghost" data-act="copy" type="button">Copy summary</button>
    <button class="btn ghost" data-act="tomap" type="button">Turn into a Project Map</button>
    <a class="btn solid" href="contact.html?topic=scan">Discuss with an advisor <span class="arr">&rarr;</span></a>
  </div>
  <p class="muted" style="font-size:13px;margin-top:18px">This is an indicative self-assessment based on 18 statements, not a diagnosis. A full NineBlocks growth scan with an advisor adds interviews, data and context.</p>`;
}

function scanSummary() {
  const a = analyse();
  return `NineBlocks Growth Scan — my result\n\nFocus block: ${a.focus.name} (${a.s[a.focus.name]}/100)\nLikely growing pain: ${a.pain.pain}\nGrowth gain: ${a.pain.gain}\nBlockers: ${a.blockers.map(b => b.name).join(', ')}\nAccelerators: ${a.accelerators.map(b => b.name).join(', ')}\n\n` +
    NB.lenses.map(l => `${l.name} (${a.ls[l.key]}): ` + l.blocks.map(b => `${b.name} ${a.s[b.name]}`).join(', ')).join('\n');
}

if (Object.keys(answers).length === ALL.length * 2) step = 3;
renderScan();

/* =========================================================
   2. PROJECT MAP BUILDER
   ========================================================= */
const map = $('#map');
const mf = $('#map-form');
let M = store.get('map', { name: '', pain: PAINS[0].pain, focus: 'Business Strategy', blockers: [], accelerators: [], gain: '', weeks: 24 });

function fillSelects() {
  $('[name=pain]', mf).innerHTML = PAINS.map(p => `<option>${p.pain}</option>`).join('');
  $('[name=focus]', mf).innerHTML = NB.lenses.map(l => `<optgroup label="${l.name}">${l.blocks.map(b => `<option>${b.name}</option>`).join('')}</optgroup>`).join('');
}
function chips(kind) {
  const box = $(`[data-chips=${kind}]`, mf);
  box.innerHTML = ALL.filter(b => b.name !== M.focus).map(b =>
    `<button type="button" class="chip ${NB.lenses.find(l => l.key === b.lens).cls}" aria-pressed="${M[kind].includes(b.name)}" data-kind="${kind}" data-name="${b.name}">${b.name}</button>`).join('');
}
function syncForm() {
  $('[name=name]', mf).value = M.name; $('[name=pain]', mf).value = M.pain; $('[name=focus]', mf).value = M.focus;
  $('[name=gain]', mf).value = M.gain; $('[name=weeks]', mf).value = M.weeks; $('.weeks-out', mf).textContent = M.weeks + ' weeks';
  chips('blockers'); chips('accelerators');
}
function renderMap() {
  const f = byName(M.focus), lens = NB.lenses.find(l => l.key === f.lens);
  const p = PAINS.find(x => x.pain === M.pain);
  const gain = M.gain.trim() || p.gain;
  const w = +M.weeks, ph = [Math.round(w * .3), Math.round(w * .3)]; ph.push(w - ph[0] - ph[1]);
  const li = arr => arr.length ? arr.map(n => `<li class="${NB.lenses.find(l => l.key === byName(n).lens).cls}"><i></i>${n}</li>`).join('') : '<li class="empty">None selected yet</li>';
  $('#map-out').innerHTML = `
    <div class="pm-head"><small>Project Map</small><h3>${esc(M.name.trim() || 'Your project')}</h3></div>
    <div class="pm-flow">
      <div class="pm-node pain"><small>Growing pain</small><b>${p.pain}</b></div>
      <div class="pm-arrow" aria-hidden="true">&rarr;</div>
      <div class="pm-node focus ${lens.cls}"><small>Focus block · ${lens.name}</small><b>${f.name}</b></div>
      <div class="pm-arrow" aria-hidden="true">&rarr;</div>
      <div class="pm-node gain"><small>Growth gain</small><b>${esc(gain)}</b></div>
    </div>
    <div class="pm-side">
      <div><small>Blockers to remove</small><ul>${li(M.blockers)}</ul></div>
      <div><small>Accelerators to use</small><ul>${li(M.accelerators)}</ul></div>
    </div>
    <div class="pm-phases ${lens.cls}">
      ${['Zoom in', 'Zoom out', 'Forward'].map((n, i) => `<div style="flex:${ph[i]}"><small>${n} · ${ph[i]} wks</small><b>${f.subs[i]}</b><span>${['What is it?', 'Opportunities', 'Targeted action'][i]}</span></div>`).join('')}
    </div>
    <p class="muted" style="font-size:12.5px;margin-top:14px">A Project Map is a blueprint, not a fixed schedule: it may change as the engagement unfolds.</p>`;
  store.set('map', M);
}
function mapText() {
  const f = byName(M.focus), p = PAINS.find(x => x.pain === M.pain);
  return `NineBlocks Project Map — ${M.name || 'Your project'}\n\nGrowing pain: ${M.pain}\nFocus block: ${f.name}\nGrowth gain: ${M.gain.trim() || p.gain}\nBlockers: ${M.blockers.join(', ') || '-'}\nAccelerators: ${M.accelerators.join(', ') || '-'}\nTimeline: ${M.weeks} weeks (Zoom in: ${f.subs[0]} · Zoom out: ${f.subs[1]} · Forward: ${f.subs[2]})`;
}
function prefillMap() {
  const a = analyse();
  M = { ...M, pain: a.pain.pain, focus: a.focus.name, blockers: a.blockers.map(b => b.name), accelerators: a.accelerators.map(b => b.name), gain: '' };
  syncForm(); renderMap();
}
mf.addEventListener('input', e => {
  const n = e.target.name; if (!n) return;
  M[n] = n === 'weeks' ? +e.target.value : e.target.value;
  if (n === 'weeks') $('.weeks-out', mf).textContent = M.weeks + ' weeks';
  if (n === 'focus') { M.blockers = M.blockers.filter(x => x !== M.focus); M.accelerators = M.accelerators.filter(x => x !== M.focus); chips('blockers'); chips('accelerators'); }
  renderMap();
});
mf.addEventListener('click', e => {
  const c = e.target.closest('.chip');
  if (c) {
    const arr = M[c.dataset.kind], n = c.dataset.name, i = arr.indexOf(n);
    if (i > -1) arr.splice(i, 1); else if (arr.length < 3) arr.push(n); else { flash(c, 'Max 3'); return; }
    const other = c.dataset.kind === 'blockers' ? 'accelerators' : 'blockers';
    M[other] = M[other].filter(x => x !== n);
    chips('blockers'); chips('accelerators'); renderMap(); return;
  }
  const act = e.target.closest('[data-act]')?.dataset.act;
  if (act === 'map-copy') copy(mapText(), e.target.closest('button'));
  if (act === 'map-print') { document.body.classList.add('print-map'); try { print(); } catch (err) {} setTimeout(() => document.body.classList.remove('print-map'), 500); }
  if (act === 'map-reset') { M = { name: '', pain: PAINS[0].pain, focus: 'Business Strategy', blockers: [], accelerators: [], gain: '', weeks: 24 }; syncForm(); renderMap(); }
});
fillSelects(); syncForm(); renderMap();

/* =========================================================
   3. ENGAGEMENT CONFIGURATOR
   ========================================================= */
const cf = $('#cfg-form');
const C = store.get('cfg', { start: 'block', size: 'mid', lead: true, exp: false, academy: false });
const STARTS = NB.engagements;
function renderCfg() {
  $$('input', cf).forEach(i => { if (i.type === 'radio') i.checked = C[i.name] === i.value; else i.checked = !!C[i.name]; });
  const s = STARTS[C.start];
  const extra = { small: 0, mid: 2, large: 4 }[C.size];
  const phases = s.phases.map(p => ({ ...p }));
  if (phases[0] && extra) phases[0].weeks += Math.round(extra / 2);
  if (phases[1] && extra) phases[1].weeks += Math.round(extra / 2);
  const add = [];
  if (C.lead) add.push({ t: 'Leadership team sessions', d: 'Monthly half-day with the executive team to steer, decide and keep momentum.' });
  if (C.exp) add.push({ t: 'Executive Experience', d: 'A 2–3 day off-site experience to kick off or accelerate the change.' });
  if (C.academy) add.push({ t: 'Academy track for managers', d: 'Master classes on the chosen building block for your second management layer.' });
  const total = phases.reduce((a, p) => a + p.weeks, 0);
  const sizeTxt = { small: 'up to 50 people', mid: '50–250 people', large: '250+ people' }[C.size];
  $('#cfg-out').innerHTML = `
    <small class="cfg-k">Your configuration</small>
    <h3>${s.title}</h3>
    <p class="muted">${s.desc} For an organization of ${sizeTxt}.</p>
    <div class="cfg-total"><b>${total}</b><span>weeks, indicative</span></div>
    <ol class="cfg-tl">${phases.map((p, i) => `<li><div class="dot">${i + 1}</div><div><b>${p.name}</b> <em>${p.weeks} wks</em><p>${p.d}</p></div></li>`).join('')}</ol>
    ${add.length ? `<div class="cfg-add"><small class="cfg-k">Add-ons</small>${add.map(a => `<div><b>${a.t}</b><p>${a.d}</p></div>`).join('')}</div>` : ''}
    <div class="row-btns" style="margin-top:28px"><button class="btn ghost" type="button" data-act="cfg-copy">Copy</button><a class="btn solid" href="contact.html?topic=configuration">Request a proposal <span class="arr">&rarr;</span></a></div>
    <p class="muted" style="font-size:12.5px;margin-top:16px">Durations are indicative and depend on the growth scan. No fixed prices online: every proposal is tailored.</p>`;
  C._text = `NineBlocks engagement configuration\n\n${s.title} — ${sizeTxt}\n` + phases.map((p, i) => `${i + 1}. ${p.name} (${p.weeks} wks)`).join('\n') + (add.length ? '\nAdd-ons: ' + add.map(a => a.t).join(', ') : '') + `\nTotal: ~${total} weeks`;
  store.set('cfg', C);
}
cf.addEventListener('change', e => { const i = e.target; C[i.name] = i.type === 'radio' ? i.value : i.checked; renderCfg(); });
$('#cfg-out').addEventListener('click', e => { if (e.target.closest('[data-act=cfg-copy]')) copy(C._text, e.target.closest('button')); });
renderCfg();
}
