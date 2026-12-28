// Serves the static site, plus /api/roles: the live open-role list, cached for 30 minutes.
// If the source is down or changes shape, visitors get the last good copy (kept for 7 days), then the bundled roles.json.
// Either way "updated" says how old the list is, and the pages show it.
import { REF, clean } from './roles-lib.mjs';
const API = p => `https://prod-api.micro1.ai/api/v1/job/portal/referral/${REF}/jobs?page=${p}&limit=100`;
const page = async p => {
  const r = await fetch(API(p), { signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error('source ' + r.status);
  return r.json();
};
export async function liveRoles() {
  const first = await page(1);
  const pages = Math.min(10, Math.ceil((first.total || 0) / 100));
  const rest = await Promise.all(Array.from({ length: Math.max(0, pages - 1) }, (_, i) => page(i + 2)));
  const roles = clean([first, ...rest].flatMap(x => x.data || []));
  if (roles.length < 20) throw new Error('list too short');
  return { updated: new Date().toISOString(), roles };
}
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname !== '/api/roles') return env.ASSETS.fetch(request);
    if (request.method !== 'GET') return new Response('Method not allowed', { status: 405 });
    const key = new Request(url.origin + '/api/roles');
    const last = new Request(url.origin + '/api/roles?last');
    const hit = await caches.default.match(key);
    if (hit) return hit;
    try {
      const body = JSON.stringify(await liveRoles());
      const as = age => new Response(body, { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=' + age } });
      ctx.waitUntil(Promise.all([caches.default.put(key, as(1800)), caches.default.put(last, as(604800))]));
      return as(1800);
    } catch (e) {
      const res = await caches.default.match(last) || await env.ASSETS.fetch(new Request(url.origin + '/roles.json'));
      return new Response(res.body, { status: res.status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=120' } });
    }
  },
};
