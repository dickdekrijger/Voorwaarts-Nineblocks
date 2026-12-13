/* Online tools: Growth Scan, Project Map Builder, Engagement Configurator.
   Data (blocks, lenses, questions, pains, engagements) comes from window.NB, written by the build script.
   All interface text lives in T below (English default); a site can override any key via NB.t. */
{
const NB = window.NB;
const T = Object.assign({
  copied: 'Copied', copyFailed: 'Copy failed', max3: 'Max 3',
  scale: ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree'],
  back: 'Back', next: 'Next', seeResults: 'See my results',
  missing: n => `Please answer ${n} more ${n === 1 ? 'statement' : 'statements'} to continue.`,
  legend: 'Darker = healthier. Lighter blocks need attention.',
  yourResult: 'Your result', startWith: 'Start with',
  lowest: s => `It scored lowest of the nine blocks (${s}/100), which makes it the most likely place to unlock growth.`,
  likelyPain: 'Likely growing pain', gainAim: 'Growth gain to aim for', watchBlockers: 'Watch for blockers', useAcc: 'Use as accelerators',
  restart: 'Start over', copySummary: 'Copy summary', toMap: 'Turn into a Project Map', discuss: 'Discuss with an advisor',
  contactScan: 'contact.html?topic=scan', contactCfg: 'contact.html?topic=configuration',
  disclaimer: 'This is an indicative self-assessment based on 18 statements, not a diagnosis. A full growth scan with an advisor adds interviews, data and context.',
  scanTitle: 'Growth Scan — my result', focusBlock: 'Focus block', growingPain: 'Growing pain', growthGain: 'Growth gain',
  blockers: 'Blockers', accelerators: 'Accelerators',
  mapLabel: 'Project Map', yourProject: 'Your project', noneYet: 'None selected yet',
  focusOf: 'Focus block', blockersRemove: 'Blockers to remove', accUse: 'Accelerators to use',
  phases: ['Zoom in', 'Zoom out', 'Forward'], phaseQ: ['What is it?', 'Opportunities', 'Targeted action'], wks: 'wks', weeks: 'weeks',
  mapNote: 'A Project Map is a blueprint, not a fixed schedule: it may change as the engagement unfolds.',
  timeline: 'Timeline', defaultFocus: 'Business Strategy',
  sizes: { small: 'up to 50 people', mid: '50–250 people', large: '250+ people' },
  forOrg: s => `For an organization of ${s}.`,
  addLead: ['Leadership team sessions', 'Monthly half-day with the executive team to steer, decide and keep momentum.'],
  addExp: ['Executive Experience', 'A 2–3 day off-site experience to kick off or accelerate the change.'],
  addAcademy: ['Academy track for managers', 'Master classes on the chosen building block for your second management layer.'],
  yourCfg: 'Your configuration', indicative: 'weeks, indicative', addons: 'Add-ons', copy: 'Copy', proposal: 'Request a proposal',
  cfgNote: 'Durations are indicative and depend on the growth scan. No fixed prices online: every proposal is tailored.',
  cfgTitle: 'Engagement configuration', total: 'Total',
}, NB.t || {});

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const KEY = NB.storeKey || 'nb';
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(KEY + '.' + k)) ?? d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(KEY + '.' + k, JSON.stringify(v)); } catch (e) {} }
};
const ALL = NB.lenses.flatMap(l => l.blocks.map(b => ({ ...b, lens: l.key, lensName: l.name })));
const byName = n => ALL.find(b => b.name === n);
const lensOf = b => NB.lenses.find(l => l.key === b.lens);
const PAINS = NB.pains;

/* ---------------- tabs (hash routing) ---------------- */
const tabs = $$('.tool-tab'), panes = $$('.tool-pane');
function show(id) {
  if (!panes.some(p => p.id === id)) id = panes[0].id;
  tabs.forEach(t => t.setAttribute('aria-selected', t.dataset.for === id));
  panes.forEach(p => p.hidden = p.id !== id);
}
tabs.forEach(t => t.addEventListener('click', () => { history.replaceState(null, '', '#' + t.dataset.for); show(t.dataset.for); }));
addEventListener('hashchange', () => show(location.hash.slice(1)));
show(location.hash.slice(1));

async function copy(text, btn) {
  try { await navigator.clipboard.writeText(text); flash(btn, T.copied); }
  catch (e) { flash(btn, T.copyFailed); }
}
function flash(btn, msg) { const o = btn.innerHTML; btn.textContent = msg; setTimeout(() => btn.innerHTML = o, 1600); }
const toTop = () => scrollTo({ top: $('.tools-shell').offsetTop - 90, behavior: 'smooth' });

/* =========================================================
   1. GROWTH SCAN
   ========================================================= */
const scan = $('#scan');
let answers = store.get('scan', {});
let step = 0; // 0..2 = lenses, 3 = results
const qsOf = lens => lens.blocks.flatMap(b => b.questions.map((q, i) => ({ id: b.name + '|' + i, q, block: b.name })));

function renderScan() {
  const body = $('.scan-body', scan);
  const done = Object.keys(answers).length, total = ALL.length * 2;
  $('.scan-progress i', scan).style.width = (step === 3 ? 100 : Math.round(done / total * 100)) + '%';
  $$('.scan-steps li', scan).forEach((li, i) => { li.classList.toggle('on', i === step); li.classList.toggle('done', i < step); });
  if (step === 3) return renderResults(body);
  const lens = NB.lenses[step];
  body.innerHTML = `<div class="q-head ${lens.cls}"><span class="ibox">${NB.icons[lens.key]}</span><div><h3>${lens.name}</h3><p class="muted">${lens.q}</p></div></div>` +
    qsOf(lens).map((x, n) => `<fieldset class="q ${lens.cls}"><legend><span class="q-n">${step * 6 + n + 1}</span>${x.q}</legend>
      <div class="likert">${T.scale.map((s, v) => `<label><input type="radio" name="${esc(x.id)}" value="${v + 1}" ${answers[x.id] == v + 1 ? 'checked' : ''}><span>${v + 1}</span><small>${s}</small></label>`).join('')}</div></fieldset>`).join('') +
    `<div class="scan-nav">${step > 0 ? `<button class="btn ghost" data-act="back" type="button">&larr; ${T.back}</button>` : '<span></span>'}
      <button class="btn solid" data-act="next" type="button">${step < 2 ? T.next + ': ' + NB.lenses[step + 1].name : T.seeResults} <span class="arr">&rarr;</span></button></div>
      <p class="scan-msg muted" aria-live="polite"></p>`;
}

scan.addEventListener('change', e => {
  if (e.target.type !== 'radio') return;
  answers[e.target.name] = +e.target.value; store.set('scan', answers);
  $('.scan-progress i', scan).style.width = Math.round(Object.keys(answers).length / (ALL.length * 2) * 100) + '%';
});
scan.addEventListener('click', e => {
  const act = e.target.closest('[data-act]')?.dataset.act; if (!act) return;
  if (act === 'next') {
    const missing = qsOf(NB.lenses[step]).filter(x => !answers[x.id]);
    if (missing.length) { $('.scan-msg', scan).textContent = T.missing(missing.length); return; }
    step++;
  }
  if (act === 'back') step = Math.max(0, step - 1);
  if (act === 'restart') { answers = {}; store.set('scan', answers); step = 0; }
  if (act === 'tomap') { prefillMap(); history.replaceState(null, '', '#map'); show('map'); toTop(); return; }
  if (act === 'copy') return copy(scanSummary(), e.target.closest('button'));
  renderScan(); toTop();
});

function scores() {
  const s = {};
  ALL.forEach(b => { const v = b.questions.map((_, i) => answers[b.name + '|' + i] || 0); s[b.name] = Math.round(((v[0] + v[1]) / 2 - 1) / 4 * 100); });
  return s;
}
function analyse() {
  const s = scores(), ls = {};
  NB.lenses.forEach(l => ls[l.key] = Math.round(l.blocks.reduce((a, b) => a + s[b.name], 0) / 3));
  const sorted = [...ALL].sort((a, b) => s[a.name] - s[b.name]);
  const focus = sorted[0];
  const strongest = Object.keys(ls).sort((a, b) => ls[b] - ls[a])[0];
  const pain = PAINS.find(p => !p.lenses.includes(strongest));
  const accelerators = [...sorted].reverse().filter(b => b.name !== focus.name).slice(0, 2);
  const blockers = sorted.filter(b => b.lens !== focus.lens).slice(0, 2);
  return { s, ls, focus, pain, accelerators, blockers };
}
function resultPyramid(s) {
  const svg = $('#pyr-template').content.firstElementChild.cloneNode(true);
  $$('.t', svg).forEach(t => { t.style.opacity = 0.28 + s[t.dataset.name] / 100 * 0.72; t.removeAttribute('tabindex'); });
  svg.classList.add('static');
  return svg.outerHTML;
}
function renderResults(body) {
  const a = analyse();
  const bars = NB.lenses.map(l => `<div class="res-lens ${l.cls}"><div class="res-lens-h"><b>${l.name}</b><span>${a.ls[l.key]}</span></div>` +
    l.blocks.map(b => `<div class="bar-row"><span>${b.name}</span><div class="bar"><i style="width:${Math.max(4, a.s[b.name])}%"></i></div><em>${a.s[b.name]}</em></div>`).join('') + '</div>').join('');
  const names = arr => arr.map(b => b.name).join(' · ');
  body.innerHTML = `
  <div class="res-top">
    <div class="res-pyr">${resultPyramid(a.s)}<p class="muted" style="text-align:center;font-size:13px;margin-top:8px">${T.legend}</p></div>
    <div>
      <span class="eyebrow">${T.yourResult}</span>
      <h3 class="res-h">${T.startWith} <span style="color:var(--${lensOf(a.focus).cls})">${a.focus.name}</span>.</h3>
      <p class="lead" style="font-size:18px">${a.focus.desc} ${T.lowest(a.s[a.focus.name])}</p>
      <div class="res-cards">
        <div class="res-card"><small>${T.likelyPain}</small><b>${a.pain.pain}</b><span>${a.pain.painText}</span></div>
        <div class="res-card gain"><small>${T.gainAim}</small><b>${a.pain.gain}</b><span>${a.pain.gainText}</span></div>
      </div>
      <div class="res-cards">
        <div class="res-card"><small>${T.watchBlockers}</small><b>${names(a.blockers)}</b></div>
        <div class="res-card"><small>${T.useAcc}</small><b>${names(a.accelerators)}</b></div>
      </div>
    </div>
  </div>
  <div class="res-bars">${bars}</div>
  <div class="scan-nav">
    <button class="btn ghost" data-act="restart" type="button">${T.restart}</button>
    <span class="grow"></span>
    <button class="btn ghost" data-act="copy" type="button">${T.copySummary}</button>
    <button class="btn ghost" data-act="tomap" type="button">${T.toMap}</button>
    <a class="btn solid" href="${T.contactScan}">${T.discuss} <span class="arr">&rarr;</span></a>
  </div>
  <p class="muted" style="font-size:13px;margin-top:18px">${T.disclaimer}</p>`;
}
function scanSummary() {
  const a = analyse();
  return `${T.scanTitle}\n\n${T.focusBlock}: ${a.focus.name} (${a.s[a.focus.name]}/100)\n${T.growingPain}: ${a.pain.pain}\n${T.growthGain}: ${a.pain.gain}\n${T.blockers}: ${a.blockers.map(b => b.name).join(', ')}\n${T.accelerators}: ${a.accelerators.map(b => b.name).join(', ')}\n\n` +
    NB.lenses.map(l => `${l.name} (${a.ls[l.key]}): ` + l.blocks.map(b => `${b.name} ${a.s[b.name]}`).join(', ')).join('\n');
}
if (Object.keys(answers).length === ALL.length * 2) step = 3;
renderScan();

/* =========================================================
   2. PROJECT MAP BUILDER
   ========================================================= */
const mf = $('#map-form');
const blankMap = () => ({ name: '', pain: PAINS[0].pain, focus: T.defaultFocus, blockers: [], accelerators: [], gain: '', weeks: 24 });
let M = store.get('map', blankMap());
if (!byName(M.focus)) M = blankMap();

function fillSelects() {
  $('[name=pain]', mf).innerHTML = PAINS.map(p => `<option>${p.pain}</option>`).join('');
  $('[name=focus]', mf).innerHTML = NB.lenses.map(l => `<optgroup label="${l.name}">${l.blocks.map(b => `<option>${b.name}</option>`).join('')}</optgroup>`).join('');
}
function chips(kind) {
  $(`[data-chips=${kind}]`, mf).innerHTML = ALL.filter(b => b.name !== M.focus).map(b =>
    `<button type="button" class="chip ${lensOf(b).cls}" aria-pressed="${M[kind].includes(b.name)}" data-kind="${kind}" data-name="${b.name}">${b.name}</button>`).join('');
}
function syncForm() {
  $('[name=name]', mf).value = M.name; $('[name=pain]', mf).value = M.pain; $('[name=focus]', mf).value = M.focus;
  $('[name=gain]', mf).value = M.gain; $('[name=weeks]', mf).value = M.weeks; $('.weeks-out', mf).textContent = M.weeks + ' ' + T.weeks;
  chips('blockers'); chips('accelerators');
}
function renderMap() {
  const f = byName(M.focus), lens = lensOf(f);
  const p = PAINS.find(x => x.pain === M.pain) || PAINS[0];
  const gain = M.gain.trim() || p.gain;
  const w = +M.weeks, ph = [Math.round(w * .3), Math.round(w * .3)]; ph.push(w - ph[0] - ph[1]);
  const li = arr => arr.length ? arr.map(n => `<li class="${lensOf(byName(n)).cls}"><i></i>${n}</li>`).join('') : `<li class="empty">${T.noneYet}</li>`;
  $('#map-out').innerHTML = `
    <div class="pm-head"><small>${T.mapLabel}</small><h3>${esc(M.name.trim() || T.yourProject)}</h3></div>
    <div class="pm-flow">
      <div class="pm-node pain"><small>${T.growingPain}</small><b>${p.pain}</b></div>
      <div class="pm-arrow" aria-hidden="true">&rarr;</div>
      <div class="pm-node focus ${lens.cls}"><small>${T.focusOf} · ${lens.name}</small><b>${f.name}</b></div>
      <div class="pm-arrow" aria-hidden="true">&rarr;</div>
      <div class="pm-node gain"><small>${T.growthGain}</small><b>${esc(gain)}</b></div>
    </div>
    <div class="pm-side">
      <div><small>${T.blockersRemove}</small><ul>${li(M.blockers)}</ul></div>
      <div><small>${T.accUse}</small><ul>${li(M.accelerators)}</ul></div>
    </div>
    <div class="pm-phases ${lens.cls}">
      ${T.phases.map((n, i) => `<div style="flex:${ph[i]}"><small>${n} · ${ph[i]} ${T.wks}</small><b>${f.subs[i]}</b><span>${T.phaseQ[i]}</span></div>`).join('')}
    </div>
    <p class="muted" style="font-size:12.5px;margin-top:14px">${T.mapNote}</p>`;
  store.set('map', M);
}
function mapText() {
  const f = byName(M.focus), p = PAINS.find(x => x.pain === M.pain) || PAINS[0];
  return `${T.mapLabel} — ${M.name || T.yourProject}\n\n${T.growingPain}: ${M.pain}\n${T.focusBlock}: ${f.name}\n${T.growthGain}: ${M.gain.trim() || p.gain}\n${T.blockers}: ${M.blockers.join(', ') || '-'}\n${T.accelerators}: ${M.accelerators.join(', ') || '-'}\n${T.timeline}: ${M.weeks} ${T.weeks} (${T.phases.map((n, i) => n + ': ' + f.subs[i]).join(' · ')})`;
}
function prefillMap() {
  const a = analyse();
  M = { ...M, pain: a.pain.pain, focus: a.focus.name, blockers: a.blockers.map(b => b.name), accelerators: a.accelerators.map(b => b.name), gain: '' };
  syncForm(); renderMap();
}
mf.addEventListener('input', e => {
  const n = e.target.name; if (!n) return;
  M[n] = n === 'weeks' ? +e.target.value : e.target.value;
  if (n === 'weeks') $('.weeks-out', mf).textContent = M.weeks + ' ' + T.weeks;
  if (n === 'focus') { M.blockers = M.blockers.filter(x => x !== M.focus); M.accelerators = M.accelerators.filter(x => x !== M.focus); chips('blockers'); chips('accelerators'); }
  renderMap();
});
mf.addEventListener('click', e => {
  const c = e.target.closest('.chip');
  if (c) {
    const arr = M[c.dataset.kind], n = c.dataset.name, i = arr.indexOf(n);
    if (i > -1) arr.splice(i, 1); else if (arr.length < 3) arr.push(n); else { flash(c, T.max3); return; }
    const other = c.dataset.kind === 'blockers' ? 'accelerators' : 'blockers';
    M[other] = M[other].filter(x => x !== n);
    chips('blockers'); chips('accelerators'); renderMap(); return;
  }
  const act = e.target.closest('[data-act]')?.dataset.act;
  if (act === 'map-copy') copy(mapText(), e.target.closest('button'));
  if (act === 'map-print') { document.body.classList.add('print-map'); try { print(); } catch (err) {} setTimeout(() => document.body.classList.remove('print-map'), 500); }
  if (act === 'map-reset') { M = blankMap(); syncForm(); renderMap(); }
});
fillSelects(); syncForm(); renderMap();

/* =========================================================
   3. ENGAGEMENT CONFIGURATOR
   ========================================================= */
const cf = $('#cfg-form');
const C = store.get('cfg', { start: 'block', size: 'mid', lead: true, exp: false, academy: false });
function renderCfg() {
  $$('input', cf).forEach(i => { if (i.type === 'radio') i.checked = C[i.name] === i.value; else i.checked = !!C[i.name]; });
  const s = NB.engagements[C.start] || NB.engagements.block;
  const extra = { small: 0, mid: 2, large: 4 }[C.size] || 0;
  const phases = s.phases.map(p => ({ ...p }));
  if (extra) { phases[0].weeks += Math.round(extra / 2); if (phases[1]) phases[1].weeks += Math.round(extra / 2); }
  const add = [];
  if (C.lead) add.push(T.addLead);
  if (C.exp) add.push(T.addExp);
  if (C.academy) add.push(T.addAcademy);
  const total = phases.reduce((a, p) => a + p.weeks, 0);
  const sizeTxt = T.sizes[C.size];
  $('#cfg-out').innerHTML = `
    <small class="cfg-k">${T.yourCfg}</small>
    <h3>${s.title}</h3>
    <p class="muted">${s.desc} ${T.forOrg(sizeTxt)}</p>
    <div class="cfg-total"><b>${total}</b><span>${T.indicative}</span></div>
    <ol class="cfg-tl">${phases.map((p, i) => `<li><div class="dot">${i + 1}</div><div><b>${p.name}</b> <em>${p.weeks} ${T.wks}</em><p>${p.d}</p></div></li>`).join('')}</ol>
    ${add.length ? `<div class="cfg-add"><small class="cfg-k">${T.addons}</small>${add.map(a => `<div><b>${a[0]}</b><p>${a[1]}</p></div>`).join('')}</div>` : ''}
    <div class="row-btns" style="margin-top:28px"><button class="btn ghost" type="button" data-act="cfg-copy">${T.copy}</button><a class="btn solid" href="${T.contactCfg}">${T.proposal} <span class="arr">&rarr;</span></a></div>
    <p class="muted" style="font-size:12.5px;margin-top:16px">${T.cfgNote}</p>`;
  C._text = `${T.cfgTitle}\n\n${s.title} — ${sizeTxt}\n` + phases.map((p, i) => `${i + 1}. ${p.name} (${p.weeks} ${T.wks})`).join('\n') + (add.length ? `\n${T.addons}: ` + add.map(a => a[0]).join(', ') : '') + `\n${T.total}: ~${total} ${T.weeks}`;
  store.set('cfg', C);
}
cf.addEventListener('change', e => { const i = e.target; C[i.name] = i.type === 'radio' ? i.value : i.checked; renderCfg(); });
$('#cfg-out').addEventListener('click', e => { if (e.target.closest('[data-act=cfg-copy]')) copy(C._text, e.target.closest('button')); });
renderCfg();
}
