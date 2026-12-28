// Serves the static site, plus /api/roles: the live open-role list, cached for 30 minutes.
// If the source is down or changes shape, visitors get the bundled roles.json instead.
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
    const hit = await caches.default.match(key);
    if (hit) return hit;
    try {
      const res = Response.json(await liveRoles(), { headers: { 'Cache-Control': 'public, max-age=1800' } });
      ctx.waitUntil(caches.default.put(key, res.clone()));
      return res;
    } catch (e) {
      const res = await env.ASSETS.fetch(new Request(url.origin + '/roles.json'));
      return new Response(res.body, { status: res.status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=120' } });
    }
  },
};
