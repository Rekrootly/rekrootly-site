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
- Interview won't load: https://www.micro1.ai/experts-guide/interview-troubleshooting-guide
- Freezing interviews, screen sharing, one attempt per listing: micro1 staff posts on https://www.reddit.com/r/micro1_ai
- Countries micro1 can't hire from: https://www.micro1.ai/experts
