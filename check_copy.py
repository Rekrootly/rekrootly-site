#!/usr/bin/env python3
"""Copy rules for the built pages. Exit 1 on any hit. Role titles come from the source list, so they are skipped."""
import glob, html, re, sys
BAD = [r'[£$€]\s?\d', r'\d\s?%', r'\bup to\b', r'\bearn(s|ed|ings|ing)?\b', r'\bguarantee', r'\bvetted\b', r'\btrusted\b', r'—', r'\bhurry\b', r'limited time', r'\bact now\b', r'\bmercor\b', r'on behalf of', r'\[[^\]]+\]', r'\bsales\b', r'\bclosers?\b']
OK = ['Business and sales', 'not a partner or agent of any hiring company']
bad = 0
for f in sorted(glob.glob('public/*.html')):
    h = re.sub(r'<(script|style).*?</\1>|<ul class="rows".*?</ul>', '', open(f, encoding='utf-8').read(), flags=re.S)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))
    for o in OK: t = t.replace(o, '')
    for p in BAD + [r'\bpartner', r'\bagent\b']:
        for m in re.finditer(p, t, re.I): print(f, p, '|', t[max(0, m.start() - 40):m.end() + 40]); bad += 1
    for need in ['referral fee', 'SC910016']:
        if need not in t: print(f, 'missing', need); bad += 1
print('hits:', bad); sys.exit(bad > 0)
