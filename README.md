# rekrootly.com

Static pages from `build.py`, plus a small Worker (`src/worker.js`) that serves the live open-role list at `/api/roles`.

- `node tools/snapshot.mjs`: refresh the bundled fallback list. Then `python3 build.py`, then `python3 check_copy.py` (must print `hits: 0`).
- `python3 build.py --preview out.html`: one self-contained file to review before pushing.
- `node tools/test-worker.mjs`: checks the live list, the cache and the fallback.
- Cloudflare deploys on push to `main`.
- Pay and referral-reward figures are dropped in `src/roles-lib.mjs` and never reach the site.

## Where the "What to expect" facts come from

Read on 28 Dec 2026. Recheck them if micro1 changes its process.

- Steps, statuses, ID check, onboarding, pay dates, official email addresses: https://library.micro1.ai (introduction, talent-dashboard-statuses, id-verification, how-onboarding-works, payroll-policy, faqs, our-official-domains)
- Interview content: https://www.micro1.ai/ai-interview-guide and https://www.micro1.ai/interview-questions
- Practice interviews (length, fields, ten questions each): https://www.micro1.ai/interview-prep
- What applicants find hard, and micro1 staff's answers (structure your examples, think first, questions go beyond the listing on purpose): r/micro1_ai threads 1tnru7j, 1wu1bsr, 1uqm2xr, 1wxm37k, 1xy71kv. Applicant reports, not micro1 policy: introduction question, silence cut-offs, one interview running to an hour, a deadline in the invitation email.
- After you're matched, the work, fees: https://library.micro1.ai how-onboarding-works, karma-check, working/deel, working/hubstaff, working/what-to-expect, working/faqs, policies/understanding-your-expert-agreement. Timings (48 to 72 hours, start within about a week) are from staff replies in r/micro1_ai 1xzx0f9 and 1wwxb4e. micro1 has no page that says "we never charge"; the page says only what its published steps show.
- Interview won't load: https://www.micro1.ai/experts-guide/interview-troubleshooting-guide
- Freezing interviews, screen sharing, one attempt per listing: micro1 staff posts on https://www.reddit.com/r/micro1_ai
- Countries micro1 can't hire from: https://www.micro1.ai/experts
