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
def rows(rs): return ''.join('<li><a href="%s" target="_blank" rel="noopener"><b>%s</b><small>%s</small><em>View role</em></a></li>' % (link(r['id']), e(r['t']), FIELDS[r['f']]) for r in rs)
def mail(subject, text, cls='btn'): return '<a class="%s" href="mailto:%s?subject=%s">%s</a>' % (cls, MAIL, subject.replace(' ', '%20'), text)

# The logo's ribbon: crimson folds with one gold edge.
RIB = ('<svg class="rib" viewBox="0 0 1440 640" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
       '<path fill="#7a0c18" d="M0 470C230 330 420 640 760 520S1190 150 1440 210V640H0z"/>'
       '<path fill="#e0b75c" d="M0 560C250 400 450 700 800 566S1230 236 1440 262V282C1236 262 1130 470 812 590S250 440 0 588z"/>'
       '<path fill="#4e0710" d="M0 588C250 440 494 710 812 590S1236 262 1440 282V640H0z"/></svg>')
def hero(h, lead): return '<section class="page on-dark">%s<div class="w"><h1>%s</h1><p class="lead">%s</p></div></section>' % (RIB, h, lead)
def faq(qs): return ''.join('<details><summary>%s</summary><p>%s</p></details>' % q for q in qs)
def defs(ds): return '<dl class="defs">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % d for d in ds)

STEPS = [
    ('Pick a role that matches your work', 'Each listing sets out the experience, location and hours it needs. Read those first. They are strict about them.'),
    ('Apply on the company’s own site', 'The link takes you straight there. Expect a short interview with an AI recruiter, about 20 to 40 minutes, that you can take any time.'),
    ('The company decides', 'Passing the interview puts you in the running. It isn’t a job offer. If they pick you for a project, you agree the terms with them directly.'),
]
steps = '<ol class="steps">%s</ol>' % ''.join('<li><h3>%s</h3><p>%s</p></li>' % s for s in STEPS)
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
Q_SALES = [
    ('Do sales roles cost me anything?', 'No. We never charge people looking for work. The business hiring pays us.'),
    ('Are sales roles commission only?', 'Usually commission-based, sometimes with a base. The listing will say which, before you apply.'),
]
SALES = [
    ('Appointment setters', 'You speak to people who have already shown interest and book them in for a sales call.'),
    ('SDRs', 'You start conversations with businesses that haven’t heard of the company yet, by phone, email or message.'),
    ('Closers', 'You take the booked calls and sell a high-ticket offer, start to finish.'),
]

def home():
    f = [r for r in ROLES['roles'] if r['f'] == 'health'][:4]
    n = sum(r['f'] == 'health' for r in ROLES['roles'])
    return ('''<section class="hero on-dark">%s<div class="w"><div>
<h1>AI companies need people who know their job.</h1>
<p class="lead">Nurses, lawyers, engineers, teachers, translators. Pick what you do, see the project work that’s open, and apply straight to the company.</p>
<p class="fee">Free to you. The company may pay us a referral fee if you’re hired through our link.</p></div>
<div class="finder" id="expert-roles"><h2>What do you do?</h2><div class="chips" role="group" aria-label="Choose your field"></div>
<ul class="rows">%s</ul><a class="btn" href="/roles#health">See all %d in healthcare</a></div></div></section>''' % (RIB, rows(f), n)
    + '<section class="band"><div class="w"><h2>How it works</h2><p class="lead">The work is checking, correcting and improving what AI systems produce, using what you already know.</p>%s</div></section>' % steps
    + '<section class="band gold"><div class="w two"><h2>How we’re paid</h2><p style="margin:0">%s</p></div></section>' % PAID
    + '''<section class="pair" id="businesses"><div class="black on-dark"><h2>Looking for sales work?</h2><p>We also recruit commission-based setters, SDRs and closers. See what each job involves and what we’ll tell you before you apply.</p><div class="acts"><a class="btn" href="/sales-roles">Sales roles</a></div></div>
<div class="soft"><h2>Hiring sales people?</h2><p>We’ve sold high-ticket offers, managed the people who sell them and recruited for them. Tell us the offer and we’ll tell you who it needs.</p><div class="acts"><a class="btn" href="/hire">Hire through Rekrootly</a></div></div></section>'''
    + '<section class="band"><div class="w two"><div><h2>Before you apply</h2><p class="lead"><a href="/questions">All questions</a></p></div><div>%s</div></div></section>' % faq(Q_AI[:5]))

def roles():
    opts = '<option value="">All fields</option>' + ''.join('<option value="%s">%s</option>' % kv for kv in FIELDS.items())
    return (hero('Open AI and data roles', 'Project work for people with real experience in their field. Every link opens the role on the company’s own site, where you apply.')
    + '''<section class="band"><div class="w"><div class="tools"><label for="q">Search<input id="q" type="search" placeholder="Try nurse, tax or Python" autocomplete="off"></label>
<label for="field">Field<select id="field">%s</select></label></div><p class="count" id="count" role="status">The newest open roles</p>
<ul class="rows" id="list">%s</ul><p class="more"><button class="btn line" id="more" type="button" hidden>Show more roles</button></p></div></section>''' % (opts, rows(ROLES['roles'][:30]))
    + '<section class="band soft"><div class="w"><h2>What happens when you apply</h2>%s</div></section>' % steps
    + '''<section class="band"><div class="w two"><h2>Where these roles come from</h2><div><h3>micro1</h3><p>All the roles listed today are run by micro1, which supplies expert-checked training data to AI companies. We’re an independent referrer. We don’t work for micro1 or speak for it.</p>
<p style="margin-top:14px">We add another platform only once we’ve read its referral rules and can send you straight to its roles.</p></div></div></section>'''
    + '<section class="band gold"><div class="w two"><h2>How we’re paid</h2><p style="margin:0">%s</p></div></section>' % PAID)

def sales():
    return (hero('Sales roles, explained before you apply', 'We recruit commission-based sales people for growing businesses. You should know how the offer sells and how you’re paid before you give it any of your time.')
    + '<section class="band"><div class="w two"><div><h2>Open now</h2></div><div><h3>No sales roles are open today.</h3><p>When a business asks us to fill one, it’s listed on this page. If you’d like to hear about it, email us with what you’ve sold, how leads reached you and what you want next.</p><div class="acts">%s</div><p style="margin-top:14px">Or write to %s.</p></div></div></section>' % (mail('Sales work', 'Email us about sales work'), MAIL)
    + '<section class="band black on-dark"><div class="w two"><h2>The jobs we recruit for</h2>%s</div></section>' % defs(SALES)
    + '<section class="band"><div class="w two"><h2>What a listing will tell you</h2>%s</div></section>' % defs([
        ('What you’d be selling', 'The offer, its price range and who buys it.'),
        ('Where the leads come from', 'Booked calls, warm leads or cold outreach, and who pays for them.'),
        ('How you’re paid', 'The commission, any base, when it’s paid and what happens on a refund.'),
        ('What the business expects', 'Hours, tools, training and who you’d report to.')])
    + '<section class="band gold"><div class="w two"><h2>How we’re paid</h2><p style="margin:0">The business hiring pays us. You never pay us anything.</p></div></section>')

def hire():
    return (hero('Hire sales people who suit your offer', 'Rekrootly is built on more than a decade in high-ticket sales: as a rep, a sales manager, a coach and a recruiter.')
    + '<section class="band"><div class="w two"><div><h2>Who we find</h2><p class="lead">A strong closer in one business can fail in the next. We start with how you sell, then look for the person.</p></div>%s</div></section>' % defs([
        ('Appointment setters', 'For warm and inbound pipelines.'), ('SDRs', 'For cold outbound.'), ('Closers', 'For high-ticket offers.')])
    + '<section class="band black on-dark"><div class="w two"><div><h2>What to tell us</h2><p class="lead">Applicants will ask all of this, so we ask you first.</p><div class="acts">%s</div><p style="margin-top:14px">Or write to %s.</p></div>%s</div></section>' % (mail('Hiring sales people', 'Email us about a role'), MAIL, defs([
        ('The offer', 'What you sell, what it costs and who buys it.'),
        ('The leads', 'Where they come from, how many there are and who pays for them.'),
        ('The pay', 'Commission, any base, and when it’s paid.'),
        ('What’s working now', 'Who sells today, and what you’d like the new person to take on.')])))

def about():
    return (hero('About Rekrootly', 'A UK recruitment business for two kinds of work: expert roles on AI projects, and commission-based sales.')
    + '''<section class="band"><div class="w two"><h2>Who you’ll hear from</h2><div><p>If you apply through one of our job listings or email us, we read it and reply with the roles that fit your background.</p>
<div class="who"><img src="/jude-photo.png" alt="Jude Kelly" width="96" height="96"><div><h3>Jude Kelly</h3><p>Director. Our emails to applicants are signed by Jude.</p></div></div></div></div></section>
<section class="band soft"><div class="w two"><h2>What we do and don’t do</h2>%s</div></section>''' % defs([
        ('We point you to the right role', 'We read the listings and link you to ones that match what you’ve done.'),
        ('We don’t hire you for AI projects', 'The company running the project does. We don’t work for it, and we can’t influence its decision.'),
        ('We never charge people looking for work', 'The company or business hiring pays us.'),
        ('We don’t pass on your details without asking', 'For AI roles, you apply yourself on the company’s own site and we don’t send it your CV. For sales roles, we ask you before we put you forward to a business.')])
    + '''<section class="band"><div class="w two"><h2>The company behind it</h2><div><p>%s</p><p style="margin-top:14px">The same company runs <a href="https://daylightdatagroup.com">Daylight Data Group</a>, which advises business owners on data licensing. It’s separate work, for businesses rather than people looking for a role.</p></div></div></section>''' % COMPANY_LINE)

def questions():
    return (hero('Questions', 'Straight answers about the work, the application and how we’re paid.')
    + '<section class="band"><div class="w two"><h2>AI and data roles</h2><div>%s</div></div></section><section class="band soft"><div class="w two"><h2>Sales roles</h2><div>%s</div></div></section>' % (faq(Q_AI), faq(Q_SALES))
    + '<section class="band"><div class="w two"><h2>Something else?</h2><div><p>Email us at %s and we’ll reply.</p><div class="acts">%s</div></div></div></section>' % (MAIL, mail('Question', 'Ask a question')))

def privacy():
    b = [('Who we are', '%s It is responsible for your personal data, and is registered with the Information Commissioner’s Office, number ZC316730. For any question about your data, email %s.' % (COMPANY_LINE, MAIL)),
      ('What we collect', 'This website has no forms, accounts or tracking cookies. Our hosting provider keeps standard technical logs, such as IP address and browser type, to run and secure the site. If you email us, we receive your name, email address and whatever you choose to send. If you apply through one of our job listings, we receive the details you enter, such as your name, email address and CV.'),
      ('When you follow a role link', 'Role links open the hiring company’s own site and carry a code that tells it we referred you. If you sign up, that company shows us your progress, such as whether you’ve been matched to a project, so it can work out our referral fee. What you give that company is covered by its own privacy notice.'),
      ('How we use it', 'We use your details only to reply to you, for example to send you the link to an application page or tell you about roles that match your background. We don’t sell your details. We don’t pass them to the companies running AI projects. If you’re interested in a sales role, we ask you before we share your details with the business hiring.'),
      ('Why we’re allowed to use it', 'We rely on our legitimate interest in replying to people who contact us or apply through our listings.'),
      ('Who else handles it', 'We use service providers to run our email, applicant tracking and website hosting. They process data on our behalf and only for those purposes. Some may store data outside the UK, with the safeguards the law requires.'),
      ('How long we keep it', 'Only for as long as we need it to reply to you and handle any follow-up. You can ask us to delete it at any time.'),
      ('Your rights', 'You can ask to see, correct or delete the personal data we hold about you, or object to how we use it. Email %s. If you’re unhappy with how we’ve handled your data, you can complain to the Information Commissioner’s Office at ico.org.uk.' % MAIL)]
    return hero('Privacy notice', 'Last updated 28 December 2026') + '<section class="band"><div class="w prose">%s</div></section>' % ''.join('<h2>%s</h2><p>%s</p>' % x for x in b)

PAGES = [  # path, nav label, title, description, body
    ('/', '', 'Rekrootly | AI and data roles, and sales recruitment', 'Find project work for AI companies that matches your profession, and commission-based sales roles. Free to applicants. A UK recruitment business.', home),
    ('/roles', 'AI and data roles', 'Open AI and data roles | Rekrootly', 'Search open AI training and data roles by profession: healthcare, law, software, science, languages and more. Apply on the company’s own site.', roles),
    ('/sales-roles', 'Sales roles', 'Sales roles | Rekrootly', 'Commission-based setter, SDR and closer roles, with the offer, the leads and the pay explained before you apply.', sales),
    ('/hire', 'For businesses', 'Hire sales people | Rekrootly', 'Recruitment for commission-based setters, SDRs and closers, built on more than a decade in high-ticket sales.', hire),
    ('/about', 'About', 'About | Rekrootly', 'Who runs Rekrootly, what we do for applicants and how we are paid.', about),
    ('/questions', 'Questions', 'Questions | Rekrootly', 'Answers about AI and data roles, the application interview, sales roles and how Rekrootly is paid.', questions),
    ('/privacy', '', 'Privacy notice | Rekrootly', 'How Rekrootly handles your personal data.', privacy),
]
def header(cur):
    return ('<header class="top"><div class="w bar"><a href="/"><img src="/logo.png" alt="Rekrootly home" width="179" height="38"></a>'
            '<button class="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button><nav class="main" id="nav" aria-label="Main">%s</nav></div></header>'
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
document.querySelectorAll('nav.main a').forEach(a=>a.getAttribute('href')===p?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));document.querySelector('nav.main').classList.remove('open');if(p==='/roles')window.rekSetField(f||'');document.documentElement.style.scrollBehavior='auto';scrollTo(0,0)};
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="/"]');if(!a)return;e.preventDefault();const [p,f]=a.getAttribute('href').split('#');go(p,f);history.replaceState(null,'','#'+(p.slice(1)||'home'))});
const h=location.hash.slice(1);if(h&&h!=='home')go('/'+h)}'''
    open(out, 'w', encoding='utf-8').write('<!DOCTYPE html>\n<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Rekrootly site preview</title><meta name="claude:search" content="Private preview of the rebuilt Rekrootly recruitment website. Click through its pages, choose a profession and search open AI and data roles. Crimson, gold and black with a serif headline.">'
      '<style>%s</style></head><body>%s<script>window.REK_ROLES=%s</script><script>%s</script><script>%s</script></body></html>' % (css, body, json.dumps(ROLES, ensure_ascii=False).replace('<', '\\u003c'), JS, nav))

if __name__ == '__main__':
    if '--preview' in sys.argv: preview(sys.argv[sys.argv.index('--preview') + 1])
    else: build()
