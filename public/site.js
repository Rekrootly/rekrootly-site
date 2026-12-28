/* Role finder (home) and full role list (/roles), plus the phone menu. */
{
  const REF = 'b4c05262-bf90-4367-9b47-604a265ad0e3', FIELDS = {"health": "Healthcare", "law": "Law", "software": "Software and AI", "science": "Science and maths", "finance": "Finance and tax", "business": "Business and sales", "trades": "Engineering, trades and claims", "language": "Languages and audio", "design": "Design and media", "education": "Education", "defence": "Defence and security", "general": "General and video tasks"};
  const link = id => `https://jobs.micro1.ai/post/${encodeURIComponent(id)}?referralCode=${REF}&utm_source=referral&utm_medium=share&utm_campaign=job_referral`;
  const $ = (s, r = document) => r.querySelector(s);
  const el = (t, txt, cls) => { const e = document.createElement(t); if (txt != null) e.textContent = txt; if (cls) e.className = cls; return e; };
  const day = d => { const p = d.split('-').map(Number); return p.length === 3 ? new Date(p[0], p[1] - 1, p[2]).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) : ''; };
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M8.5 7H17v8.5"/></svg>';
  const row = (r, i) => {
    const li = el('li'), a = el('a'), go = el('em'), when = day(r.d);
    li.style.setProperty('--i', Math.min(i, 12)); go.innerHTML = ICON;
    a.href = link(r.id); a.target = '_blank'; a.rel = 'noopener';
    a.append(el('b', r.t), el('small', [r.s.slice(0, 2).join(', ').replace(/^./, c => c.toUpperCase()).replace(/icd-10-(\w+)/gi, x => x.toUpperCase()), when && 'posted ' + when].filter(Boolean).join('. ').replace(/\. p/, '. P')), go);
    li.append(a); return li;
  };
  const deal = (ul, items) => { ul.classList.remove('deal'); ul.replaceChildren(...items); void ul.offsetWidth; ul.classList.add('deal'); };

  const btn = $('.menu'), nav = $('nav.main');
  if (btn) btn.addEventListener('click', () => { const o = nav.classList.toggle('open'); btn.setAttribute('aria-expanded', o); });

  let roles = [];
  const count = f => roles.filter(r => r.f === f).length;

  const finder = $('.finder'), PEOPLE = { health: 'nurses', law: 'lawyers', software: 'engineers', science: 'scientists', finance: 'accountants', business: 'marketers', trades: 'inspectors', language: 'linguists', design: 'designers', education: 'teachers', defence: 'analysts', general: 'people' };
  let pick = 'health', num = finder ? parseInt($('.num', finder).textContent, 10) || 0 : 0, tick = 0;   // roll from the number already on the page, never from 0
  const glide = () => { const b = $('[aria-pressed=true]', finder), g = $('.glide', finder); if (b) { g.style.transform = `translate(${b.offsetLeft}px,${b.offsetTop}px)`; g.style.width = b.offsetWidth + 'px'; g.style.height = b.offsetHeight + 'px'; } };
  const roll = to => {
    const out = $('.num', finder), from = num, t0 = performance.now(), id = ++tick; num = to;
    if (calm) { out.textContent = to; return; }
    const step = t => { if (id !== tick) return; const k = Math.min(1, Math.max(0, (t - t0) / 600)); out.textContent = Math.round(from + (to - from) * (1 - (1 - k) ** 3)); if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step); setTimeout(() => { if (id === tick) out.textContent = to; }, 750);
  };
  const say = word => {
    const box = $('.swap'); if (!box) return;
    box.setAttribute('aria-label', word); box.classList.remove('go');
    box.replaceChildren(...[...word].map((c, i) => { const x = el('span', c); x.setAttribute('aria-hidden', 'true'); x.style.setProperty('--i', i); return x; }));
    void box.offsetWidth; box.classList.add('go');
  };
  const show = () => {
    for (const b of finder.querySelectorAll('button')) b.setAttribute('aria-pressed', b.dataset.f === pick);
    glide(); roll(count(pick)); $('.what', finder).textContent = `open role${count(pick) === 1 ? '' : 's'} in ` + FIELDS[pick].replace(/^(?!AI)./, c => c.toLowerCase());
    deal($('.rows', finder), roles.filter(r => r.f === pick).slice(0, 5).map(row));
    const all = $('.btn', finder); all.textContent = `See all ${count(pick)} roles`; all.href = '/roles#' + pick;
  };
  const drawFinder = () => {
    $('.chips', finder).replaceChildren(el('div', null, 'glide'), ...Object.keys(FIELDS).filter(count).map(f => {
      const b = el('button', FIELDS[f]); b.type = 'button'; b.append(el('i', count(f))); b.dataset.f = f; return b;
    }));
    show();
    if (window.ResizeObserver) { const watch = new ResizeObserver(glide); watch.observe($('.chips', finder)); }
    document.fonts?.ready.then(glide);
  };
  if (finder) $('.chips', finder).addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b || b.dataset.f === pick) return;
    pick = b.dataset.f; say(PEOPLE[pick]); show();
    const box = $('.chips', finder); if (box.scrollWidth > box.clientWidth) box.scrollTo({ left: b.offsetLeft - 40, behavior: calm ? 'auto' : 'smooth' });
  });

  const list = $('#list');
  let shown = 30;
  const drawList = () => {
    const q = $('#q').value.trim().toLowerCase().split(/\s+/).filter(Boolean), f = $('#field').value;
    const hit = roles.filter(r => (!f || r.f === f) && q.every(w => (r.t + ' ' + r.s.join(' ') + ' ' + FIELDS[r.f]).toLowerCase().includes(w)));
    deal(list, hit.slice(0, shown).map(row));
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
  /* Says when the list was last read from the source, and owns up when it's an old copy. */
  const fresh = iso => {
    const at = new Date(iso); if (isNaN(at)) return;
    const age = (Date.now() - at) / 864e5, week = new Date(at - 7 * 864e5).toISOString().slice(0, 10), added = roles.filter(r => r.d >= week).length;
    const date = at.toLocaleDateString('en-GB', { day: 'numeric', month: 'long' }), time = at.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
    const text = age > 2 ? `List last checked on ${date}. Some of these roles may have closed since.`
      : `List checked ${at.toDateString() === new Date().toDateString() ? 'today' : 'on ' + date} at ${time}. ${added} roles posted in the last 7 days.`;
    for (const x of document.querySelectorAll('.fresh')) { x.textContent = text; x.classList.toggle('old', age > 2); }
  };
  const start = data => {
    if (!data || !Array.isArray(data.roles) || !data.roles.length) return;
    roles = data.roles.filter(r => FIELDS[r.f]);
    fresh(data.updated);
    if (finder) drawFinder();
    if (list) { for (const o of $('#field').options) if (o.value) o.textContent = `${FIELDS[o.value]} (${count(o.value)})`; setField(location.hash.slice(1)); }
  };

  /* Sections settle in as you reach them. Anything already on screen is left alone. */
  if (!calm && window.IntersectionObserver) {
    const seen = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.remove('pre'); seen.unobserve(x.target); } }), { rootMargin: '0px 0px -8% 0px' });
    for (const x of document.querySelectorAll('.rv')) if (x.getBoundingClientRect().top > innerHeight) { x.classList.add('pre'); seen.observe(x); }
  }

  /* The journey line fills as you read down it. */
  for (const path of document.querySelectorAll('.path')) {
    const steps = [...path.children];
    const fill = () => {
      const r = path.getBoundingClientRect(); if (!r.height) return;
      const y = innerHeight * .62 - r.top; path.style.setProperty('--p', Math.min(1, Math.max(0, y / r.height)));
      for (const li of steps) li.classList.toggle('on', li.offsetTop + 12 < y);
    };
    addEventListener('scroll', fill, { passive: true }); addEventListener('resize', fill); fill();
  }

  /* The ribbon: a twisting band, crimson on its face and gold on its back, like the logo. */
  const mix = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k));
  for (const cv of document.querySelectorAll('canvas.ribbon')) {
    const g = cv.getContext('2d'); let W = 0, H = 0, on = true, raf = 0;
    // One thin column at a time, each with its own top-to-bottom gradient, so the fold shades smoothly.
    const rgb = (face, k) => `rgb(${face ? mix([58, 4, 13], [222, 52, 66], k) : mix([112, 74, 22], [252, 226, 158], k)})`;
    const draw = t => {
      g.clearRect(0, 0, W, H);
      const wide = Math.min(H * .26, W < 700 ? 90 : 150), sway = .4 * Math.sin(t * .31);
      for (let x = 0; x < W; x++) {
        const u = x / W, y = H * (1.04 - .3 * u - .52 * u ** 3) + H * .07 * Math.sin(u * 5 + t * .38);
        const tw = (u - .4) * 5 + sway + .35 * Math.sin(u * 6 - t * .27), c = Math.cos(tw), n = Math.sin(tw);
        const half = Math.max(1, Math.abs(c) * wide * (.6 + .4 * Math.sin(u * 2.4 + .5))), face = c > 0, lit = .1 + .32 * Math.abs(c);
        const f = g.createLinearGradient(0, y - half, 0, y + half), m = Math.min(.9, Math.max(.1, .5 + n * .42));
        f.addColorStop(0, rgb(face, lit)); f.addColorStop(m * .55, rgb(face, lit + .16)); f.addColorStop(m, rgb(face, Math.min(1, lit + .56))); f.addColorStop(m + (1 - m) * .5, rgb(face, lit + .1)); f.addColorStop(1, rgb(face, lit * .5));
        g.fillStyle = f; g.fillRect(x, y - half, 1, half * 2);
        g.fillStyle = face ? 'rgba(240,205,120,.75)' : 'rgba(255,240,200,.6)'; g.fillRect(x, y + (face ? half - 2.2 : -half), 1, 2.2);
      }
    };
    const size = () => { const r = cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2); W = r.width; H = r.height; if (!W) return; cv.width = W * d; cv.height = H * d; g.setTransform(d, 0, 0, d, 0, 0); draw(calm ? 4 : performance.now() / 1000 + 4); };
    let last = 0;
    const loop = ms => { raf = 0; if (!on || document.hidden || !W) return; if (ms - last > 30) { last = ms; draw(ms / 1000 + 4); } raf = requestAnimationFrame(loop); };
    const go = () => { if (!calm && !raf) raf = requestAnimationFrame(loop); };
    new ResizeObserver(() => { size(); go(); }).observe(cv);
    new IntersectionObserver(es => { on = es[es.length - 1].isIntersecting; if (on) go(); }).observe(cv);
    document.addEventListener('visibilitychange', go);
  }

  // Interview warm-up: 15 seconds to think, 90 to speak. A timer only; nothing is recorded, stored or sent.
  const warm = $('.warm');
  if (warm) {
    const qs = JSON.parse(warm.dataset.q), say = $('.wt', warm), bar = $('.wbar i', warm), go = $('.wgo', warm), check = $('.wcheck', warm);
    let at = 0, timer = 0;
    const stop = (text, label) => { clearInterval(timer); timer = 0; bar.style.transform = 'scaleX(0)'; say.textContent = text; go.textContent = label; };
    const phase = (secs, text, done) => {
      const t0 = performance.now(); clearInterval(timer); say.textContent = text;
      timer = setInterval(() => { const p = (performance.now() - t0) / 1000 / secs; bar.style.transform = `scaleX(${Math.min(1, p)})`; if (p >= 1) done(); }, 200);
    };
    const finish = text => { stop(text, 'Try it again'); check.hidden = false; };
    const clear = () => { check.hidden = true; for (const x of check.querySelectorAll('input')) x.checked = false; };
    go.addEventListener('click', () => {
      if (timer) return finish('Done. Check yourself against the list.');
      clear(); go.textContent = 'I’ve finished';
      phase(15, 'Think: pick one real situation.', () => phase(90, 'Speak now, out loud.', () => finish('That’s 90 seconds. Check yourself against the list.')));
    });
    $('.wnext', warm).addEventListener('click', () => { at = (at + 1) % qs.length; $('.wq', warm).textContent = qs[at]; clear(); stop('Press start when you’re ready.', 'Start'); });
  }

  if (finder || list) {
    if (window.REK_ROLES) start(window.REK_ROLES);
    else {
      const get = u => fetch(u).then(r => { if (!r.ok) throw 0; return r.json(); });
      get('/api/roles').catch(() => get('/roles.json')).then(start).catch(() => {});
    }
  }
}
