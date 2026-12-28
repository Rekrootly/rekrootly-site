#!/usr/bin/env python3
"""Builds rekrootly.com into public/.

  node tools/snapshot.mjs      refresh the bundled role list (fallback when the live list is down)
  python3 build.py             build public/
  python3 build.py --preview F one self-contained HTML file at F, for showing the site before it is live
  python3 check_copy.py        copy rules; must print "hits: 0"

Pages are flat files (roles.html is served at /roles), so /privacy.html links already sent to applicants keep working.
"""
import base64, datetime, hashlib, html, json, os, re, shutil, sys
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
    ('Apply on the company’s own site', 'The link takes you straight there. Then comes a recorded interview with an AI recruiter, usually 20 to 40 minutes. Many people find it harder than they expected, so <a href="/interview-training">train for it first</a>.'),
    ('The company decides', 'Passing the interview puts you in the running. It isn’t a job offer. If they pick you for a project, you agree the terms with them directly.'),
]
NEXT = '<p class="acts"><a class="btn" href="/interview-training">Take the interview training</a><a class="btn line" href="/what-to-expect">See the full journey</a></p>'
PREP = '<p class="prep">Applying includes an AI interview, and you get one attempt per role. <a href="/interview-training">Take our free interview training</a> before you start.</p>'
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
    ('What is the interview like?', 'It’s with an AI recruiter, on video, and usually takes 20 to 40 minutes. The questions can go deeper than the listing suggests. Do a free practice one and have a few real examples from your work ready. <a href="/interview-training">How to prepare</a>'),
    ('The interview froze or won’t load. What do I do?', 'Use Chrome on a computer, open the link in a private window and turn off any VPN or ad blocker. <a href="/what-to-expect#problems">All the common problems and fixes</a>'),
    ('I passed the interview. Why have I heard nothing?', 'Passing puts you in the pool for matching roles. Projects then choose from that pool, and some people wait or are never picked. Applying to new roles that fit you gives you more to be considered for.'),
    ('Which countries are the roles open to?', 'It depends on the role. Some are open worldwide, some only to people in one country. The listing says. micro1 also can’t hire people living in Afghanistan, Belarus, China, Cuba, DR Congo, Ethiopia, Hong Kong, Iran, Iraq, Libya, Macao, Myanmar, North Korea, Russia, Somalia, South Sudan, Sudan, Syria, Ukraine, Venezuela or Yemen.'),
]
ON = datetime.date.fromisoformat(ROLES['updated'][:10])
FRESH = '<p class="fresh" role="note">List checked on %d %s.</p>' % (ON.day, ON.strftime('%B %Y'))   # site.js replaces this with the live time
PAID_BAND = '<section class="band gold"><div class="w two"><div class="rv"><h2>How we’re paid</h2><p>%s</p></div>%s</div></section>' % (PAID, FLOW)

def home():
    f = [r for r in ROLES['roles'] if r['f'] == 'health']
    return ('<section class="hero on-dark">%s<div class="w copy"><h1>AI companies need <span class="swap">people</span> who know their job.</h1>'
            '<p class="lead">Pick what you do, see the project work that’s open, and apply straight to the company.</p>'
            '<p class="fee">Free to you. The company may pay us a referral fee if you’re hired through our link.</p></div></section>'
            '<div class="deck w" id="expert-roles"><div class="finder"><div class="fields"><h2>What do you do?</h2><div class="chips" role="group" aria-label="Choose your field"></div></div>'
            '<div class="pane"><h3 class="top"><span class="num">%d</span> <span class="what">open roles in healthcare</span></h3><ul class="rows">%s</ul><a class="btn" href="/roles#health">See all %d roles</a>%s</div></div>%s</div>' % (RIB, len(f), rows(f[:5]), len(f), PREP, FRESH)
    + '<section class="band" id="how"><div class="w"><h2 class="rv">How it works</h2><p class="lead rv">The work is checking, correcting and improving what AI systems produce, using what you already know.</p>%s%s</div></section>' % (steps, NEXT)
    + PAID_BAND
    + '<section class="band"><div class="w two"><div class="rv"><h2>Before you apply</h2><p class="lead"><a href="/questions">All questions</a></p></div><div class="rv">%s</div></div></section>' % faq(Q_AI[:6]))

def roles():
    opts = '<option value="">All fields</option>' + ''.join('<option value="%s">%s</option>' % kv for kv in FIELDS.items())
    return (hero('Open AI and data roles', 'Project work for people with real experience in their field. Every link opens the role on the company’s own site, where you apply.')
    + '''<section class="band"><div class="w"><div class="tools"><label for="q">Search<input id="q" type="search" placeholder="Try nurse, tax or Python" autocomplete="off"></label>
<label for="field">Field<select id="field">%s</select></label></div><p class="count" id="count" role="status">The newest open roles</p>%s%s
<ul class="rows" id="list">%s</ul><p class="more"><button class="btn line" id="more" type="button" hidden>Show more roles</button></p></div></section>''' % (opts, FRESH, PREP, rows(ROLES['roles'][:30]))
    + '<section class="band soft"><div class="w"><h2>What happens when you apply</h2>%s%s</div></section>' % (steps, NEXT)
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

ext = lambda u, t: '<a href="%s" target="_blank" rel="noopener">%s</a>' % (u, t)
TALENT = ext('https://talent.micro1.ai/login', 'micro1 dashboard')
SUPPORT = '<a href="mailto:support@micro1.ai">support@micro1.ai</a>'
FIXES = ext('https://www.micro1.ai/experts-guide/interview-troubleshooting-guide', 'troubleshooting guide')
JOURNEY = [  # step, how long, what happens. Every fact is from micro1's own pages (see README).
    ('Pick one role and read it closely', 'Before you apply', 'Check the country, the experience and the hours. Roles open only to one country are strict about it. You get one interview attempt per listing, so start with the one that fits you best.'),
    ('Apply on micro1’s site', 'Same day', 'Our link opens the role there. Use one email address and keep to it. micro1 allows one account per person, and a second one causes problems later.'),
    ('Take the AI interview', 'Usually 20 to 40 minutes, so set aside an hour', 'You choose the time. <a href="/interview-training">Do our short training first</a>, then take it within a day or two while the listing is fresh. Check your invitation email for a deadline. Your dashboard shows “Interview pending” until it’s done, and the link stops working when the role closes.'),
    ('Get your result', 'Often straight away, usually within 48 hours', 'If you don’t meet the bar for that role, you can ask for written feedback from your dashboard and apply for a different one.'),
    ('Prove who you are', 'Once you’ve passed', 'micro1 asks for a photo of your passport, driving licence or national ID, and a selfie. An outside company, Veriff, runs the check.'),
    ('Wait to be picked', 'As long as 30 days for each role', 'A hiring manager chooses from everyone who passed. This is where most of the waiting happens, and not everyone is picked. Keep applying to other roles that fit.'),
    ('Accept the offer and set up', 'At your own pace', 'If you’re selected, micro1 emails you. You see the pay before you accept, and saying no doesn’t count against you. Then you sign the contract, set up payment and work through a checklist. <a href="#matched">What happens after you’re matched</a>'),
    ('Do the work and get paid', 'Paid twice a month', 'Most projects ask for 15 to 20 hours a week. Work done from the 1st to the 15th is paid around the 20th. Work from the 16th to the end of the month is paid around the 5th.'),
]
ASKS = ['Tell me about a time you disagreed with a colleague.', 'Walk me through how you’d check this for mistakes.', 'What would you do if the information was incomplete?']
SETUP = [
    ('Set aside an hour', 'Most take 20 to 40 minutes, but some run longer. Don’t squeeze it in before something else.'),
    ('Use a computer with Chrome', 'A laptop or desktop, not a phone. Check the camera and microphone, sit somewhere quiet, and turn off your VPN and ad blocker.'),
    ('Get ready to share your screen', 'You share all of it, so close anything private first. When the prompt appears, choose “Entire Screen”.'),
    ('Close your AI tools and other tabs', 'The answers have to be yours. micro1 checks for outside help.'),
    ('Practise your first minute', 'Many interviews open by asking about you. Say what you do, how long you’ve done it, and why it fits this role.'),
]
DURING = [
    ('The question has three parts', 'Common. Say the parts back in your own words, then answer them one at a time.'),
    ('You didn’t understand it', 'Ask Zara to explain or to put it more simply. If it’s still unclear, say how you’ve understood it and answer that.'),
    ('You need time to think', 'Say so out loud: “Let me think about that for a moment.” A silence can be taken as the end of your answer, and how long Zara waits varies.'),
    ('It cuts you off', 'Finish the point at the start of your next answer, then move on.'),
    ('You don’t know', 'Say so, then explain how you’d find out or who you’d ask. Bluffing tends to bring harder follow-up questions.'),
    ('It asks beyond the listing', 'That’s deliberate. micro1 says it’s testing how deep your knowledge goes and how you might grow, so one hard question doesn’t mean you’re failing.'),
    ('It keeps asking follow-ups', 'It builds on what you say. Keep answers to the point, and only bring up things you’re happy to be asked about.'),
]
PRACTICE = [  # titles and addresses from https://www.micro1.ai/interview-prep
    ('Healthcare', [('Nurse practitioner', 'nurse-practitioner-interview-questions'), ('Patient care', 'patient-care-technician-interview-questions'), ('Healthcare expert', 'healthcare-expert'), ('Clinical research', 'clinical-research-scientist-interview-questions')]),
    ('Law', [('Legal expert', 'legal-expert'), ('Litigation lawyer', 'litigation-lawyer-interview-questions'), ('Contracts', 'contract-advisor-interview-questions')]),
    ('Software, AI and data', [('Python developer', 'python-developer-interview-questions'), ('AI engineer', 'ai-engineer-interview-questions'), ('Data annotation', 'data-annotation'), ('Data analyst', 'data-analyst-interview-questions')]),
    ('Finance and tax', [('Accountant', 'accountant-interview-questions'), ('Tax accountant', 'tax-accountant-interview-questions'), ('Financial analyst', 'financial-analyst-interview-questions')]),
    ('Business', [('Operations analyst', 'business-operations-analyst-interview-questions'), ('Project manager', 'project-manager-interview-questions'), ('Process improvement', 'process-improvement-analyst-interview-questions')]),
    ('Engineering and trades', [('Civil engineer', 'civil-engineer-interview-questions'), ('Maintenance technician', 'maintenance-technician-interview-questions'), ('Insurance broker', 'insurance-broker-interview-questions')]),
    ('Education and writing', [('Classroom teacher', 'classroom-teacher-interview-questions'), ('Curriculum developer', 'curriculum-developer-interview-questions'), ('Content writer', 'content-writer-interview-questions')]),
    ('Design and media', [('Graphic designer', 'graphic-designer-interview-questions'), ('Animation artist', 'animation-artist-interview-questions'), ('Audio designer', 'audio-designer-interview-questions')]),
]
PREP_ALL = 'https://www.micro1.ai/interview-prep'
practice = '<dl class="prac">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (g, ''.join(ext('%s/%s' % (PREP_ALL, u), t) for t, u in xs)) for g, xs in PRACTICE)
LISTENS = [
    ('Have you really done this?', 'Details show it: what you were working on, what made it hard, what you checked.'),
    ('Can you explain your thinking?', 'The work is teaching AI systems how an expert thinks. Why you did something matters as much as what you did.'),
    ('Do you know your limits?', 'Saying what you’d check, or who you’d ask, is what a careful professional does.'),
    ('Can people follow you?', 'Short sentences and plain words beat jargon. Sounding clever isn’t the point.'),
]
PARTS = [('The situation', 'One or two sentences. Where you were and what was wrong.'), ('What you did', 'The steps you took yourself. Say “I”, not “we”.'), ('Why', 'The reason you chose that and not something else.'), ('What happened', 'The result, and what you’d do differently now.')]
WARM = ['Tell me what you do, and how you came to do it.', 'Describe a mistake you caught before it caused a problem.', 'Tell me about a decision you made without all the information.', 'Explain something from your job to a person who has never done it.', 'Describe a time you disagreed with a colleague. What did you do?', 'Walk me through how you check your own work.', 'Tell me about a time a plan changed at the last minute.', 'What do people new to your job usually get wrong?']
CHECK = ['I described one real situation, not what I usually do.', 'I said what I did myself.', 'I gave a reason for it.', 'I said how it turned out.', 'I stopped when I’d made my point.']
AFTER = [
    ('Write down what came up', 'Do it straight away. The same themes often return in the next interview.'),
    ('If you passed', 'Finish your profile and ID check promptly, then keep applying to roles that fit. Skills you’ve passed can carry over.'),
    ('If you didn’t', 'Ask for the feedback from your dashboard, work on one or two points from it, and apply for a different role. Some people now working on projects say publicly that they failed several before they passed.'),
]
MATCHED = [  # micro1 library: how-onboarding-works, what-to-expect, karma-check, deel, faqs, expert agreement
    ('Read the offer', 'In your micro1 dashboard, under My Projects', 'The rate card shows the pay and what the project involves. Read it before you accept. You can say no and still be offered other work.'),
    ('Sign the contract', 'Look for “It’s time to sign your contract”', 'It comes through Deel, the payroll service. Check your spam folder. Use the same email address you applied with, and choose the right country, because mistakes here delay your pay.'),
    ('Finish the checklist', 'micro1’s staff say 48 to 72 hours, and longer on some projects', 'You set up payment, a micro1 work email and the team’s Slack chat. You may also get a background check from KarmaCheck and, for hourly work, a time tracker called Hubstaff. If the KarmaCheck email is late, micro1 says you can carry on without it.'),
    ('Learn the project', 'Before the real tasks', 'You read the instructions and watch any training. Some projects also set practice tasks or a test you have to pass. Ask your project lead whether this time is paid.'),
    ('Start work', 'Staff say to expect it within about a week', 'Some people say they waited longer. If nothing has moved after a week, use “Get Help” on your dashboard. Don’t just wait.'),
]
GOOD = ['You choose your own hours, usually around 15 to 20 a week.', 'You can keep your day job, unless it’s full-time AI or data work.', 'You can turn down an offer without losing future ones.', 'Reviewers give you feedback, so you improve as you go.']
HARD = ['The instructions are long and exact, and every task is checked against them.', 'You’re a contractor. Tax, insurance and your own computer are down to you.', 'Work can slow down or stop when the client’s needs change, sometimes without notice.', 'You can’t share what you’re working on or who it’s for.']
PROBLEMS = [
    ('Interview problems', [
        ('The interviewer freezes, lags or repeats a question', '<p>This one isn’t always you. micro1 has said publicly that it knows about it and is working on it. These steps are the ones it recommends, and they help some people but not everyone:</p><ol><li>Open the interview link in a private window, in Chrome or Firefox.</li><li>Restart your router, sit close to it or plug in a cable, and pause other downloads and video.</li><li>Try again at a different time of day.</li></ol><p>If it still freezes, email %s with the role, the time it happened and a screenshot. Do that before you finish the interview, because a finished one counts as your attempt.</p>' % SUPPORT),
        ('The interview page won’t load', '<p>Something on your computer or network is usually blocking it. Work down this list and stop when it loads:</p><ol><li>Press “Try again”, then reload the page.</li><li>Open the link in a private window.</li><li>Switch to Chrome or Edge.</li><li>Turn off your VPN and ad blocker.</li><li>Connect through your phone’s hotspot. If that works, your usual network is blocking it.</li></ol><p>micro1’s %s has steps for each antivirus program.</p>' % FIXES),
        ('It won’t accept my screen share', '<p>Use Chrome on a laptop or desktop. Choose “Entire Screen” and click the picture of the screen so it’s highlighted before you press Share. On a Mac, first allow Chrome under System Settings, Privacy &amp; Security, Screen Recording, then restart Chrome.</p>'),
        ('I started but didn’t finish', '<p>Log in to your %s. If the role says “Interview pending”, click it to get your link back. “Application incomplete” means the role closed first, so pick another one.</p>' % TALENT),
        ('I didn’t pass. Can I try again?', '<p>Not for the same listing. You can apply to other roles, including similar ones. Click the application marked “Did not qualify” on your dashboard to ask for feedback, and use it before the next one. Failing the first one is common. Some people now working on projects say publicly that they failed several before they passed.</p>'),
    ]),
    ('Waiting and results', [
        ('It says my application is being reviewed. Do I need to do anything?', '<p>No, and you don’t need to apply again. “Under review” should clear within 48 hours. “Hiring manager reviewing” can take 30 days. In the meantime, apply to other roles that fit you.</p>'),
        ('I passed but I’ve had no work', '<p>Passing makes you eligible. It doesn’t promise a project. Keep your profile current, and apply to new listings as they appear. Skills you’ve already passed carry over, so later interviews can be shorter or skipped.</p>'),
        ('The role I was sent is only open in another country', '<p>Search <a href="/roles">the open roles</a> for one that takes people where you live. Each listing says. There are also some countries micro1 can’t hire from at all, which are listed in <a href="/questions">our questions</a>.</p>'),
    ]),
    ('ID, emails and pay', [
        ('My ID check failed', '<p>Use the physical document, in date, with the same name as your application. Photos of a screen, copies and digital IDs are refused. Take the selfie in good light without glasses. If it keeps failing, email %s.</p>' % SUPPORT),
        ('It says I’m a duplicate user', '<p>You’ve already been checked on another micro1 account. Go back to that account and use it. Opening a new one makes it worse, and deleting the old one doesn’t clear it.</p>'),
        ('Is this email really from micro1?', '<p>Real ones end in micro1.ai, micro1.io or micro1.co. Check the full address, not the name shown. If it looks wrong, don’t click anything, and forward it to %s.</p>' % SUPPORT),
        ('My payment hasn’t arrived', '<p>Allow a day or two either side of the 5th and the 20th, and one more working day if you’re in the US. If a document is missing from your payroll account, payment is held, so check that first. Then use “Get Help” in your dashboard.</p>'),
    ]),
]
def expect():
    bars = ''.join('<i style="--i:%d"></i>' % i for i in range(17))
    return (hero('What to expect', 'The whole journey, from choosing a role to being paid, with the slow parts and the common problems included. Interview coming up? <a href="/interview-training">Take the interview training</a>.')
    + '<section class="band"><div class="w two"><div class="stay"><h2>Eight steps, start to finish</h2><p class="lead">All the roles listed today are run by micro1, so this is its process. We don’t run it and can’t speed it up.</p></div><ol class="path">%s</ol></div></section>'
        % ''.join('<li><h3>%s</h3><p class="when">%s</p><p>%s</p></li>' % x for x in JOURNEY)
    + '<section class="talk on-dark" id="interview"><div class="w two"><div><h2>Inside the AI interview</h2><p class="lead">You talk, out loud, with an AI recruiter called Zara. It asks open questions about the skills in the listing, then follows up on what you say. Many people find it harder than they expected, including some with decades of experience.</p>'
      '<dl class="defs"><div><dt>What it asks</dt><dd>How you’d handle real situations in your job. Technical roles can add a coding task, and annotation roles a short labelling exercise.</dd></div>'
      '<div><dt>What it records</dt><dd>Your voice, your camera and your screen. People at micro1 can review the recording.</dd></div>'
      '<div><dt>What trips people up</dt><dd>Going in unprepared. Long questions with several parts. Going quiet while you think. And general answers, when it wants one real example.</dd></div></dl></div>'
      '<div class="call rv" role="img" aria-label="Illustration of the interview: the AI recruiter asks a question out loud and you answer on camera"><div class="face"><b>Zara</b><span class="wave">%s</span></div><p class="ask">%s</p><div class="you"><svg viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="22" r="11"/><path d="M8 56a22 20 0 0 1 44 0z"/></svg><span>You answer in your own words</span><em></em></div><small>Example questions, written by us. Yours will come from the listing.</small></div></div></section>'
        % (bars, ''.join('<span style="--i:%d">%s</span>' % x for x in enumerate(ASKS)))
    + '<section class="band gold"><div class="w two"><h2>Give yourself the best chance</h2><div><p>Our free interview training takes you through it in seven short lessons, with a warm-up you can do out loud on the page.</p><div class="acts"><a class="btn" href="/interview-training">Start the training</a></div></div></div></section>'
    + '<section class="band" id="matched"><div class="w two"><div class="stay"><h2>After you’re matched</h2><p class="lead">Being picked isn’t the finish line. There are steps to finish before any paid work, and some people stop here.</p></div><ol class="path">%s</ol></div></section>' % ''.join('<li><h3>%s</h3><p class="when">%s</p><p>%s</p></li>' % x for x in MATCHED)
    + '<section class="band soft"><div class="w"><h2>What the work is really like</h2><div class="pair"><div><h3>What suits people</h3><ul>%s</ul></div><div><h3>What catches people out</h3><ul>%s</ul></div></div></div></section>' % tuple(''.join('<li>%s</li>' % x for x in xs) for xs in (GOOD, HARD))
    + '<section class="band" id="fees"><div class="w two"><h2>You should never have to pay</h2><div><p>Rekrootly never charges you. micro1’s published steps don’t include a fee to apply, to be checked or to start, and it says any special software a task needs is provided at no cost to you.</p><p>If a message asks you for money, card details or a deposit to get or keep a role, don’t pay and don’t click. Check that the sender’s address ends in micro1.ai, micro1.io or micro1.co, then forward it to %s with “Suspicious email” in the subject.</p><p>One thing that’s normal: a bank or payment service can take a fee from your own pay for moving or converting it. Check that when you choose how to be paid.</p></div></div></section>' % SUPPORT
    + '<section class="band soft" id="problems"><div class="w"><h2>Common problems and how to fix them</h2><p class="lead">Some of these come from applicants who’ve written to us, the rest from micro1’s own help pages and staff.</p>%s</div></section>'
        % ''.join('<div class="two probs"><h3>%s</h3><div>%s</div></div>' % (g, ''.join('<details><summary>%s</summary><div class="fix">%s</div></details>' % q for q in qs)) for g, qs in PROBLEMS)
    + '<section class="band"><div class="w two"><h2>Still stuck?</h2><div><p>Only micro1 can see or fix your application, so start with %s. If you’re not sure what to ask them, email us and we’ll help you work it out.</p><p style="margin-top:14px">Matched through our link? We’d like to hear how it went, good and bad, so we can prepare the next person better. Leave out anything your project keeps confidential.</p><div class="acts"><a class="btn" href="/roles">See open roles</a>%s</div></div></div></section>' % (SUPPORT, mail('Help with my application', 'Email us', 'btn line')))

def training():
    L = lambda n, i, h, lead, body, cls='': '<section class="band%s" id="%s"><div class="w two"><div class="stay"><h2>%d. %s</h2><p class="lead">%s</p></div><div>%s</div></div></section>' % (cls, i, n, h, lead, body)
    ready = lambda xs: '<ol class="ready">%s</ol>' % ''.join('<li><h3>%s</h3><p>%s</p></li>' % x for x in xs)
    names = [('listens', 'What it listens for'), ('role', 'Pick the right role'), ('examples', 'Build your examples'), ('aloud', 'Practise out loud'), ('setup', 'Set up properly'), ('during', 'Handle the hard moments'), ('after', 'After the interview')]
    return (hero('Interview training', 'Seven short lessons to give yourself the best chance in the AI interview. Free, and nothing to sign up for. Allow about 40 minutes, including a practice interview.')
    + '<nav class="toc" aria-label="Lessons"><ol class="w">%s</ol></nav>' % ''.join('<li><a href="#%s">%s</a></li>' % x for x in names)
    + L(1, 'listens', 'What it listens for', 'micro1 says the interview looks at how you think, solve problems and communicate. We’d boil that down to four questions.', ready(LISTENS))
    + L(2, 'role', 'Pick the right role', 'You get one attempt per listing, so the choice of role matters as much as the interview.', ready([
        ('Mark every requirement', 'Copy the skills from the listing. Next to each, write “done it often”, “done it once” or “never”.'),
        ('Go for the one you’ve lived', 'If most are “done it often”, apply. If several are “never”, look for a better match in <a href="/roles">the open roles</a>.'),
        ('Expect to be stretched', 'Questions can go past the listing. micro1 says that’s on purpose, to see how deep your knowledge goes.')]), ' soft')
    + L(3, 'examples', 'Build your examples', 'Prepare three real pieces of work that cover the main skills. One good example can answer several questions. micro1’s staff recommend a structure much like this one.',
        '<ol class="parts">%s</ol><div class="versus"><div><h3>Too general</h3><p>“I’m very thorough. I always check reports carefully and I work well with my team to fix any issues.”</p></div><div class="good"><h3>Specific</h3><p>“A monthly report didn’t match the month before. I went back to the source records instead of adjusting the total, because I wanted the cause. Two entries had been counted twice. We corrected it that day, and I added a check for it.”</p></div></div><p class="note">We invented this one to show the difference. Don’t copy it. Yours has to be true, and the follow-up questions will test it.</p>' % ''.join('<li><h3>%s</h3><p>%s</p></li>' % x for x in PARTS))
    + '<section class="talk on-dark" id="aloud"><div class="w two"><div><h2>4. Practise out loud</h2><p class="lead">Knowing the answer and saying it to a screen are different skills. Try a few here first. You get 15 seconds to think, then aim to finish within 90.</p><p class="lead">Nothing is recorded or sent. It’s only a timer.</p></div>'
      '<div class="call warm" data-q="%s"><p class="wq">%s</p><p class="wt" role="status">Press start when you’re ready.</p><div class="wbar"><i></i></div><div class="acts"><button class="btn wgo" type="button">Start</button><button class="btn line wnext" type="button">Another question</button></div><div class="wcheck" hidden><p>How did that go?</p>%s</div></div></div></section>' % (e(json.dumps(WARM, ensure_ascii=False)), WARM[0], ''.join('<label><input type="checkbox">%s</label>' % c for c in CHECK))
    + '<section class="band soft" id="practice"><div class="w"><h2>Then do a full practice interview</h2><p class="lead">micro1 runs these itself. They’re free, take about 18 minutes, and list common questions you can read first. No exact match? The closest one still shows you how it works.</p>%s<p class="more"><a class="btn line" href="%s" target="_blank" rel="noopener">See all the practice interviews</a></p></div></section>' % (practice, PREP_ALL)
    + L(5, 'setup', 'Set up properly', 'Do this on the day, half an hour before. Still having trouble? See <a href="/what-to-expect#problems">common problems and fixes</a>.', ready(SETUP))
    + L(6, 'during', 'Handle the hard moments', 'These are the things applicants say throw them. Know what you’ll do and they won’t throw you.', defs(DURING), ' soft')
    + L(7, 'after', 'After the interview', 'Results often come straight away, and usually within 48 hours.', ready(AFTER))
    + '<section class="band gold"><div class="w two"><h2>Ready?</h2><div><p>This training helps you show what you can already do. It can’t promise you’ll pass, and micro1 makes every decision.</p><div class="acts"><a class="btn" href="/roles">Find a role that fits</a><a class="btn line" href="/what-to-expect">See the full journey</a></div></div></div></section>')

PAGES = [  # path, nav label, title, description, body
    ('/', '', 'Rekrootly | AI and data roles for people who know their job', 'Pick your profession and see open project work with AI companies. Apply straight to the company. Free to applicants.', home),
    ('/roles', 'Open roles', 'Open AI and data roles | Rekrootly', 'Search open AI training and data roles by profession: healthcare, law, software, science, languages and more. Apply on the company’s own site.', roles),
    ('/interview-training', 'Interview training', 'Free AI interview training | Rekrootly', 'Seven short lessons to prepare for the AI interview: what it listens for, how to build your examples, and practice you can do out loud.', training),
    ('/what-to-expect', 'What to expect', 'What to expect: the AI interview and beyond | Rekrootly', 'Every step from applying to being paid, how the AI interview works, and fixes for the common problems.', expect),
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
<link rel="canonical" href="%s"><link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon-96.png?v=2" type="image/png" sizes="96x96"><link rel="icon" href="/favicon-128.png?v=2" type="image/png" sizes="128x128"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="Rekrootly"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">
<meta property="og:image" content="https://rekrootly.com/og-image.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#a11422">
<link rel="stylesheet" href="/styles.css?v=%s"><script type="application/ld+json">%s</script></head>
<body><a class="skip" href="#main">Skip to content</a>%s<main id="main">%s</main>%s<script src="/site.js?v=%s" defer></script></body></html>
''' % (e(title), e(desc), robots, url, e(title), e(desc), url, v(CSS), LD, header(path), body, FOOT, v(JS))

def build():
    shutil.rmtree(P, ignore_errors=True); os.makedirs(P)
    for f in ['logo.png', 'logo-email.png', 'jude.png', 'jude-photo.png', 'apple-touch-icon.png', 'og-image.png', 'favicon.ico', 'favicon-96.png', 'favicon-128.png', 'roles.json']: shutil.copy(S + '/' + f, P)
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
document.querySelectorAll('nav.main a').forEach(a=>a.getAttribute('href')===p?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));document.querySelector('nav.main').classList.remove('open');if(p==='/roles')window.rekSetField(f||'');dispatchEvent(new Event('resize'));document.documentElement.style.scrollBehavior='auto';scrollTo(0,0);if(p!=='/roles'&&f)document.getElementById(f)?.scrollIntoView()};
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="/"]');if(!a)return;e.preventDefault();const [p,f]=a.getAttribute('href').split('#');document.startViewTransition&&!matchMedia('(prefers-reduced-motion: reduce)').matches?document.startViewTransition(()=>go(p,f)):go(p,f);history.replaceState(null,'','#'+(p.slice(1)||'home'))});
const h=location.hash.slice(1);if(h&&h!=='home')go('/'+h)}'''
    open(out, 'w', encoding='utf-8').write('<!DOCTYPE html>\n<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Rekrootly site preview</title><meta name="claude:search" content="Private preview of the rebuilt Rekrootly recruitment website. Click through its pages, choose a profession and search open AI and data roles. Crimson, gold and black with a serif headline.">'
      '<style>%s</style></head><body>%s<script>window.REK_ROLES=%s</script><script>%s</script><script>%s</script></body></html>' % (css, body, json.dumps(ROLES, ensure_ascii=False).replace('<', '\\u003c'), JS, nav))

if __name__ == '__main__':
    if '--preview' in sys.argv: preview(sys.argv[sys.argv.index('--preview') + 1])
    else: build()
