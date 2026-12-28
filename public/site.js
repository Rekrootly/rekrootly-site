/* Role finder (home) and full role list (/roles), plus the phone menu. */
{
  const REF = 'b4c05262-bf90-4367-9b47-604a265ad0e3', FIELDS = {"health": "Healthcare", "law": "Law", "software": "Software and AI", "science": "Science and maths", "finance": "Finance and tax", "business": "Business and sales", "trades": "Engineering, trades and claims", "language": "Languages and audio", "design": "Design and media", "education": "Education", "defence": "Defence and security", "general": "General and video tasks"};
  const link = id => `https://jobs.micro1.ai/post/${encodeURIComponent(id)}?referralCode=${REF}&utm_source=referral&utm_medium=share&utm_campaign=job_referral`;
  const $ = (s, r = document) => r.querySelector(s);
  const el = (t, txt, cls) => { const e = document.createElement(t); if (txt != null) e.textContent = txt; if (cls) e.className = cls; return e; };
  const day = d => { const p = d.split('-').map(Number); return p.length === 3 ? new Date(p[0], p[1] - 1, p[2]).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) : ''; };
  const row = r => {
    const li = el('li'), a = el('a');
    a.href = link(r.id); a.target = '_blank'; a.rel = 'noopener';
    const when = day(r.d);
    a.append(el('b', r.t), el('small', [FIELDS[r.f], when && 'posted ' + when].filter(Boolean).join(', ')), el('em', 'View role'));
    li.append(a); return li;
  };

  const btn = $('.menu'), nav = $('nav.main');
  if (btn) btn.addEventListener('click', () => { const o = nav.classList.toggle('open'); btn.setAttribute('aria-expanded', o); });

  let roles = [];
  const count = f => roles.filter(r => r.f === f).length;

  const finder = $('.finder');
  let pick = 'health';
  const drawFinder = () => {
    const chips = $('.chips', finder), rows = $('.rows', finder), all = $('.btn', finder);
    chips.replaceChildren(...Object.keys(FIELDS).filter(count).map(f => {
      const b = el('button', FIELDS[f]); b.type = 'button'; b.append(el('i', count(f)));
      b.setAttribute('aria-pressed', f === pick); b.dataset.f = f; return b;
    }));
    rows.replaceChildren(...roles.filter(r => r.f === pick).slice(0, 4).map(row));
    all.textContent = `See all ${count(pick)} in ${FIELDS[pick].replace(/^(?!AI)./, c => c.toLowerCase())}`; all.href = '/roles#' + pick;
  };
  if (finder) $('.chips', finder).addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    pick = b.dataset.f; drawFinder(); $(`[data-f=${pick}]`, finder).focus({ preventScroll: true });
  });

  const list = $('#list');
  let shown = 30;
  const drawList = () => {
    const q = $('#q').value.trim().toLowerCase().split(/\s+/).filter(Boolean), f = $('#field').value;
    const hit = roles.filter(r => (!f || r.f === f) && q.every(w => (r.t + ' ' + r.s.join(' ') + ' ' + FIELDS[r.f]).toLowerCase().includes(w)));
    list.replaceChildren(...hit.slice(0, shown).map(row));
    $('#count').textContent = hit.length ? `${hit.length} open role${hit.length === 1 ? '' : 's'}, newest first` : 'No open roles match that. Try a broader word, or choose All fields.';
    $('#more').hidden = hit.length <= shown;
  };
  const setField = f => { if (!list) return; $('#field').value = FIELDS[f] ? f : ''; shown = 30; drawList(); };
  window.rekSetField = setField;
  if (list) {
    $('#q').addEventListener('input', () => { shown = 30; drawList(); });
    $('#field').addEventListener('change', () => { shown = 30; drawList(); });
    $('#more').addEventListener('click', () => { const n = shown; shown += 30; drawList(); list.children[n]?.querySelector('a').focus(); });
    addEventListener('hashchange', () => setField(location.hash.slice(1)));
  }
  const start = data => {
    if (!data || !Array.isArray(data.roles) || !data.roles.length) return;
    roles = data.roles.filter(r => FIELDS[r.f]);
    if (finder) drawFinder();
    if (list) { for (const o of $('#field').options) if (o.value) o.textContent = `${FIELDS[o.value]} (${count(o.value)})`; setField(location.hash.slice(1)); }
  };
  if (finder || list) {
    if (window.REK_ROLES) start(window.REK_ROLES);
    else {
      const get = u => fetch(u).then(r => { if (!r.ok) throw 0; return r.json(); });
      get('/api/roles').catch(() => get('/roles.json')).then(start).catch(() => {});
    }
  }
}
