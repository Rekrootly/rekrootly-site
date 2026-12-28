#!/usr/bin/env python3
"""Builds rekrootly.com into public/.

  node tools/snapshot.mjs      refresh the bundled role list (fallback when the live list is down)
  python3 build.py             build public/
  python3 build.py --preview F one self-contained HTML file at F, for showing the site before it is live
  python3 check_copy.py        copy rules; must print "hits: 0"

Pages are flat files (roles.html is served at /roles), so /privacy.html links already sent to applicants keep working.
"""
import base64, hashlib, html, json, os, re, shutil, sys
R = os.path.dirname(os.path.abspath(__file__)); S = R + '/src'; P = R + '/public'
e = html.escape
read = lambda f: open(f, encoding='utf-8').read()
LIB = read(S + '/roles-lib.mjs')
REF = re.search(r"REF = '([^']+)'", LIB).group(1)
FIELDS = dict(re.findall(r"(\w+): '([^']+)'", re.search(r'FIELDS = \{(.*?)\};', LIB, re.S).group(1)))
ROLES = json.load(open(S + '/roles.json', encoding='utf-8'))
MAIL = 'admin@rekrootly.com'
COMPANY = 'Daylight Data Group Limited'
COMPANY_LINE = ('Rekrootly is a trading name of <a href="https://daylightdatagroup.com">%s</a>, registered in Scotland, company number SC910016. '
                'Registered office: 1/1 Office 1909, 3 Fitzroy Place, Glasgow, G3&nbsp;7RH.' % COMPANY)

def link(i): return 'https://jobs.micro1.ai/post/%s?referralCode=%s&amp;utm_source=referral&amp;utm_medium=share&amp;utm_campaign=job_referral' % (i, REF)
ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M8.5 7H17v8.5"/></svg>'
cap = lambda t: re.sub(r'icd-10-\w+', lambda m: m[0].upper(), t[:1].upper() + t[1:], flags=re.I)
def rows(rs): return ''.join('<li><a href="%s" target="_blank" rel="noopener"><b>%s</b><small>%s</small><em>%s</em></a></li>' % (link(r['id']), e(r['t']), e(cap(', '.join(r['s'][:2])) or FIELDS[r['f']]), ICON) for r in rs)
def mail(subject, text, cls='btn'): return '<a class="%s" href="mailto:%s?subject=%s">%s</a>' % (cls, MAIL, subject.replace(' ', '%20'), text)

RIB = '<canvas class="ribbon" aria-hidden="true"></canvas>'   # drawn in site.js
def hero(h, lead): return '<section class="page on-dark">%s<div class="w"><h1>%s</h1><p class="lead">%s</p></div></section>' % (RIB, h, lead)
def faq(qs): return ''.join('<details><summary>%s</summary><p>%s</p></details>' % q for q in qs)
def defs(ds): return '<dl class="defs">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % d for d in ds)

STEPS = [
    ('Pick a role that matches your work', 'Each listing sets out the experience, location and hours it needs. Read those first. They are strict about them.'),
    ('Apply on the company’s own site', 'The link takes you straight there. Expect a short interview with an AI recruiter, about 20 to 40 minutes, that you can take any time.'),
    ('The company decides', 'Passing the interview puts you in the running. It isn’t a job offer. If they pick you for a project, you agree the terms with them directly.'),
]
SCENES = [
    # a listing, read line by line
    '<svg viewBox="0 0 340 220" aria-hidden="true"><rect x="70" y="26" width="200" height="190" rx="12" fill="#fff"/><rect x="90" y="46" width="104" height="11" rx="5" fill="#a11422"/><g class="s-scan"><rect x="80" y="70" width="180" height="36" rx="8" fill="#f3e2b8"/></g>'
    + ''.join('<circle cx="100" cy="%d" r="7" fill="none" stroke="#a11422" stroke-width="2.5"/><rect x="118" y="%d" width="%d" height="7" rx="3.5" fill="#6b5f61"/>' % (y, y - 4, w) for y, w in [(88, 118), (132, 92), (176, 106)]) + '</svg>',
    # a recorded interview, voice moving
    '<svg viewBox="0 0 340 220" aria-hidden="true"><rect x="50" y="30" width="240" height="160" rx="14" fill="#160307" stroke="#8d3a43" stroke-width="2"/><circle cx="118" cy="92" r="21" fill="#e0b75c"/><path d="M82 162a36 34 0 0 1 72 0z" fill="#e0b75c"/><circle class="s-rec" cx="268" cy="51" r="6" fill="#ff5a68"/>'
    + ''.join('<rect class="s-bar" style="--i:%d" x="%d" y="%d" width="6" height="%d" rx="3" fill="#fff"/>' % (i, 176 + i * 12, 116 - h // 2, h) for i, h in enumerate([26, 48, 70, 40, 62, 30, 54, 22])) + '</svg>',
    # a pool of people, a few picked
    '<svg viewBox="0 0 340 220" aria-hidden="true">'
    + ''.join('<g transform="translate(%d %d)"><circle cy="-9" r="9" fill="%s"%s/><path d="M-15 18a15 15 0 0 1 30 0z" fill="%s"%s/></g>' % ((58 + c * 45, 52 + r_ * 58) + (('#e0b75c', ' class="s-pick" style="--i:%d"' % PICKS[(r_, c)]) * 2 if (r_, c) in PICKS else ('#8d3a43', '') * 2)) for PICKS in [{(0, 3): 0, (1, 1): 1, (2, 4): 2}] for r_ in range(3) for c in range(6)) + '</svg>',
]
steps = '<ol class="steps">%s</ol>' % ''.join('<li class="rv" style="--i:%d"><div class="scene">%s</div><h3>%s</h3><p>%s</p></li>' % (i, SCENES[i], a, b) for i, (a, b) in enumerate(STEPS))
# Who pays whom: the company pays us; the applicant pays nobody.
FLOW = ('<div class="flow rv"><svg viewBox="0 0 560 190" role="img" aria-label="You apply to the company. The company pays you for your work and pays Rekrootly a referral fee. Nothing goes from you to Rekrootly.">'
        '<path d="M150 62H378" stroke="#121011" stroke-width="2.5" class="dash" transform="rotate(180 264 62)"/><path d="M456 92v52H312" fill="none" stroke="#a11422" stroke-width="2.5" class="dash"/>'
        '<path d="M160 54l-10 8 10 8M322 136l-10 8 10 8" fill="none" stroke="#121011" stroke-width="2.5"/>'
        '<rect x="10" y="32" width="136" height="60" rx="30" fill="#fff"/><text x="78" y="67" text-anchor="middle">You</text>'
        '<rect x="382" y="32" width="168" height="60" rx="30" fill="#121011"/><text x="466" y="67" text-anchor="middle" style="fill:#fff">The company</text>'
        '<rect x="152" y="114" width="156" height="60" rx="30" fill="#a11422"/><text x="230" y="149" text-anchor="middle" style="fill:#fff">Rekrootly</text>'
        '<text class="t2" x="264" y="46" text-anchor="middle">pays you for your work</text><text class="t2" x="382" y="168" text-anchor="middle">referral fee</text></svg></div>')
PAID = ('If you’re hired through our link and complete 10 approved hours, the company pays us a referral fee. '
        'It sets the amount. You never pay us anything, and applying through us doesn’t improve your chances.')
Q_AI = [
    ('Do I need AI experience?', 'Often not. Many roles ask for your professional experience and nothing about AI. Some do ask for earlier annotation work, so check the listing.'),
    ('Who do I apply to?', 'The company running the project. Every role link opens its own application page. We don’t see your application or your interview.'),
    ('What does it cost me?', 'Nothing. You never pay Rekrootly. The company may pay us a referral fee if you’re hired through our link.'),
    ('Is this a job or freelance work?', 'Mostly contract work, by the project. Hours vary and a project can end. A few roles are full-time, and those listings say so. Tax on contract work is usually yours to sort out.'),
    ('What is the interview like?', 'It’s with an AI recruiter, on video, and takes about 20 to 40 minutes. Have two or three real examples from your work ready. micro1 publishes <a href="https://www.micro1.ai/ai-interview-guide" target="_blank" rel="noopener">its own interview guide</a>.'),
    ('I passed the interview. Why have I heard nothing?', 'Passing puts you in the pool for matching roles. Projects then choose from that pool, and some people wait or are never picked. Applying to new roles that fit you gives you more to be considered for.'),
    ('Which countries are the roles open to?', 'It depends on the role. Some are open worldwide, some only to people in one country. The listing says.'),
]
PAID_BAND = '<section class="band gold"><div class="w two"><div class="rv"><h2>How we’re paid</h2><p>%s</p></div>%s</div></section>' % (PAID, FLOW)

def home():
    f = [r for r in ROLES['roles'] if r['f'] == 'health']
    return ('<section class="hero on-dark">%s<div class="w copy"><h1>AI companies need <span class="swap">people</span> who know their job.</h1>'
            '<p class="lead">Pick what you do, see the project work that’s open, and apply straight to the company.</p>'
            '<p class="fee">Free to you. The company may pay us a referral fee if you’re hired through our link.</p></div></section>'
            '<div class="deck w" id="expert-roles"><div class="finder"><div class="fields"><h2>What do you do?</h2><div class="chips" role="group" aria-label="Choose your field"></div></div>'
            '<div class="pane"><div class="top"><span class="num">%d</span><h3>open in healthcare</h3></div><ul class="rows">%s</ul><a class="btn" href="/roles#health">See all %d roles</a></div></div></div>' % (RIB, len(f), rows(f[:5]), len(f))
    + '<section class="band" id="how"><div class="w"><h2 class="rv">How it works</h2><p class="lead rv">The work is checking, correcting and improving what AI systems produce, using what you already know.</p>%s</div></section>' % steps
    + PAID_BAND
    + '<section class="band"><div class="w two"><div class="rv"><h2>Before you apply</h2><p class="lead"><a href="/questions">All questions</a></p></div><div class="rv">%s</div></div></section>' % faq(Q_AI[:5]))

def roles():
    opts = '<option value="">All fields</option>' + ''.join('<option value="%s">%s</option>' % kv for kv in FIELDS.items())
    return (hero('Open AI and data roles', 'Project work for people with real experience in their field. Every link opens the role on the company’s own site, where you apply.')
    + '''<section class="band"><div class="w"><div class="tools"><label for="q">Search<input id="q" type="search" placeholder="Try nurse, tax or Python" autocomplete="off"></label>
<label for="field">Field<select id="field">%s</select></label></div><p class="count" id="count" role="status">The newest open roles</p>
<ul class="rows" id="list">%s</ul><p class="more"><button class="btn line" id="more" type="button" hidden>Show more roles</button></p></div></section>''' % (opts, rows(ROLES['roles'][:30]))
    + '<section class="band soft"><div class="w"><h2>What happens when you apply</h2>%s</div></section>' % steps
    + '''<section class="band"><div class="w two"><h2>Where these roles come from</h2><div><h3>micro1</h3><p>All the roles listed today are run by micro1, which supplies expert-checked training data to AI companies. We’re an independent referrer. We don’t work for micro1 or speak for it.</p>
<p style="margin-top:14px">We add another platform only once we’ve read its referral rules and can send you straight to its roles.</p></div></div></section>'''
    + PAID_BAND)

def about():
    return (hero('About Rekrootly', 'A UK recruitment business that introduces people to project work with AI companies.')
    + '''<section class="band"><div class="w two"><h2>Who you’ll hear from</h2><div><p>If you apply through one of our job listings or email us, we read it and reply with the roles that fit your background.</p>
<div class="who"><img src="/jude-photo.png" alt="Jude Kelly" width="96" height="96"><div><h3>Jude Kelly</h3><p>Director. Our emails to applicants are signed by Jude.</p></div></div></div></div></section>
<section class="band soft"><div class="w two"><h2>What we do and don’t do</h2>%s</div></section>''' % defs([
        ('We point you to the right role', 'We read the listings and link you to ones that match what you’ve done.'),
        ('We don’t hire you for AI projects', 'The company running the project does. We don’t work for it, and we can’t influence its decision.'),
        ('We never charge people looking for work', 'The company running the project pays us.'),
        ('We don’t pass on your details', 'You apply yourself, on the company’s own site. We don’t send your CV to it, or to anyone else.')])
    + '''<section class="band"><div class="w two"><h2>The company behind it</h2><div><p>%s</p><p style="margin-top:14px">The same company runs <a href="https://daylightdatagroup.com">Daylight Data Group</a>, which advises business owners on data licensing. It’s separate work, for businesses rather than people looking for a role.</p></div></div></section>''' % COMPANY_LINE)

def questions():
    return (hero('Questions', 'Straight answers about the work, the application and how we’re paid.')
    + '<section class="band"><div class="w two"><h2>The work and the application</h2><div>%s</div></div></section>' % faq(Q_AI)
    + '<section class="band soft"><div class="w two"><h2>Something else?</h2><div><p>Email us at %s and we’ll reply.</p><div class="acts">%s</div></div></div></section>' % (MAIL, mail('Question', 'Ask a question')))

def privacy():
    b = [('Who we are', '%s It is responsible for your personal data, and is registered with the Information Commissioner’s Office, number ZC316730. For any question about your data, email %s.' % (COMPANY_LINE, MAIL)),
      ('What we collect', 'This website has no forms, accounts or tracking cookies. Our hosting provider keeps standard technical logs, such as IP address and browser type, to run and secure the site. If you email us, we receive your name, email address and whatever you choose to send. If you apply through one of our job listings, we receive the details you enter, such as your name, email address and CV.'),
      ('When you follow a role link', 'Role links open the hiring company’s own site and carry a code that tells it we referred you. If you sign up, that company shows us your progress, such as whether you’ve been matched to a project, so it can work out our referral fee. What you give that company is covered by its own privacy notice.'),
      ('How we use it', 'We use your details only to reply to you, for example to send you the link to an application page or tell you about roles that match your background. We don’t sell your details. We don’t pass them to hiring companies.'),
      ('Why we’re allowed to use it', 'We rely on our legitimate interest in replying to people who contact us or apply through our listings.'),
      ('Who else handles it', 'We use service providers to run our email, applicant tracking and website hosting. They process data on our behalf and only for those purposes. Some may store data outside the UK, with the safeguards the law requires.'),
      ('How long we keep it', 'Only for as long as we need it to reply to you and handle any follow-up. You can ask us to delete it at any time.'),
      ('Your rights', 'You can ask to see, correct or delete the personal data we hold about you, or object to how we use it. Email %s. If you’re unhappy with how we’ve handled your data, you can complain to the Information Commissioner’s Office at ico.org.uk.' % MAIL)]
    return hero('Privacy notice', 'Last updated 28 December 2026') + '<section class="band"><div class="w prose">%s</div></section>' % ''.join('<h2>%s</h2><p>%s</p>' % x for x in b)

PAGES = [  # path, nav label, title, description, body
    ('/', '', 'Rekrootly | AI and data roles for people who know their job', 'Pick your profession and see open project work with AI companies. Apply straight to the company. Free to applicants.', home),
    ('/roles', 'Open roles', 'Open AI and data roles | Rekrootly', 'Search open AI training and data roles by profession: healthcare, law, software, science, languages and more. Apply on the company’s own site.', roles),
    ('/about', 'About', 'About | Rekrootly', 'Who runs Rekrootly, what we do for applicants and how we are paid.', about),
    ('/questions', 'Questions', 'Questions | Rekrootly', 'Answers about AI and data roles, the application interview and how Rekrootly is paid.', questions),
    ('/privacy', '', 'Privacy notice | Rekrootly', 'How Rekrootly handles your personal data.', privacy),
]
def header(cur):
    return ('<header class="top"><div class="w bar"><a href="/"><img src="/logo.png" alt="Rekrootly home" width="179" height="38"></a>'
            '<button class="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button><nav class="main" id="nav" aria-label="Main">%s<a class="btn" href="/#expert-roles">Find your role</a></nav></div></header>'
            % ''.join('<a href="%s"%s>%s</a>' % (p, ' aria-current="page"' if p == cur else '', n) for p, n, *_ in PAGES if n))
FOOT = ('<footer><div class="w"><div><p class="fname">Rekrootly</p><p>%s</p><p>We’re an independent referrer, not a partner or agent of any hiring company. Companies may pay us a referral fee. People looking for work never pay us.</p><p><a href="mailto:%s">%s</a></p></div>'
        '<ul>%s</ul></div></footer>' % (COMPANY_LINE, MAIL, MAIL, ''.join('<li><a href="%s">%s</a></li>' % (p, n or ('Home' if p == '/' else 'Privacy')) for p, n, *_ in PAGES)))
CSS = read(S + '/styles.css')
JS = read(S + '/site.js').replace('__REF__', REF).replace('__FIELDS__', json.dumps(FIELDS))
v = lambda t: hashlib.sha1(t.encode()).hexdigest()[:8]
LD = json.dumps({'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Rekrootly', 'legalName': COMPANY, 'url': 'https://rekrootly.com/', 'logo': 'https://rekrootly.com/logo.png', 'email': MAIL,
                 'parentOrganization': {'@type': 'Organization', 'name': COMPANY, 'url': 'https://daylightdatagroup.com/'}})
def doc(path, title, desc, body, robots=''):
    url = 'https://rekrootly.com' + path
    return '''<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title><meta name="description" content="%s">%s
<link rel="canonical" href="%s"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="Rekrootly"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">
<meta property="og:image" content="https://rekrootly.com/og-image.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#a11422">
<link rel="stylesheet" href="/styles.css?v=%s"><script type="application/ld+json">%s</script></head>
<body><a class="skip" href="#main">Skip to content</a>%s<main id="main">%s</main>%s<script src="/site.js?v=%s" defer></script></body></html>
''' % (e(title), e(desc), robots, url, e(title), e(desc), url, v(CSS), LD, header(path), body, FOOT, v(JS))

def build():
    shutil.rmtree(P, ignore_errors=True); os.makedirs(P)
    for f in ['logo.png', 'logo-email.png', 'jude.png', 'jude-photo.png', 'apple-touch-icon.png', 'og-image.png', 'favicon.svg', 'roles.json']: shutil.copy(S + '/' + f, P)
    shutil.copytree(S + '/fonts', P + '/fonts')
    w = lambda n, t: open(P + '/' + n, 'w', encoding='utf-8').write(t)
    for path, _, title, desc, fn in PAGES: w((path.strip('/') or 'index') + '.html', doc(path, title, desc, fn()))
    w('404.html', doc('/404', 'Page not found | Rekrootly', 'Page not found.', hero('That page isn’t here', 'It may have moved. <a href="/">Go to the home page</a> or <a href="/roles">see open roles</a>.'), '<meta name="robots" content="noindex">'))
    w('styles.css', CSS); w('site.js', JS)
    w('robots.txt', 'User-agent: *\nAllow: /\nSitemap: https://rekrootly.com/sitemap.xml\n')
    w('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % ''.join('<url><loc>https://rekrootly.com%s</loc></url>' % p for p, *_ in PAGES))
    w('_headers', "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; base-uri 'self'; form-action 'none'; frame-ancestors 'none'\n/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n")

def preview(out):
    uri = lambda f, m: 'data:%s;base64,%s' % (m, base64.b64encode(open(S + '/' + f, 'rb').read()).decode())
    css = re.sub(r'url\(/(fonts/[^)]+)\)', lambda m: 'url(%s)' % uri(m[1], 'font/woff2'), CSS) + '[data-page][hidden]{display:none}'
    body = header('') + '<main id="main">%s</main>' % ''.join('<div data-page="%s"%s>%s</div>' % (p, '' if p == '/' else ' hidden', fn()) for p, _, _, _, fn in PAGES) + FOOT
    body = body.replace('src="/logo.png"', 'src="%s"' % uri('logo.png', 'image/png')).replace('src="/jude-photo.png"', 'src="%s"' % uri('jude-photo.png', 'image/png'))
    nav = '''{const go=(p,f)=>{const t=[...document.querySelectorAll('[data-page]')];if(!t.some(x=>x.dataset.page===p))return;t.forEach(x=>x.hidden=x.dataset.page!==p);
document.querySelectorAll('nav.main a').forEach(a=>a.getAttribute('href')===p?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));document.querySelector('nav.main').classList.remove('open');if(p==='/roles')window.rekSetField(f||'');dispatchEvent(new Event('resize'));document.documentElement.style.scrollBehavior='auto';scrollTo(0,0);if(p==='/'&&f)document.getElementById(f)?.scrollIntoView()};
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="/"]');if(!a)return;e.preventDefault();const [p,f]=a.getAttribute('href').split('#');document.startViewTransition&&!matchMedia('(prefers-reduced-motion: reduce)').matches?document.startViewTransition(()=>go(p,f)):go(p,f);history.replaceState(null,'','#'+(p.slice(1)||'home'))});
const h=location.hash.slice(1);if(h&&h!=='home')go('/'+h)}'''
    open(out, 'w', encoding='utf-8').write('<!DOCTYPE html>\n<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Rekrootly site preview</title><meta name="claude:search" content="Private preview of the rebuilt Rekrootly recruitment website. Click through its pages, choose a profession and search open AI and data roles. Crimson, gold and black with a serif headline.">'
      '<style>%s</style></head><body>%s<script>window.REK_ROLES=%s</script><script>%s</script><script>%s</script></body></html>' % (css, body, json.dumps(ROLES, ensure_ascii=False).replace('<', '\\u003c'), JS, nav))

if __name__ == '__main__':
    if '--preview' in sys.argv: preview(sys.argv[sys.argv.index('--preview') + 1])
    else: build()
