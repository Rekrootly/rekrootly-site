# rekrootly.com

Static pages from `build.py`, plus a small Worker (`src/worker.js`) that serves the live open-role list at `/api/roles`.

- `node tools/snapshot.mjs`: refresh the bundled fallback list. Then `python3 build.py`, then `python3 check_copy.py` (must print `hits: 0`).
- `python3 build.py --preview out.html`: one self-contained file to review before pushing.
- `node tools/test-worker.mjs`: checks the live list, the cache and the fallback.
- Cloudflare deploys on push to `main`.
- Pay and referral-reward figures are dropped in `src/roles-lib.mjs` and never reach the site.
